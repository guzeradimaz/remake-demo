/* Remake: message texts for the web emulators, same wording as bot/remake_bot/texts.py. Needs data/data.js + engine.js. */
(function (root) {
  'use strict';
  const D = root.REMAKE, C = D.config, E = root.RemakeEngine;
  const STEPS = 5;
  const HONEST = 'Точная цена - после консультации мастера, ориентир такой.';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const dur = m => { const h = Math.floor(m / 60), r = m % 60; return h && r ? h + ' ч ' + r + ' мин' : h ? h + ' ч' : r + ' мин'; };
  const num = x => String(x).replace('.', ',');
  const rng = p => p[0] === p[1] ? num(p[0]) : num(p[0]) + '-' + num(p[1]);
  const faqItem = id => D.faq.items.find(f => f.id === id);
  const paramsLine = p => ['length', 'density', 'last'].map(k => E.opt(C, k, p[k]).name.toLowerCase()).join(', ');

  const T = {
    esc, dur, rng, paramsLine, faqItem, HONEST, STEPS,
    greeting: () => 'Здравствуйте! Это бот салона <b>' + esc(C.business.name) + '</b> ✂️<br>Посчитаю ориентир цены окрашивания по фото - за минуту.<br>Нажмите «Рассчитать окрашивание».',
    menu: () => 'Выберите, что нужно 👇',
    stepCurrent: () => '<b>Шаг 1/' + STEPS + '.</b> Пришлите фото волос сейчас 📸<br>Лучше при дневном свете, со спины.',
    stepDesired: () => '<b>Шаг 2/' + STEPS + '.</b> Теперь фото желаемого результата - или выберите пример:',
    stepQuestion: step => '<b>Шаг ' + step + '/' + STEPS + '.</b> ' + {3: 'Какая длина волос?', 4: 'Какая густота?', 5: 'Когда последний раз окрашивали?'}[step],
    techniqueQ: noAi => (noAi ? 'Фото получила 👍 ' : '') + 'Какая техника ближе к желаемому?',
    estimate: (e, source) => ({photo: 'По фото похоже на', example: 'Как на примере', quiz: 'Ваш вариант'}[source]) + ': <b>' +
      esc(E.opt(C, 'technique', e.params.technique).name) + '</b> · ' + esc(paramsLine(e.params)) +
      '<br><b class="est">≈ ' + e.price_min + '-' + e.price_max + ' BYN, ~' + dur(e.minutes) + '</b><br><i class="muted">' + HONEST + '</i>',
    unsureClient: () => 'Тут нужен взгляд мастера 🙂 Передаю фото - ответ придёт сюда.',
    handoffClient: () => 'Передаю мастеру - ответ придёт сюда.',
    priceList(){
      let h = '<b>Прайс</b> <span class="muted">(примерно, демо)</span>';
      C.categories.forEach(c => {
        h += '<br><br><b>' + esc(c.name) + '</b>';
        C.services.filter(s => s.category === c.id).forEach(s => { h += '<br>• ' + esc(s.name) + ' - ' + rng(s.price) + ' BYN, ~' + dur(s.minutes); });
      });
      return h + '<br><br><i class="muted">' + esc(C.price_note) + '</i>';
    },
    faq: id => esc(faqItem(id).answer),
    answer: r => r.faq.map(id => esc(faqItem(id).answer)).join('<br>'),
    unknown: () => 'Не поняла вопрос 🙈 Могу посчитать окрашивание по фото или показать цены.',
    adminReply: t => '💬 <b>Мастер:</b><br>' + esc(t)
  };
  root.RemakeTexts = T;
})(window);
