"""public/shared/engine.js (сайт и эмуляторы) считает окрашивание и разбирает вопросы так же, как бот."""
import itertools
import json
import shutil
import subprocess

import pytest

from remake_bot import engine

from .conftest import BOT

ENGINE = BOT.parent / "public" / "shared" / "engine.js"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node не установлен")

QUESTIONS = ["Где вы находитесь?", "как добраться", "сколько стоит окрашивание?", "хочу такой балаяж",
             "сколько стоит стрижка", "прайс", "позовите мастера", "Добрый день", "абырвалг", "телефон",
             "есть окошко на субботу?", "пр-т Машерова", "а косметолог есть?", "привет, почём airtouch?"]


def node(expr: str):
    js = (f"const E=require({json.dumps(str(ENGINE))});"
          f"const D={{config:require({json.dumps(str(BOT / 'config.json'))}),faq:require({json.dumps(str(BOT / 'faq.json'))})}};"
          f"console.log(JSON.stringify({expr}))")
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def test_analyze_matches(cfg):
    js = node(f"{json.dumps(QUESTIONS, ensure_ascii=False)}.map(q=>E.analyze(D,q))")
    assert js == [engine.analyze(cfg, q).as_dict() for q in QUESTIONS]


def test_estimate_matches_for_all_combinations(cfg):
    c = cfg.calc
    combos = [{"technique": t["id"], "length": ln["id"], "density": d["id"], "last": la["id"]}
              for t, ln, d, la in itertools.product(c["technique"], c["length"], c["density"], c["last"])]
    assert len(combos) == 5 * 3 * 3 * 3
    js = node(f"{json.dumps(combos)}.map(p=>E.estimate(D,E.cleanParams(D,p)))")
    assert js == [engine.estimate(cfg, engine.clean_params(cfg, p)).as_dict() for p in combos]


def test_examples_give_same_price(cfg):
    combos = [{"technique": ex["technique"], "length": "blades", "density": "medium", "last": "natural"}
              for ex in cfg.raw["examples"]]
    js = node(f"{json.dumps(combos)}.map(p=>E.estimate(D,p))")
    assert [(r["price_min"], r["price_max"], r["minutes"]) for r in js] == \
        [(e.price_min, e.price_max, e.minutes) for e in (engine.estimate(cfg, p) for p in combos)]


def test_clean_params_rejects_same(cfg):
    bad = [{"technique": "perm", "length": "blades", "density": "medium", "last": "natural"},
           {"technique": "tone", "length": "xxl", "density": "medium", "last": "natural"}, {"technique": "tone"}]
    assert node(f"{json.dumps(bad)}.map(p=>E.cleanParams(D,p))") == [None, None, None]
