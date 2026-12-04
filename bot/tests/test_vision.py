"""Claude vision только выбирает технику. Реальный API не вызывается: клиент - подделка."""
import base64

from remake_bot import engine, vision

from .conftest import PHOTO
from .fakes import BALAYAGE, fake

NOW_PHOTO = b"\xff\xd8\xff\xe0now-jpeg"


async def test_no_key_no_client(cfg):
    assert vision.make_client(cfg) is None
    assert await vision.analyze_photos(cfg, PHOTO, None) is None


async def test_request_shape_with_two_photos(cfg):
    c = fake(text=BALAYAGE)
    r = await vision.analyze_photos(cfg, PHOTO, c, NOW_PHOTO)
    assert r.ok and r.technique == "airtouch" and r.confidence == 0.84
    call = c.messages.calls[0]
    assert call["model"] == "claude-sonnet-5"
    content = call["messages"][0]["content"]
    imgs = [b for b in content if b["type"] == "image"]
    assert [base64.b64decode(i["source"]["data"]) for i in imgs] == [NOW_PHOTO, PHOTO]
    assert content[0]["text"] == "Волосы сейчас:"
    assert "НЕ называешь цену" in call["system"] and "airtouch" in call["system"] and "complex" in call["system"]


async def test_only_desired_photo(cfg):
    c = fake(text=BALAYAGE)
    await vision.analyze_photos(cfg, PHOTO, c)
    content = c.messages.calls[0]["messages"][0]["content"]
    assert sum(b["type"] == "image" for b in content) == 1


async def test_model_price_never_used(cfg):
    # даже если модель «назовёт цену», считается она только по матрице config.json
    r = await vision.analyze_photos(cfg, PHOTO, fake(text="Это стоит 50 BYN. " + BALAYAGE))
    e = engine.estimate(cfg, {"technique": r.technique, "length": "blades", "density": "medium", "last": "natural"})
    assert (e.price_min, e.price_max) == (250, 340)


async def test_low_confidence_not_hair_and_errors(cfg):
    low = await vision.analyze_photos(cfg, PHOTO, fake(text=BALAYAGE.replace("0.84", "0.3")))
    assert not low.ok and low.reason == "low_confidence" and low.technique == "airtouch"
    nh = await vision.analyze_photos(cfg, PHOTO, fake(text='{"is_hair": false, "confidence": 0.9}'))
    assert not nh.ok and nh.reason == "not_hair"
    bad = await vision.analyze_photos(cfg, PHOTO, fake(text='{"is_hair": true, "technique": "perm", "confidence": 0.9}'))
    assert not bad.ok and bad.reason == "bad_params"
    assert (await vision.analyze_photos(cfg, PHOTO, fake(text="", stop="refusal"))).reason == "refusal"
    assert await vision.analyze_photos(cfg, PHOTO, fake(exc=RuntimeError("network"))) is None
    assert await vision.analyze_photos(cfg, PHOTO, fake(text="не JSON")) is None


def test_make_client_with_key_builds_sdk_client(cfg):
    cfg.anthropic_key = "sk-test-not-real"
    from anthropic import AsyncAnthropic
    assert isinstance(vision.make_client(cfg), AsyncAnthropic)  # объект создаётся, запросов не делаем
