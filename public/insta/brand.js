/* Brand data for the Direct emulator (insta/index.html) and the bot emulator. Prices come from ../data/data.js
   (generated from bot/config.json), so both emulators calculate exactly like the Telegram bot and the site.
   Sample photos are stock images from Wikimedia Commons (see img/CREDITS.txt), not the salon's works.
   In the real bot the technique comes from Claude vision; here it is preset per sample. */
window.BRAND = {
  name: 'Remake',
  handle: 'remake_minsk',
  initials: 'R',
  category: 'Салон красоты',
  rating: '4.8 на Яндекс.Картах',
  address: 'Минск, пр-т Машерова 18',
  phoneTel: '+375293228228',
  links: { back: '../', site: '../site/', bot: '../bot/' },
  demo: {
    start: '21:14',
    client: { name: 'Клиентка (демо)', handle: 'client.demo', initials: 'К' }
  },
  /* kind: current = «волосы сейчас»; desired = «хочу так» (technique + confidence as Claude would return) */
  samples: [
    { id: 'now', kind: 'current', img: '../img/hair-now.jpg', label: 'Мои волосы сейчас', ask: 'Вот мои волосы сейчас' },
    { id: 'balayage', kind: 'desired', img: '../img/ex-balayage.jpg', label: 'Хочу такой балаяж', ask: 'Хочу такой балаяж, сколько будет?', technique: 'airtouch', confidence: 0.84 },
    { id: 'highlights', kind: 'desired', img: '../img/ex-highlights.jpg', label: 'Мелирование', ask: 'А такое мелирование?', technique: 'highlights', confidence: 0.78 },
    { id: 'bright', kind: 'desired', img: '../img/ex-bright.jpg', label: 'Сложный цвет', ask: 'Сделаете такое?', technique: 'complex', confidence: 0.45 }
  ],
  /* the Direct demo asks the 3 questions with quick replies, defaults for autoplay */
  defaults: { length: 'blades', density: 'medium', last: 'natural' },
  quick: ['Сколько стоит окрашивание?', 'Где вы находитесь?', 'Косметолог есть?'],
  replies: ['Добрый вечер! По фото - да, сделаем. Ориентир 340-490 BYN, нужна консультация. Записать?', 'Пришлите, пожалуйста, фото при дневном свете - подскажу точнее.'],
  stats: { answered: 11, handed: 1 }
};
