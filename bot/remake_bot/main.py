"""Точка входа: Telegram-бот (long polling) + HTTP API (порт 8828) в одном процессе.

  python -m remake_bot.main           # запуск
  python -m remake_bot.main --check   # сухой прогон без токена: конфиг, FAQ, БД, диспетчер, API, демо-расчёт
"""
from __future__ import annotations

import asyncio
import logging
import sys
import tempfile

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from . import engine
from .api import create_app
from .config import Config, load_config
from .db import Repo
from .handlers import admin, client, demo
from .vision import make_client

log = logging.getLogger("remake")

DEMO_PARAMS = {"technique": "airtouch", "length": "blades", "density": "medium", "last": "natural"}


def build_dispatcher(cfg: Config, repo: Repo, ai_client=None) -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp["cfg"] = cfg
    dp["repo"] = repo
    dp["ai_client"] = ai_client
    routers = (demo.router, admin.router, client.router)
    for r in routers:  # роутеры модульные: при повторной сборке (--check, тесты) отцепляем от прошлого диспетчера
        r._parent_router = None
    dp.include_routers(*routers)
    return dp


async def set_commands(bot: Bot, cfg: Config) -> None:
    cmds = [BotCommand(command="start", description="Главное меню"),
            BotCommand(command="color", description="Рассчитать окрашивание"),
            BotCommand(command="price", description="Цены")]
    if cfg.demo_mode:
        cmds += [BotCommand(command="demo_admin", description="Демо: режим мастера"),
                 BotCommand(command="demo_reset", description="Демо: сбросить мои данные")]
    await bot.set_my_commands(cmds)


def check() -> int:
    cfg = load_config()
    with tempfile.TemporaryDirectory() as tmp:
        repo = Repo(cfg, f"{tmp}/check.db")
        build_dispatcher(cfg, repo)
        create_app(cfg)
        params = engine.clean_params(cfg, DEMO_PARAMS)
        e = engine.estimate(cfg, params)
        assert params and e.price_min < e.price_max, e
        r = engine.analyze(cfg, "где вы находитесь")
        assert r.kind == "answer" and r.faq == ["address"], r
        print(f"OK: airtouch/blades={e.price_min}-{e.price_max} BYN ~{e.minutes} min faq={len(cfg.faq['items'])} "
              f"booking={cfg.booking_url} demo_mode={cfg.demo_mode} admins={len(cfg.admin_ids)} "
              f"token={'set' if cfg.token else 'missing'} http={cfg.http_host}:{cfg.http_port} "
              f"ai={'claude:' + cfg.ai_model if cfg.anthropic_key else 'off (questionnaire)'}")
    return 0


async def run() -> None:
    from aiohttp import web

    cfg = load_config()
    if not cfg.token:
        sys.exit("BOT_TOKEN не задан. Скопируйте .env.example в .env и вставьте токен от @BotFather.")
    repo = Repo(cfg)
    ai_client = make_client(cfg)
    bot = Bot(cfg.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher(cfg, repo, ai_client)
    await set_commands(bot, cfg)
    runner = web.AppRunner(create_app(cfg, ai_client))
    await runner.setup()
    await web.TCPSite(runner, cfg.http_host, cfg.http_port).start()
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await runner.cleanup()
        await bot.session.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if "--check" in sys.argv:
        sys.exit(check())
    asyncio.run(run())


if __name__ == "__main__":
    main()
