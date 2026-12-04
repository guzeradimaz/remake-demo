/* Remake: the same rules as bot/remake_bot/engine.py (coloring price from the config.json matrix + question matching).
   Used by the site calculator and the bot / Direct emulators; bot/tests/test_js_engine.py checks both give equal results.
   Works in the browser (window.RemakeEngine) and in node (module.exports). Data: {config, faq} from data/data.js. */
(function (root) {
  'use strict';
  const MAX_FAQ = 2;
  const PARAMS = ['technique', 'length', 'density', 'last'];

  function norm(text) {
    let t = String(text || '').toLowerCase().replace(/ё/g, 'е');
    t = t.replace(/[^\p{L}\p{N}_\s]/gu, ' ');
    return ' ' + t.replace(/\s+/g, ' ').trim() + ' ';
  }
  const has = (t, keys) => keys.some(k => t.includes(k));
  const result = (kind, o) => Object.assign({kind, faq: [], reason: ''}, o || {});
  const opt = (cfg, group, id) => cfg.calc[group].find(o => o.id === id) || null;

  function analyze(data, text) {
    const cfg = data.config, f = data.faq, t = norm(text);
    if (has(t, cfg.handoff.human_keys)) return result('handoff', {reason: 'human'});
    const faq = f.items.filter(it => has(t, it.keys)).map(it => it.id).slice(0, MAX_FAQ);
    if (has(t, f.photo_keys)) return result('photo');
    if (faq.length) return result('answer', {faq});
    if (has(t, f.price_keys)) return result('price');
    if (has(t, f.greeting_keys)) return result('greeting');
    return result('unknown');
  }

  function cleanParams(data, p) {
    const out = {};
    for (const k of PARAMS) {
      const v = p[k];
      if (typeof v !== 'string' || !opt(data.config, k, v)) return null;
      out[k] = v;
    }
    return out;
  }

  function estimate(data, params) {
    const cfg = data.config, c = cfg.calc, ln = params.length;
    const tech = opt(cfg, 'technique', params.technique);
    const den = opt(cfg, 'density', params.density), last = opt(cfg, 'last', params.last);
    const lo = tech.price[ln][0] + den.price[0] + last.price[0];
    const hi = tech.price[ln][1] + den.price[1] + last.price[1];
    const mins = tech.minutes[ln] + den.minutes + last.minutes;
    const r = c.round_to, mr = c.minutes_round_to;
    return {price_min: Math.floor(lo / r + 1e-9) * r, price_max: Math.ceil(hi / r - 1e-9) * r,
            minutes: Math.floor(mins / mr + 0.5) * mr, params: Object.assign({}, params)};
  }

  const api = {norm, analyze, cleanParams, estimate, opt, PARAMS};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.RemakeEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
