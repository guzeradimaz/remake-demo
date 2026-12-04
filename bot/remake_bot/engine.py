"""Правила без ИИ: цена окрашивания по матрице config.json и разбор текстовых вопросов.

Цену всегда считает этот код (не модель). Те же правила портированы в public/shared/engine.js
(сайт и эмуляторы); tests/test_js_engine.py сверяет результаты на всех комбинациях.
"""
from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field

from .config import Config

MAX_FAQ = 2
PARAMS = ("technique", "length", "density", "last")


@dataclass
class Result:
    kind: str  # answer | price | photo | greeting | handoff | unknown
    faq: list[str] = field(default_factory=list)
    reason: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Estimate:
    price_min: int
    price_max: int
    minutes: int
    params: dict

    def as_dict(self) -> dict:
        return asdict(self)


def norm(text: str) -> str:
    t = (text or "").lower().replace("ё", "е")
    t = re.sub(r"[^\w\s]", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def _has(t: str, keys: list[str]) -> bool:
    return any(k in t for k in keys)


def analyze(cfg: Config, text: str) -> Result:
    t, f = norm(text), cfg.faq
    if _has(t, cfg.handoff["human_keys"]):
        return Result("handoff", reason="human")
    faq = [it["id"] for it in f["items"] if _has(t, it["keys"])][:MAX_FAQ]
    if _has(t, f["photo_keys"]):
        return Result("photo")
    if faq:
        return Result("answer", faq=faq)
    if _has(t, f["price_keys"]):
        return Result("price")
    if _has(t, f["greeting_keys"]):
        return Result("greeting")
    return Result("unknown")


def clean_params(cfg: Config, p: dict) -> dict | None:
    """Проверяет параметры (из анкеты, примера или от ИИ) по config.json. None - если что-то не из списка."""
    out = {}
    for key in PARAMS:
        val = p.get(key)
        if not isinstance(val, str) or not cfg.option(key, val):
            return None
        out[key] = val
    return out


def estimate(cfg: Config, params: dict) -> Estimate:
    c = cfg.calc
    tech = cfg.option("technique", params["technique"])
    ln = params["length"]
    den, last = cfg.option("density", params["density"]), cfg.option("last", params["last"])
    lo = tech["price"][ln][0] + den["price"][0] + last["price"][0]
    hi = tech["price"][ln][1] + den["price"][1] + last["price"][1]
    mins = tech["minutes"][ln] + den["minutes"] + last["minutes"]
    r, mr = c["round_to"], c["minutes_round_to"]
    lo_r = int(math.floor(lo / r + 1e-9) * r)
    hi_r = int(math.ceil(hi / r - 1e-9) * r)
    mins_r = int(math.floor(mins / mr + 0.5) * mr)
    return Estimate(lo_r, hi_r, mins_r, dict(params))
