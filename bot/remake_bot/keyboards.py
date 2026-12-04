"""Инлайн-клавиатуры. Под каждым ответом клиентке - «Записаться» (ссылка на их DIKIDI). Своей записи у бота нет.

callback_data расчёта: c (старт), c:skip, c:ex:<example>, c:len:<id>, c:den:<id>, c:last:<id>, c:t:<technique>, c:tp.
"""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton as Btn
from aiogram.types import InlineKeyboardMarkup as Kb

from .config import Config

BOOK = "🗓 Записаться"
MENU = "← Меню"
STEP_GROUP = {3: ("length", "len"), 4: ("density", "den"), 5: ("last", "last")}


def book_btn(cfg: Config) -> Btn:
    return Btn(text=BOOK, url=cfg.booking_url)


def menu_btn() -> Btn:
    return Btn(text=MENU, callback_data="m")


def main_menu(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="🎨 Рассчитать окрашивание", callback_data="c")],
        [Btn(text="💰 Цены", callback_data="pr"), Btn(text="📍 Адрес", callback_data="f:address")],
        [Btn(text="✨ Косметология", callback_data="f:cosmo"), Btn(text="💬 Мастеру", callback_data="ho")],
        [book_btn(cfg)],
    ])


def answer_kb(cfg: Config, *, master: bool = False) -> Kb:
    second = [menu_btn()]
    if master:
        second.append(Btn(text="💬 Мастеру", callback_data="ho"))
    return Kb(inline_keyboard=[[book_btn(cfg)], second])


def current_kb() -> Kb:
    return Kb(inline_keyboard=[[Btn(text="Пропустить →", callback_data="c:skip")], [menu_btn()]])


def examples_kb(cfg: Config) -> Kb:
    ex = cfg.raw["examples"]
    rows = [[Btn(text=e["name"], callback_data=f"c:ex:{e['id']}") for e in ex[i:i + 2]] for i in range(0, len(ex), 2)]
    rows.append([menu_btn()])
    return Kb(inline_keyboard=rows)


def step_kb(cfg: Config, step: int) -> Kb:
    group, code = STEP_GROUP[step]
    rows = [[Btn(text=o["name"], callback_data=f"c:{code}:{o['id']}")] for o in cfg.calc[group]]
    rows.append([menu_btn()])
    return Kb(inline_keyboard=rows)


def technique_kb(cfg: Config) -> Kb:
    rows = [[Btn(text=f"{o['name']} - {o['hint']}"[:60], callback_data=f"c:t:{o['id']}")] for o in cfg.calc["technique"]]
    rows.append([Btn(text="🤷 Не знаю - спросить мастера", callback_data="hq")])
    return Kb(inline_keyboard=rows)


def estimate_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [book_btn(cfg)],
        [Btn(text="✏️ Другая техника", callback_data="c:tp"), Btn(text="💬 Мастеру", callback_data="hq")],
    ])


def address_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="🗺 Яндекс.Карты", url=cfg.business["maps"]["yandex"])],
        [book_btn(cfg)],
        [menu_btn()],
    ])


def unknown_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="🎨 Рассчитать окрашивание", callback_data="c"), Btn(text="💰 Цены", callback_data="pr")],
        [Btn(text="💬 Передать мастеру", callback_data="hq")],
        [book_btn(cfg)],
    ])


def handoff_admin_kb(uid: int, hid: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="✍️ Ответить", callback_data=f"ar:{uid}"), Btn(text="Закрыть вопрос", callback_data=f"hc:{hid}")],
    ])


def client_admin_kb(uid: int) -> Kb:
    return Kb(inline_keyboard=[[Btn(text="✍️ Ответить", callback_data=f"ar:{uid}")]])


def clients_kb(rows) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=(r["name"] or str(r["id"]))[:40], callback_data=f"cl:{r['id']}")] for r in rows])
