"""Сценарии через dispatcher с фейковой сессией: ни одного запроса в Telegram и Claude."""
from aiogram.methods import SendPhoto

from remake_bot.keyboards import BOOK

from .conftest import ADMIN, CLIENT, DIKIDI, OTHER, build_env, cb, msg, photo_msg
from .fakes import BALAYAGE, fake

HONEST = "Точная цена - после консультации мастера, ориентир такой."


def has_book(s, uid):
    return any(b.text == BOOK and b.url == DIKIDI for b in s.buttons(uid, last_only=True))


async def answer_params(dp, bot, length="blades", density="medium", last="natural"):
    for data in (f"c:len:{length}", f"c:den:{density}", f"c:last:{last}"):
        await dp.feed_update(bot, cb(CLIENT, data))


async def test_start_menu(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    t = s.last(CLIENT).text
    assert "Remake" in t and "окрашивания" in t
    assert any(b.callback_data == "c" for b in s.buttons(CLIENT, last_only=True))
    assert has_book(s, CLIENT)


async def test_full_flow_two_photos_with_ai(cfg, repo):
    c = fake(text=BALAYAGE)
    dp, bot, s = build_env(cfg, repo, c)
    await dp.feed_update(bot, cb(CLIENT, "c"))
    assert "Шаг 1/5" in s.last(CLIENT).text
    await dp.feed_update(bot, photo_msg(CLIENT))
    assert "Шаг 2/5" in s.last(CLIENT).text
    assert [b.callback_data for b in s.buttons(CLIENT, last_only=True)][:4] == [
        "c:ex:balayage", "c:ex:highlights", "c:ex:tone", "c:ex:bright"]
    await dp.feed_update(bot, photo_msg(CLIENT, "хочу такой балаяж"))
    assert "Шаг 3/5" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "c:len:blades"))
    assert "Шаг 4/5" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "c:den:medium"))
    assert "Шаг 5/5" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "c:last:natural"))
    t = s.last(CLIENT).text
    assert "По фото похоже на: <b>AirTouch / балаяж</b>" in t and "≈ 250-340 BYN, ~5 ч" in t and HONEST in t
    assert has_book(s, CLIENT)
    imgs = [b for b in c.messages.calls[0]["messages"][0]["content"] if b["type"] == "image"]
    assert len(imgs) == 2  # и «сейчас», и «хочу»
    assert repo.stats_today()["photo"] == 1
    assert s.photos(ADMIN) == []  # мастера не дёргаем


async def test_example_pick_needs_no_ai(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "c"))
    await dp.feed_update(bot, cb(CLIENT, "c:skip"))
    await dp.feed_update(bot, cb(CLIENT, "c:ex:balayage"))
    await answer_params(dp, bot, "below", "thick", "old")
    t = s.last(CLIENT).text
    assert "Как на примере: <b>AirTouch / балаяж</b>" in t and "≈ 350-500 BYN, ~7 ч 30 мин" in t
    assert has_book(s, CLIENT) and repo.stats_today()["example"] == 1


async def test_photo_without_key_asks_technique(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, photo_msg(CLIENT, "хочу такой цвет"))  # фото без кнопки «Рассчитать»
    assert "Шаг 3/5" in s.last(CLIENT).text
    await answer_params(dp, bot, "shoulders", "thin", "recent")
    assert "Какая техника" in s.last(CLIENT).text
    assert "c:t:highlights" in [b.callback_data for b in s.buttons(CLIENT, last_only=True)]
    await dp.feed_update(bot, cb(CLIENT, "c:t:highlights"))
    t = s.last(CLIENT).text
    assert "Ваш вариант: <b>Мелирование</b>" in t and "≈ 120-170 BYN, ~3 ч" in t and HONEST in t
    assert has_book(s, CLIENT) and repo.stats_today()["quiz"] == 1


async def test_other_technique_recalculates(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "c"))
    await dp.feed_update(bot, cb(CLIENT, "c:skip"))
    await dp.feed_update(bot, cb(CLIENT, "c:ex:tone"))
    await answer_params(dp, bot, "shoulders", "thin", "natural")
    assert "≈ 80-110 BYN" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "c:tp"))
    await dp.feed_update(bot, cb(CLIENT, "c:t:toning"))
    assert "Тонирование" in s.last(CLIENT).text and "≈ 60-80 BYN, ~1 ч 30 мин" in s.last(CLIENT).text


async def test_low_confidence_goes_to_master_with_both_photos(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(text=BALAYAGE.replace("0.84", "0.35")))
    await dp.feed_update(bot, cb(CLIENT, "c"))
    await dp.feed_update(bot, photo_msg(CLIENT))
    await dp.feed_update(bot, photo_msg(CLIENT, "а так сделаете?"))
    await answer_params(dp, bot)
    assert "Передаю фото" in s.last(CLIENT).text and has_book(s, CLIENT)
    photos = s.photos(ADMIN)
    assert len(photos) == 2 and all(isinstance(p, SendPhoto) for p in photos)
    assert photos[0].caption == "Волосы сейчас"
    card = photos[1].caption
    assert "Хочу так" in card and "а так сделаете?" in card and "low_confidence" in card and "250-340" in card
    assert [b.callback_data for b in s.buttons(ADMIN, kinds=(SendPhoto,))] == [f"ar:{CLIENT}", "hc:1"]


async def test_master_replies_from_bot(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(text='{"is_hair": false, "confidence": 0.9}'))
    await dp.feed_update(bot, photo_msg(CLIENT))
    await answer_params(dp, bot)
    await dp.feed_update(bot, cb(ADMIN, f"ar:{CLIENT}"))
    await dp.feed_update(bot, msg(ADMIN, "Это ногти, а не волосы :) Пришлите фото волос?"))
    t = s.last(CLIENT).text
    assert "Мастер" in t and "фото волос" in t and has_book(s, CLIENT)
    assert repo.handoff(1)["status"] == "answered"


async def test_ai_error_falls_back_to_technique(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(exc=RuntimeError("network")))
    await dp.feed_update(bot, photo_msg(CLIENT))
    await answer_params(dp, bot)
    assert "Какая техника" in s.last(CLIENT).text


async def test_dont_know_technique_sends_photos_to_master(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "c"))
    await dp.feed_update(bot, photo_msg(CLIENT))
    await dp.feed_update(bot, photo_msg(CLIENT))
    await answer_params(dp, bot)
    await dp.feed_update(bot, cb(CLIENT, "hq"))
    assert len(s.photos(ADMIN)) == 2


async def test_auto_answers_have_dikidi(env):
    dp, bot, s = env
    for u, needle in [(msg(CLIENT, "где вы находитесь?"), "Машерова 18"), (msg(CLIENT, "сколько стоит стрижка"), "Прайс"),
                      (msg(CLIENT, "а косметолог есть?"), "Косметолог"), (cb(CLIENT, "pr"), "примерно"),
                      (cb(CLIENT, "f:cosmo"), "чистки"), (cb(CLIENT, "f:address"), "Машерова")]:
        await dp.feed_update(bot, u)
        assert needle in s.last(CLIENT).text, u
        assert has_book(s, CLIENT), u


async def test_coloring_question_starts_calc(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "Сколько стоит окрашивание?"))
    assert "Шаг 1/5" in s.last(CLIENT).text


async def test_unknown_and_handoff_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "абырвалг"))
    assert "Не поняла" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "hq"))
    assert "абырвалг" in s.last(ADMIN).text


async def test_ask_master_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "ho"))
    await dp.feed_update(bot, msg(CLIENT, "Можно ли красить после кератина?"))
    assert "кератина" in s.last(ADMIN).text


async def test_non_admin_cannot_reply(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, cb(OTHER, f"ar:{CLIENT}"))
    assert s.sent(OTHER) == []


async def test_admin_home_and_clients(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "c:ex:tone"))
    await answer_params(dp, bot)
    await dp.feed_update(bot, msg(CLIENT, "где вы"))
    await dp.feed_update(bot, msg(ADMIN, "/admin"))
    assert "по примеру <b>1</b>" in s.last(ADMIN).text
    await dp.feed_update(bot, msg(ADMIN, "/clients"))
    assert any(b.callback_data == f"cl:{CLIENT}" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"cl:{CLIENT}"))
    assert "где вы" in s.last(ADMIN).text


async def test_demo_commands(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER in cfg.admin_ids
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    await dp.feed_update(bot, msg(CLIENT, "/demo_reset"))
    assert repo.user(CLIENT) is None and repo.history(CLIENT, 10) == []
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids


async def test_demo_commands_off_without_demo_mode(env, cfg):
    dp, bot, s = env
    cfg.demo_mode = False
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids
