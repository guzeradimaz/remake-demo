from aiohttp.test_utils import TestClient, TestServer

from remake_bot.api import create_app

from .conftest import PHOTO
from .fakes import BALAYAGE, fake

BAL = {"technique": "airtouch", "length": "blades", "density": "medium", "last": "natural"}


async def _client(cfg, ai=None):
    c = TestClient(TestServer(create_app(cfg, ai)))
    await c.start_server()
    return c


async def test_estimate_and_answer(cfg):
    c = await _client(cfg)
    try:
        d = await (await c.post("/api/estimate", json=BAL)).json()
        assert (d["price_min"], d["price_max"], d["minutes"]) == (250, 340, 300)
        assert d["booking_url"] == "https://dikidi.ru/1942078" and "ориентир" in d["text"]
        assert (await c.post("/api/estimate", json={"technique": "x"})).status == 400
        d = await (await c.post("/api/answer", json={"text": "где вы"})).json()
        assert "Машерова 18" in d["text"]
        assert (await (await c.get("/api/health")).json())["ok"]
    finally:
        await c.close()


async def test_photo_endpoint(cfg):
    c = await _client(cfg)
    try:
        assert (await (await c.post("/api/photo", data=PHOTO, headers={"Content-Type": "image/jpeg"})).json())["kind"] == "quiz"
    finally:
        await c.close()
    c = await _client(cfg, fake(text=BALAYAGE))
    try:
        q = "?length=blades&density=medium&last=natural"
        d = await (await c.post("/api/photo" + q, data=PHOTO, headers={"Content-Type": "image/jpeg"})).json()
        assert d["kind"] == "estimate" and d["price_min"] == 250
        d = await (await c.post("/api/photo", data=PHOTO, headers={"Content-Type": "image/jpeg"})).json()
        assert d == {"kind": "technique", "technique": "airtouch", "confidence": 0.84}
    finally:
        await c.close()
