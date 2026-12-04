"""Клиентка: «Сколько стоит моё окрашивание?» - фото сейчас + фото желаемого (или пример) -> длина, густота,
прошлое окрашивание -> техника (Claude vision / пример / выбор кнопкой) -> цена «от-до» и время из матрицы.
Плюс цены, адрес, косметология, вопрос мастеру. Записи у бота нет - только кнопка в их DIKIDI.
"""
from __future__ import annotations

import io

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import engine, ops, texts, vision
from .. import keyboards as kb
from ..config import Config
from ..db import Repo
from ..states import Calc, Client

router = Router(name="client")

LABEL_CURRENT, LABEL_DESIRED = "Волосы сейчас", "Хочу так"


def _seen(repo: Repo, u) -> None:
    repo.touch_user(u.id, ops.user_name(u), u.username)


async def _menu(bot: Bot, cfg: Config, repo: Repo, uid: int, first: bool = False) -> None:
    await ops.send(bot, repo, uid, texts.greeting(cfg) if first else texts.menu(), kb.main_menu(cfg))


@router.message(CommandStart())
async def start(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", "/start")
    await _menu(bot, cfg, repo, m.from_user.id, first=True)


@router.message(Command("menu"))
async def menu_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    await _menu(bot, cfg, repo, m.from_user.id)


@router.message(Command("price"))
async def price_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo):
    _seen(repo, m.from_user)
    await ops.send(bot, repo, m.from_user.id, texts.price_list(cfg), kb.answer_kb(cfg))


@router.message(Command("color"))
async def color_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    _seen(repo, m.from_user)
    await begin(bot, repo, m.from_user.id, state)


@router.callback_query(F.data == "m")
async def menu_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    await c.answer()
    await _menu(bot, cfg, repo, c.from_user.id)


@router.callback_query(F.data == "pr")
async def price_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.price_list(cfg), kb.answer_kb(cfg))


async def send_faq(bot: Bot, cfg: Config, repo: Repo, uid: int, fid: str) -> None:
    markup = kb.address_kb(cfg) if fid == "address" else kb.answer_kb(cfg)
    await ops.send(bot, repo, uid, texts.faq_answer(cfg, fid), markup)


@router.callback_query(F.data.startswith("f:"))
async def faq_item(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    if c.data[2:] in cfg.faq_items:
        await send_faq(bot, cfg, repo, c.from_user.id, c.data[2:])


# --- расчёт окрашивания ---
async def begin(bot: Bot, repo: Repo, uid: int, state: FSMContext) -> None:
    await state.set_state(Calc.current)
    await state.set_data({})
    await ops.send(bot, repo, uid, texts.step_current(), kb.current_kb())


async def ask_desired(bot: Bot, cfg: Config, repo: Repo, uid: int, state: FSMContext) -> None:
    await state.set_state(Calc.desired)
    await ops.send(bot, repo, uid, texts.step_desired(), kb.examples_kb(cfg))


async def ask_step(bot: Bot, cfg: Config, repo: Repo, uid: int, state: FSMContext, step: int) -> None:
    await state.set_state(Calc.params)
    await ops.send(bot, repo, uid, texts.step_question(step), kb.step_kb(cfg, step))


async def send_estimate(bot: Bot, cfg: Config, repo: Repo, uid: int, params: dict, source: str) -> engine.Estimate:
    e = engine.estimate(cfg, params)
    repo.save_estimate(uid, source, e)
    await ops.send(bot, repo, uid, texts.estimate(cfg, e, source), kb.estimate_kb(cfg))
    return e


def _photos(data: dict) -> list[tuple[str, str]]:
    return [(data[k], label) for k, label in (("current", LABEL_CURRENT), ("desired", LABEL_DESIRED)) if data.get(k)]


async def photo_bytes(bot: Bot, file_id: str) -> bytes:
    buf = io.BytesIO()
    await bot.download(file_id, destination=buf)
    return buf.getvalue()


async def finish(bot: Bot, cfg: Config, repo: Repo, user, state: FSMContext, ai_client) -> None:
    """Все ответы собраны: техника из примера / от Claude по фото / кнопкой -> цена из матрицы."""
    data = await state.get_data()
    uid = user.id
    if data.get("technique"):
        params = engine.clean_params(cfg, data)
        if params:
            await send_estimate(bot, cfg, repo, uid, params, data.get("source", "quiz"))
            return
    res = None
    if data.get("desired") and ai_client is not None:
        current = await photo_bytes(bot, data["current"]) if data.get("current") else None
        res = await vision.analyze_photos(cfg, await photo_bytes(bot, data["desired"]), ai_client, current)
    if res is None:  # нет ключа / ошибка API / нет фото -> выбор техники кнопками
        await ops.send(bot, repo, uid, texts.technique_q(no_ai=bool(data.get("desired"))), kb.technique_kb(cfg))
        return
    if not res.ok:
        extra = f"Бот не уверен ({res.reason}, {res.confidence:.0%})"
        if res.technique:
            guess = engine.clean_params(cfg, {**data, "technique": res.technique})
            if guess:
                e = engine.estimate(cfg, guess)
                tech = cfg.option("technique", res.technique)["name"]
                extra += f": похоже на {tech}, {texts.params_line(cfg, guess)}, ≈ {e.price_min}-{e.price_max} BYN"
        await ops.handoff(bot, cfg, repo, user, data.get("caption") or "Фото: сколько будет окрашивание?",
                          photos=_photos(data), extra=extra, client_text=texts.unsure_client())
        return
    await state.update_data(technique=res.technique, source="photo")
    params = engine.clean_params(cfg, {**data, "technique": res.technique})
    if params:
        await send_estimate(bot, cfg, repo, uid, params, "photo")


async def next_or_finish(bot: Bot, cfg: Config, repo: Repo, user, state: FSMContext, ai_client) -> None:
    data = await state.get_data()
    for step, (group, _code) in kb.STEP_GROUP.items():
        if not data.get(group):
            await ask_step(bot, cfg, repo, user.id, state, step)
            return
    await finish(bot, cfg, repo, user, state, ai_client)


@router.callback_query(F.data == "c")
async def calc_start(c: CallbackQuery, bot: Bot, repo: Repo, state: FSMContext):
    await c.answer()
    await begin(bot, repo, c.from_user.id, state)


@router.callback_query(F.data == "c:skip")
async def calc_skip(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await c.answer()
    await ask_desired(bot, cfg, repo, c.from_user.id, state)


@router.callback_query(F.data.startswith("c:ex:"))
async def calc_example(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext, ai_client=None):
    ex = cfg.examples.get(c.data[5:])
    await c.answer()
    if not ex:
        return
    repo.log(c.from_user.id, "client", f"[пример: {ex['name']}]")
    await state.update_data(technique=ex["technique"], source="example", desired=None)
    await next_or_finish(bot, cfg, repo, c.from_user, state, ai_client)


@router.callback_query(F.data.regexp(r"^c:(len|den|last):"))
async def calc_param(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext, ai_client=None):
    _, code, oid = c.data.split(":", 2)
    group = {"len": "length", "den": "density", "last": "last"}[code]
    await c.answer()
    if not cfg.option(group, oid):
        return
    await state.update_data(**{group: oid})
    await next_or_finish(bot, cfg, repo, c.from_user, state, ai_client)


@router.callback_query(F.data == "c:tp")
async def calc_technique_picker(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.technique_q(no_ai=False), kb.technique_kb(cfg))


@router.callback_query(F.data.startswith("c:t:"))
async def calc_technique(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext, ai_client=None):
    tech = c.data[4:]
    await c.answer()
    if not cfg.option("technique", tech):
        return
    await state.update_data(technique=tech, source="quiz")
    await next_or_finish(bot, cfg, repo, c.from_user, state, ai_client)


@router.message(F.photo)
async def on_photo(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext, ai_client=None):
    _seen(repo, m.from_user)
    uid, file_id = m.from_user.id, m.photo[-1].file_id
    st = await state.get_state()
    if st == Calc.current.state:
        repo.log(uid, "client", "[фото: волосы сейчас]")
        await state.update_data(current=file_id)
        await ask_desired(bot, cfg, repo, uid, state)
        return
    # фото желаемого результата: на шаге 2 или просто так («хочу такой балаяж»)
    repo.log(uid, "client", "[фото: хочу так]" + (f" {m.caption}" if m.caption else ""))
    if st != Calc.desired.state:
        await state.set_data({})
    await state.update_data(desired=file_id, technique=None, source=None, caption=m.caption or "")
    await next_or_finish(bot, cfg, repo, m.from_user, state, ai_client)


# --- вопрос мастеру ---
@router.callback_query(F.data == "ho")
async def ask_master(c: CallbackQuery, bot: Bot, repo: Repo, state: FSMContext):
    await c.answer()
    await state.set_state(Client.ask_master)
    await ops.send(bot, repo, c.from_user.id, "Напишите вопрос одним сообщением - передам мастеру.")


@router.callback_query(F.data == "hq")
async def handoff_last(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await c.answer()
    data = await state.get_data()
    last = next((t for r, t in reversed(repo.history(c.from_user.id, 20)) if r == "client" and not t.startswith("/")),
                "(вопрос в истории диалога)")
    await ops.handoff(bot, cfg, repo, c.from_user, last, photos=_photos(data))


@router.message(StateFilter(Client.ask_master), F.text)
async def ask_master_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await ops.handoff(bot, cfg, repo, m.from_user, m.text)


# --- свободный текст ---
async def respond(bot: Bot, cfg: Config, repo: Repo, user, text: str, state: FSMContext) -> engine.Result:
    res = engine.analyze(cfg, text)
    uid = user.id
    if res.kind == "handoff":
        await ops.handoff(bot, cfg, repo, user, text)
    elif res.kind == "photo":
        await begin(bot, repo, uid, state)
    elif res.kind == "price":
        await ops.send(bot, repo, uid, texts.price_list(cfg), kb.answer_kb(cfg))
    elif res.kind == "greeting":
        await _menu(bot, cfg, repo, uid, first=True)
    elif res.kind == "answer":
        if res.faq == ["address"]:
            await send_faq(bot, cfg, repo, uid, "address")
        else:
            await ops.send(bot, repo, uid, texts.answer(cfg, res), kb.answer_kb(cfg, master=True))
    else:
        await ops.send(bot, repo, uid, texts.unknown(), kb.unknown_kb(cfg))
    return res


@router.message(F.text & ~F.text.startswith("/"))
async def free_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await respond(bot, cfg, repo, m.from_user, m.text, state)
