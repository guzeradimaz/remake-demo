"""Общие действия: отправка с записью в историю, передача мастеру (с фото «сейчас» и «хочу»)."""
from __future__ import annotations

import logging
import re

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, User

from . import keyboards as kb
from . import texts
from .config import Config
from .db import Repo

log = logging.getLogger(__name__)


def plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def user_name(u: User) -> str:
    return " ".join(x for x in (u.first_name, u.last_name) if x) or str(u.id)


async def send(bot: Bot, repo: Repo, uid: int, html: str, markup: InlineKeyboardMarkup | None = None,
               role: str = "bot") -> None:
    await bot.send_message(uid, html, reply_markup=markup)
    repo.log(uid, role, plain(html))


async def handoff(bot: Bot, cfg: Config, repo: Repo, user: User, question: str, *,
                  photos: list[tuple[str, str]] | None = None, extra: str = "",
                  client_text: str | None = None) -> int:
    """Клиентке - «передаю мастеру», каждому админу - вопрос с историей, фото (подпись: сейчас / хочу) и кнопкой ответа.

    photos: [(file_id, подпись), ...] - карточка идёт подписью к последнему фото.
    """
    photos = photos or []
    hid = repo.open_handoff(user.id, question, ",".join(f for f, _ in photos) or None)
    await send(bot, repo, user.id, client_text or texts.handoff_client(), kb.answer_kb(cfg))
    card = texts.handoff_admin(user_name(user), user.username, question,
                               repo.history(user.id, cfg.handoff["history_messages"]), extra)
    if not cfg.admin_ids:
        log.warning("handoff #%s: ADMIN_IDS пуст, вопрос никому не отправлен", hid)
    for aid in cfg.admin_ids:
        try:
            markup = kb.handoff_admin_kb(user.id, hid)
            if not photos:
                await bot.send_message(aid, card, reply_markup=markup)
                continue
            for fid, label in photos[:-1]:
                await bot.send_photo(aid, fid, caption=label)
            fid, label = photos[-1]
            await bot.send_photo(aid, fid, caption=(f"<b>{label}</b>\n" + card)[:1024], reply_markup=markup)
        except Exception:  # noqa: BLE001 - один недоступный админ не должен ронять остальных
            log.exception("cannot notify admin %s", aid)
    return hid
