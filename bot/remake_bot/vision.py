"""Claude vision: фото волос сейчас + фото желаемого результата -> техника окрашивания из config.json.

ИИ только выбирает id техники из фиксированного списка. Цену считает engine.estimate по матрице,
поэтому модель не может назвать клиентке свою цену.

  * ANTHROPIC_API_KEY задан -> официальный SDK `anthropic` (модель из config.json, по умолчанию claude-sonnet-5);
  * ключа нет или ошибка API -> None, бот предлагает выбрать технику кнопками.
"""
from __future__ import annotations

import base64
import json
import logging
import re
from dataclasses import dataclass

from .config import Config

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты помогаешь салону красоты оценить окрашивание волос по фото клиентки.
Ты НЕ называешь цену и НЕ отвечаешь клиентке. Ты только определяешь технику из списка ниже.

Тебе дают «желаемый результат» и, если есть, «волосы сейчас». Определи:
- technique: какая техника нужна, чтобы из «сейчас» получить «желаемое»
  (выход из тёмного в светлый, яркие цвета, несколько техник сразу - complex);
- confidence: от 0 до 1, насколько уверенно ты определил технику;
- is_hair: false, если на фото не волосы (ногти, лицо крупно, скриншот, размытое фото и т.п.).

Если сомневаешься - снижай confidence, не выдумывай.
Верни ровно JSON без пояснений:
{"is_hair": true, "technique": "<id>", "confidence": 0.0}"""


@dataclass
class VisionResult:
    ok: bool  # True - уверенно распознано, считаем цену; False - передать мастеру
    technique: str | None
    confidence: float
    reason: str = ""


def catalog(cfg: Config) -> str:
    return "technique: " + ", ".join(f"{o['id']} ({o['name']}: {o['hint']})" for o in cfg.calc["technique"])


def make_client(cfg: Config):
    """AsyncAnthropic-клиент или None, если ключа нет."""
    if not cfg.anthropic_key:
        return None
    from anthropic import AsyncAnthropic

    return AsyncAnthropic(api_key=cfg.anthropic_key)


def parse(cfg: Config, raw: str) -> VisionResult:
    m = re.search(r"\{.*\}", raw, re.S)
    data = json.loads(m.group(0) if m else raw)
    conf = float(data.get("confidence", 0) or 0)
    if not data.get("is_hair", True):
        return VisionResult(False, None, conf, "not_hair")
    tech = data.get("technique")
    if not isinstance(tech, str) or not cfg.option("technique", tech):
        return VisionResult(False, None, conf, "bad_params")
    if conf < cfg.calc["confidence_min"]:
        return VisionResult(False, tech, conf, "low_confidence")
    return VisionResult(True, tech, conf)


def _image(data: bytes, media_type: str) -> dict:
    return {"type": "image", "source": {"type": "base64", "media_type": media_type,
                                        "data": base64.standard_b64encode(data).decode("ascii")}}


async def analyze_photos(cfg: Config, desired: bytes, client, current: bytes | None = None,
                         media_type: str = "image/jpeg") -> VisionResult | None:
    """VisionResult или None (нет ключа / ошибка API -> выбор техники кнопками). Исключения не выпускает."""
    if client is None:
        return None
    content: list[dict] = []
    if current:
        content += [{"type": "text", "text": "Волосы сейчас:"}, _image(current, media_type)]
    content += [{"type": "text", "text": "Желаемый результат:"}, _image(desired, media_type),
                {"type": "text", "text": "Определи технику. Верни JSON."}]
    try:
        resp = await client.messages.create(
            model=cfg.ai_model,
            max_tokens=cfg.ai_max_tokens,
            system=SYSTEM_PROMPT + "\n\nСписок id:\n" + catalog(cfg),
            messages=[{"role": "user", "content": content}],
        )
        if resp.stop_reason == "refusal":
            return VisionResult(False, None, 0.0, "refusal")
        out = "".join(getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text")
        return parse(cfg, out)
    except Exception:  # noqa: BLE001 - любая ошибка API -> выбор техники, клиентка не остаётся без ответа
        log.exception("vision failed, falling back to technique picker")
        return None
