from remake_bot import engine, texts

BAL = {"technique": "airtouch", "length": "blades", "density": "medium", "last": "natural"}


def test_balayage_blades_estimate(cfg):
    e = engine.estimate(cfg, engine.clean_params(cfg, BAL))
    assert (e.price_min, e.price_max, e.minutes) == (250, 340, 300)
    t = texts.estimate(cfg, e, "example")
    assert "AirTouch / балаяж" in t and "≈ 250-340 BYN, ~5 ч" in t
    assert "Точная цена - после консультации мастера, ориентир такой." in t


def test_toning_short_thin_is_cheapest(cfg):
    e = engine.estimate(cfg, engine.clean_params(cfg, {"technique": "toning", "length": "shoulders",
                                                       "density": "thin", "last": "natural"}))
    assert (e.price_min, e.price_max, e.minutes) == (60, 80, 90)


def test_long_thick_old_color_costs_more_and_takes_longer(cfg):
    base = engine.estimate(cfg, engine.clean_params(cfg, BAL))
    hard = engine.estimate(cfg, engine.clean_params(cfg, {**BAL, "length": "below", "density": "thick", "last": "old"}))
    assert hard.price_min > base.price_min and hard.price_max > base.price_max and hard.minutes > base.minutes
    assert (hard.price_min, hard.price_max, hard.minutes) == (350, 500, 450)


def test_every_technique_grows_with_length(cfg):
    for t in cfg.calc["technique"]:
        prices = [engine.estimate(cfg, {**BAL, "technique": t["id"], "length": ln}).price_min
                  for ln in ("shoulders", "blades", "below")]
        assert prices == sorted(prices), t["id"]


def test_clean_params_rejects_unknown(cfg):
    assert engine.clean_params(cfg, {**BAL, "technique": "ombre-xxl"}) is None
    assert engine.clean_params(cfg, {**BAL, "length": None}) is None
    assert engine.clean_params(cfg, {"technique": "tone"}) is None
    assert engine.clean_params(cfg, {**BAL, "extra": 1}) == BAL


def test_examples_point_to_known_techniques(cfg):
    for ex in cfg.raw["examples"]:
        assert cfg.option("technique", ex["technique"]), ex


def test_analyze(cfg):
    a = lambda t: engine.analyze(cfg, t)
    assert a("Где вы находитесь?").faq == ["address"]
    assert a("сколько стоит окрашивание?").kind == "photo"
    assert a("хочу такой балаяж").kind == "photo"
    assert a("сколько стоит стрижка").kind == "price"
    assert a("а косметолог есть?").faq == ["cosmo"]
    assert a("позовите мастера").kind == "handoff"
    assert a("Добрый день").kind == "greeting"
    assert a("абырвалг").kind == "unknown"


def test_every_price_marked_approximate(cfg):
    assert "примерн" in texts.price_list(cfg).lower()
    assert "примерн" in cfg.raw["_note"].lower() and "примерно" in cfg.calc["_note"].lower()
