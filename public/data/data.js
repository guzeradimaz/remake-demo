/* Сгенерировано из bot/config.json и bot/faq.json: python -m remake_bot.sync_public. Не править руками. */
window.REMAKE = {
 "config": {
  "_note": "Все цены и время - ПРИМЕРНО (демо, ориентир по рынку Минска). Реальный прайс салона сюда. После правки: python -m remake_bot.sync_public",
  "timezone": "Europe/Minsk",
  "business": {
   "name": "Remake",
   "niche": "Салон красоты: волосы и косметология",
   "address": "Минск, пр-т Машерова 18",
   "phone": "+375 29 322-82-28",
   "phone_tel": "+375293228228",
   "telegram": "https://t.me/+375293228228",
   "messengers": "Telegram",
   "instagram": "remake_minsk",
   "maps": {
    "yandex": "https://yandex.by/maps/?text=%D0%A1%D0%B0%D0%BB%D0%BE%D0%BD%20Remake%20%D0%9C%D0%B8%D0%BD%D1%81%D0%BA%20%D0%BF%D1%80%D0%BE%D1%81%D0%BF%D0%B5%D0%BA%D1%82%20%D0%9C%D0%B0%D1%88%D0%B5%D1%80%D0%BE%D0%B2%D0%B0%2018"
   },
   "rating": "4.8 на Яндекс.Картах, 29 отзывов"
  },
  "booking": {
   "url": "https://dikidi.ru/1942078",
   "name": "DIKIDI"
  },
  "price_note": "Цены примерные (демо). Точную стоимость назовёт мастер на консультации.",
  "calc": {
   "_note": "Матрица окрашивания: цена «от-до» (BYN) и минуты по технике и длине + надбавки за густоту и прошлое окрашивание. ПРИМЕРНО.",
   "round_to": 10,
   "minutes_round_to": 30,
   "confidence_min": 0.6,
   "length": [
    {
     "id": "shoulders",
     "name": "До плеч"
    },
    {
     "id": "blades",
     "name": "До лопаток"
    },
    {
     "id": "below",
     "name": "Ниже лопаток"
    }
   ],
   "technique": [
    {
     "id": "tone",
     "name": "Однотон",
     "hint": "один цвет от корней до кончиков",
     "price": {
      "shoulders": [
       80,
       110
      ],
      "blades": [
       100,
       140
      ],
      "below": [
       130,
       180
      ]
     },
     "minutes": {
      "shoulders": 120,
      "blades": 150,
      "below": 180
     }
    },
    {
     "id": "toning",
     "name": "Тонирование",
     "hint": "оттенок поверх, без осветления",
     "price": {
      "shoulders": [
       60,
       80
      ],
      "blades": [
       75,
       100
      ],
      "below": [
       95,
       130
      ]
     },
     "minutes": {
      "shoulders": 90,
      "blades": 105,
      "below": 120
     }
    },
    {
     "id": "highlights",
     "name": "Мелирование",
     "hint": "светлые пряди по всей голове",
     "price": {
      "shoulders": [
       120,
       160
      ],
      "blades": [
       150,
       200
      ],
      "below": [
       190,
       250
      ]
     },
     "minutes": {
      "shoulders": 180,
      "blades": 210,
      "below": 240
     }
    },
    {
     "id": "airtouch",
     "name": "AirTouch / балаяж",
     "hint": "мягкий переход, светлые концы",
     "price": {
      "shoulders": [
       200,
       260
      ],
      "blades": [
       250,
       330
      ],
      "below": [
       310,
       400
      ]
     },
     "minutes": {
      "shoulders": 270,
      "blades": 300,
      "below": 360
     }
    },
    {
     "id": "complex",
     "name": "Сложное окрашивание",
     "hint": "несколько техник, яркие цвета, выход из тёмного",
     "price": {
      "shoulders": [
       250,
       330
      ],
      "blades": [
       320,
       420
      ],
      "below": [
       400,
       520
      ]
     },
     "minutes": {
      "shoulders": 300,
      "blades": 360,
      "below": 420
     }
    }
   ],
   "density": [
    {
     "id": "thin",
     "name": "Тонкие",
     "price": [
      0,
      0
     ],
     "minutes": 0
    },
    {
     "id": "medium",
     "name": "Средние",
     "price": [
      0,
      10
     ],
     "minutes": 0
    },
    {
     "id": "thick",
     "name": "Густые",
     "price": [
      20,
      40
     ],
     "minutes": 30
    }
   ],
   "last": [
    {
     "id": "natural",
     "name": "Не окрашивала",
     "price": [
      0,
      0
     ],
     "minutes": 0
    },
    {
     "id": "recent",
     "name": "До 3 месяцев назад",
     "price": [
      0,
      10
     ],
     "minutes": 0
    },
    {
     "id": "old",
     "name": "Давно, есть старая краска",
     "price": [
      20,
      60
     ],
     "minutes": 60
    }
   ]
  },
  "examples": [
   {
    "id": "balayage",
    "name": "Балаяж",
    "technique": "airtouch",
    "img": "ex-balayage.jpg"
   },
   {
    "id": "highlights",
    "name": "Мелирование",
    "technique": "highlights",
    "img": "ex-highlights.jpg"
   },
   {
    "id": "tone",
    "name": "Однотон",
    "technique": "tone",
    "img": "ex-tone.jpg"
   },
   {
    "id": "bright",
    "name": "Яркий цвет",
    "technique": "complex",
    "img": "ex-bright.jpg"
   }
  ],
  "categories": [
   {
    "id": "hair",
    "name": "Волосы"
   },
   {
    "id": "color",
    "name": "Окрашивание (до плеч)"
   },
   {
    "id": "cosmo",
    "name": "Косметология"
   }
  ],
  "services": [
   {
    "id": "cut_w",
    "category": "hair",
    "name": "Женская стрижка",
    "price": [
     35,
     50
    ],
    "minutes": 60
   },
   {
    "id": "cut_m",
    "category": "hair",
    "name": "Мужская стрижка",
    "price": [
     25,
     35
    ],
    "minutes": 45
   },
   {
    "id": "bangs",
    "category": "hair",
    "name": "Стрижка чёлки",
    "price": [
     10,
     15
    ],
    "minutes": 15
   },
   {
    "id": "styling",
    "category": "hair",
    "name": "Укладка",
    "price": [
     30,
     45
    ],
    "minutes": 45
   },
   {
    "id": "care",
    "category": "hair",
    "name": "Уход для волос",
    "price": [
     40,
     70
    ],
    "minutes": 60
   },
   {
    "id": "c_tone",
    "category": "color",
    "name": "Однотон",
    "price": [
     80,
     110
    ],
    "minutes": 120
   },
   {
    "id": "c_toning",
    "category": "color",
    "name": "Тонирование",
    "price": [
     60,
     80
    ],
    "minutes": 90
   },
   {
    "id": "c_high",
    "category": "color",
    "name": "Мелирование",
    "price": [
     120,
     160
    ],
    "minutes": 180
   },
   {
    "id": "c_air",
    "category": "color",
    "name": "AirTouch / балаяж",
    "price": [
     200,
     260
    ],
    "minutes": 270
   },
   {
    "id": "cos_clean",
    "category": "cosmo",
    "name": "Чистка лица",
    "price": [
     60,
     80
    ],
    "minutes": 90
   },
   {
    "id": "cos_peel",
    "category": "cosmo",
    "name": "Пилинг",
    "price": [
     50,
     80
    ],
    "minutes": 45
   },
   {
    "id": "cos_care",
    "category": "cosmo",
    "name": "Уходовая процедура",
    "price": [
     60,
     90
    ],
    "minutes": 60
   },
   {
    "id": "cos_consult",
    "category": "cosmo",
    "name": "Консультация косметолога",
    "price": [
     20,
     30
    ],
    "minutes": 30
   }
  ],
  "handoff": {
   "history_messages": 8,
   "human_keys": [
    "мастер",
    "администратор",
    "человек",
    "живой",
    "позвать",
    "жалоб",
    "переделать",
    "испортил",
    "сожгл",
    "аллерг",
    "жжет",
    "кожа головы"
   ]
  },
  "ai": {
   "model": "claude-sonnet-5",
   "max_tokens": 300
  }
 },
 "faq": {
  "_note": "Ответы бота на частые вопросы. Тексты - демо, уточнить у салона.",
  "price_keys": [
   "сколько стоит",
   "сколько будет",
   "цена",
   "цены",
   "стоимост",
   "прайс",
   "почем"
  ],
  "photo_keys": [
   "окрашиван",
   "покрас",
   "балаяж",
   "airtouch",
   "аиртач",
   "эиртач",
   "мелирован",
   "тонирован",
   "блонд",
   "осветл",
   "такой цвет",
   "хочу такой",
   "хочу такую",
   "как на фото"
  ],
  "greeting_keys": [
   " привет",
   " здравств",
   " добрый",
   " доброе",
   " hello",
   " hi "
  ],
  "items": [
   {
    "id": "address",
    "title": "📍 Адрес",
    "keys": [
     "адрес",
     "где вы",
     "где наход",
     "куда идти",
     "как добрат",
     "как пройти",
     "как доехать",
     "машерова"
    ],
    "answer": "Минск, пр-т Машерова 18. Маршрут - по кнопке Яндекс.Карт ниже."
   },
   {
    "id": "booking",
    "title": "🗓 Как записаться",
    "keys": [
     "запис",
     "окно",
     "окошк",
     "свободн",
     "время",
     "когда можно"
    ],
    "answer": "Свободное время видно в онлайн-записи DIKIDI - выберите услугу, мастера и время."
   },
   {
    "id": "cosmo",
    "title": "✨ Косметология",
    "keys": [
     "косметолог",
     "чистк",
     "пилинг",
     "лицо",
     "лица",
     "уход за кожей"
    ],
    "answer": "Косметолог тоже есть: чистки, пилинги, уходы. Список и время - в онлайн-записи."
   },
   {
    "id": "contacts",
    "title": "📞 Связаться",
    "keys": [
     "телефон",
     "номер",
     "позвонить",
     "телеграм",
     "telegram",
     "инстаграм",
     "instagram"
    ],
    "answer": "+375 29 322-82-28 (Telegram), Instagram @remake_minsk."
   }
  ]
 }
};
