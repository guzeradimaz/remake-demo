"""Демо-команды (только DEMO_MODE=1): стать мастером, сбросить свои данные."""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import BaseFilter, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, TelegramObject

from ..config import Config
from ..db import Repo

router = Router(name="demo")


class DemoOnly(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        return cfg.demo_mode


router.message.filter(DemoOnly())


@router.message(Command("demo_admin"))
async def demo_admin(m: Message, cfg: Config):
    uid = m.from_user.id
    if uid in cfg.admin_ids:
        cfg.admin_ids.discard(uid)
        await m.answer("Демо: режим мастера выключен. Вы снова клиентка.")
    else:
        cfg.admin_ids.add(uid)
        await m.answer("Демо: вы мастер. Фото, где бот не уверен, придут сюда.\n/admin - меню, /clients - клиентки.")


@router.message(Command("demo_reset"))
async def demo_reset(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    repo.reset_user(m.from_user.id)
    await m.answer("Демо: ваша история и расчёты удалены. /start - начать заново.")

