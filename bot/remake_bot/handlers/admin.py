"""Мастер/администратор: статистика расчётов, последние клиентки, ответ клиентке из бота."""
from __future__ import annotations

from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, TelegramObject

from .. import ops, texts
from .. import keyboards as kb
from ..config import Config
from ..db import Repo
from ..states import Admin

router = Router(name="admin")


class IsAdmin(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        u = getattr(event, "from_user", None)
        return bool(u and cfg.is_admin(u.id))


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


def _name(repo: Repo, uid: int) -> str:
    u = repo.user(uid)
    return (u["name"] if u else "") or str(uid)


@router.message(Command("admin"))
async def admin_home(m: Message, repo: Repo):
    st = repo.stats_today()
    await m.answer(f"✂️ <b>Режим мастера</b>\nРасчётов окрашивания сегодня: по фото <b>{st['photo']}</b>, "
                   f"по примеру <b>{st['example']}</b>, по анкете <b>{st['quiz']}</b>\n"
                   f"Открытых вопросов: <b>{len(repo.open_handoffs())}</b>\n"
                   "/clients - последние клиентки (ответить)")


@router.message(Command("clients"))
async def clients(m: Message, repo: Repo):
    rows = repo.recent_clients()
    if not rows:
        await m.answer("Пока никто не писал.")
        return
    await m.answer("<b>Последние клиентки</b>", reply_markup=kb.clients_kb(rows))


@router.callback_query(F.data.startswith("cl:"))
async def client_card(c: CallbackQuery, cfg: Config, repo: Repo):
    uid = int(c.data[3:])
    await c.answer()
    role = {"client": "👤", "bot": "🤖", "admin": "✂️"}
    body = "\n".join(f"{role.get(r, '•')} {escape(t[:200])}"
                     for r, t in repo.history(uid, cfg.handoff["history_messages"])) or "Сообщений нет."
    await c.message.answer(f"<b>{escape(_name(repo, uid))}</b>\n{body}", reply_markup=kb.client_admin_kb(uid))


@router.callback_query(F.data.startswith("ar:"))
async def reply_start(c: CallbackQuery, repo: Repo, state: FSMContext):
    uid = int(c.data[3:])
    await c.answer()
    await state.set_state(Admin.reply)
    await state.update_data(uid=uid)
    await c.message.answer(f"Напишите ответ для <b>{escape(_name(repo, uid))}</b> одним сообщением. /cancel - отмена.")


@router.message(StateFilter(Admin.reply), Command("cancel"))
async def reply_cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Отменено.")


@router.message(StateFilter(Admin.reply), F.text)
async def reply_send(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    uid = (await state.get_data())["uid"]
    await state.clear()
    await ops.send(bot, repo, uid, texts.admin_reply_to_client(m.text), kb.answer_kb(cfg), role="admin")
    for h in repo.open_handoffs():
        if h["user_id"] == uid:
            repo.set_handoff(h["id"], "answered")
    await m.answer(f"✅ Отправлено: {escape(_name(repo, uid))}", reply_markup=kb.client_admin_kb(uid))


@router.callback_query(F.data.startswith("hc:"))
async def handoff_close(c: CallbackQuery, repo: Repo):
    repo.set_handoff(int(c.data[3:]), "closed")
    await c.answer("Вопрос закрыт")

