"""Тексты бота (HTML). Короткие: не больше 3 строк на сообщение, где возможно."""
from __future__ import annotations

from html import escape

from .config import Config
from .engine import Estimate, Result

STEPS = 5
HONEST = "Точная цена - после консультации мастера, ориентир такой."


def dur(m: int) -> str:
    h, r = divmod(int(m), 60)
    return f"{h} ч {r} мин" if h and r else f"{h} ч" if h else f"{r} мин"


def num(x: float) -> str:
    return (f"{x:g}").replace(".", ",")


def rng(p: list) -> str:
    return num(p[0]) if p[0] == p[1] else f"{num(p[0])}-{num(p[1])}"


def greeting(cfg: Config) -> str:
    return (f"Здравствуйте! Это бот салона <b>{escape(cfg.business['name'])}</b> ✂️\n"
            "Посчитаю ориентир цены окрашивания по фото - за минуту.\n"
            "Нажмите «Рассчитать окрашивание».")


def menu() -> str:
    return "Выберите, что нужно 👇"


def step_current() -> str:
    return (f"<b>Шаг 1/{STEPS}.</b> Пришлите фото волос сейчас 📸\n"
            "Лучше при дневном свете, со спины.")


def step_desired() -> str:
    return f"<b>Шаг 2/{STEPS}.</b> Теперь фото желаемого результата - или выберите пример:"


def step_question(step: int) -> str:
    q = {3: "Какая длина волос?", 4: "Какая густота?", 5: "Когда последний раз окрашивали?"}[step]
    return f"<b>Шаг {step}/{STEPS}.</b> {q}"


def technique_q(no_ai: bool) -> str:
    head = "Фото получила 👍 " if no_ai else ""
    return f"{head}Какая техника ближе к желаемому?"


def params_line(cfg: Config, p: dict) -> str:
    return ", ".join([cfg.option("length", p["length"])["name"].lower(),
                      cfg.option("density", p["density"])["name"].lower(),
                      cfg.option("last", p["last"])["name"].lower()])


def estimate(cfg: Config, e: Estimate, source: str) -> str:
    head = {"photo": "По фото похоже на", "example": "Как на примере", "quiz": "Ваш вариант"}[source]
    tech = cfg.option("technique", e.params["technique"])["name"]
    return (f"{head}: <b>{escape(tech)}</b> · {escape(params_line(cfg, e.params))}\n"
            f"<b>≈ {e.price_min}-{e.price_max} BYN, ~{dur(e.minutes)}</b>\n"
            f"<i>{HONEST}</i>")


def unsure_client() -> str:
    return "Тут нужен взгляд мастера 🙂 Передаю фото - ответ придёт сюда."


def handoff_client() -> str:
    return "Передаю мастеру - ответ придёт сюда."


def price_list(cfg: Config) -> str:
    out = ["<b>Прайс</b> <i>(примерно, демо)</i>"]
    for c in cfg.raw["categories"]:
        out.append(f"\n<b>{escape(c['name'])}</b>")
        for s in cfg.raw["services"]:
            if s["category"] == c["id"]:
                out.append(f"• {escape(s['name'])} - {rng(s['price'])} BYN, ~{dur(s['minutes'])}")
    out.append(f"\n<i>{escape(cfg.raw['price_note'])}</i>")
    return "\n".join(out)


def faq_answer(cfg: Config, fid: str) -> str:
    return escape(cfg.faq_items[fid]["answer"])


def answer(cfg: Config, r: Result) -> str:
    return "\n".join(faq_answer(cfg, f) for f in r.faq)


def unknown() -> str:
    return "Не поняла вопрос 🙈 Могу посчитать окрашивание по фото или показать цены."


def admin_reply_to_client(text: str) -> str:
    return f"💬 <b>Мастер:</b>\n{escape(text)}"


def handoff_admin(name: str, username: str | None, question: str, history: list[tuple[str, str]],
                  extra: str = "") -> str:
    who = escape(name) + (f" (@{escape(username)})" if username else "")
    role = {"client": "👤", "bot": "🤖", "admin": "✂️"}
    hist = "\n".join(f"{role.get(r, '•')} {escape(t[:160])}" for r, t in history[-6:])
    return (f"🔔 <b>Вопрос мастеру</b> от {who}\n«{escape(question[:300])}»"
            + (f"\n{escape(extra)}" if extra else "") + (f"\n\n<b>История:</b>\n{hist}" if hist else ""))
