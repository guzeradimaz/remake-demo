# Remake: proposal, demos, site and the "How much is my coloring?" bot

A commercial proposal with live demos, made for Remake, a beauty salon in Minsk (18 Masherova Ave; hair and cosmetology). Two problems: the website linked from their Google profile (tonus-studio.by) does not open, and "how much is the coloring?" cannot be answered without a photo and the hair length, so the chat drags on and some clients leave. The salon already takes online bookings in DIKIDI, so nothing here books by itself: every answer carries a "Записаться" button to their DIKIDI page. The demos are concepts made without the business's involvement.

Live: https://guzerchuk.site/demo/remake/

| Path | What it is |
| --- | --- |
| `public/index.html` | Commercial proposal (КП): pains, offer, embedded demos, price, plan |
| `public/site/` | One-page site to replace the dead tonus-studio.by: services and prices (hair / coloring / cosmetology), the "Рассчитать окрашивание" calculator, coloring matrix by length, "4.8 on Yandex Maps" link (no invented reviews), works placeholders ("из Instagram"), address, DIKIDI and Telegram buttons, "Демо-версия" badge |
| `public/bot/` | Web emulator of the Telegram bot (client and master views): photo now + desired photo or example -> length, density, last coloring -> price range and time; unsure photo -> master with both photos. Works without a token |
| `public/insta/` | "How it looks in Instagram Direct": "хочу такой балаяж" photo -> 3 quick replies -> estimate + Записаться. Data in `insta/brand.js` |
| `public/shared/` | `engine.js` (the bot's price rules ported to JS) and `texts.js`, used by the site and both emulators |
| `public/data/data.js` | Generated from `bot/config.json` and `bot/faq.json` |
| `public/tokens.css` | Shared design tokens (ash + graphite, copper-toner accent, Oranienbaum + Commissioner) |
| `public/img/` | Stock photos from Wikimedia Commons, see `img/CREDITS.txt`. Not the salon's work |
| `bot/` | The real Telegram bot: Python 3.11+, aiogram 3, SQLite, Claude vision (optional), HTTP API on port 8828, pytest suite, Docker |
| `DEMO_SCRIPT.md` | 2-minute phone demo script and questions for the owner (Russian) |

## Prices and the coloring matrix

Everything is in **`bot/config.json`** (all values are placeholders, marked "примерно"):

* `calc.technique[]` - однотон, тонирование, мелирование, AirTouch/балаяж, сложное окрашивание; each has `price` and `minutes` per length (`shoulders`, `blades`, `below`);
* `calc.density[]`, `calc.last[]` - add-ons (BYN range and minutes) for hair density and the previous coloring;
* `calc.round_to`, `calc.minutes_round_to` - rounding of the result;
* `calc.confidence_min` - below this Claude confidence the photos go to a master instead of an automatic price;
* `examples[]` - example photos ("Балаяж", "Мелирование"...) mapped to a preset technique;
* `services` + `categories` - the price list on the site and in the bot;
* `booking.url` - the DIKIDI link behind every "Записаться" button.

FAQ answers (address, booking, cosmetology, contacts) are in `bot/faq.json`. After editing either file run

```bash
cd bot && python -m remake_bot.sync_public   # rewrites public/data/data.js and the price block in public/site/index.html
```

The site calculator, both emulators and the bot use the same matrix; `tests/test_js_engine.py` runs `public/shared/engine.js` in node and checks that all 135 combinations give the same price and time as the Python engine.

## Run the bot

```bash
cd bot
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # BOT_TOKEN from @BotFather, ADMIN_IDS, optional ANTHROPIC_API_KEY
.venv/bin/python -m remake_bot.main --check   # dry run without a token
.venv/bin/python -m remake_bot.main
.venv/bin/python -m pytest -q                # 37 tests, Telegram and Claude are faked
```

* "Рассчитать окрашивание" (or `/color`, or just sending a photo): photo of the hair now (optional) -> photo of the desired result or one of the examples -> length, density, last coloring with buttons.
* With `ANTHROPIC_API_KEY` both photos go to Claude (`claude-sonnet-5`, official `anthropic` SDK), which only picks a technique id from `config.json` and a confidence. The price and time are always computed by `engine.estimate`, so the model cannot quote its own price. The answer always says "Точная цена - после консультации мастера, ориентир такой."
* No key or an API error -> the client picks the technique with buttons (with short hints). An example photo needs no AI at all.
* Not hair or low confidence -> "Передаю мастеру": every admin gets both photos (captioned "Волосы сейчас" / "Хочу так"), the bot's guess and a "Ответить" button; the reply arrives to the client in the bot.
* Admin: `/admin` (today's estimates by source, open questions), `/clients` (history, reply).
* Demo commands (`DEMO_MODE=1`): `/demo_admin` (become a master), `/demo_reset`.

HTTP API (`127.0.0.1:8828`): `GET /api/health`, `POST /api/estimate` (JSON `technique, length, density, last`), `POST /api/photo?length=&density=&last=` (raw image body -> `estimate` / `handoff` / `quiz`), `POST /api/answer` (`{"text": ...}`). The static site works without it; to let the site recognise uploaded photos, proxy `/api/` to this port and call `/api/photo` from the upload tile.

## Docker and deploy

```bash
cd bot
cp .env.example .env && nano .env
docker compose up -d --build     # SQLite in the remake-state volume, port 8828 bound to localhost only
docker compose logs -f
```

The image runs `--check` at build time. Updating prices: edit `config.json`, `docker compose restart` (the file is mounted read-only). Without Docker use a systemd unit running `.venv/bin/python -m remake_bot.main` from `bot/`.

The static pages deploy with `cd .. && ./deploy.sh remake`. For a real launch copy `public/site/` with `tokens.css`, `img/`, `data/` and `shared/`, set `BOOKING_URL`, `TG_URL` and `BOT_URL` at the top of `site/index.html`, remove the "Демо-версия" badge, the demo bar and the `noindex` meta, and replace the stock photos with the salon's own works.

## Pointing a domain at the site

**If tonus-studio.by belongs to the salon** (check with the `.by` registrar, e.g. hoster.by / reg.by, who the registrant is):

1. At the registrar, set DNS: `A @ -> <server IP>` and `CNAME www -> tonus-studio.by` (or `A www -> <server IP>`). Delete old A/AAAA records pointing to the dead host. Wait for propagation (`dig +short tonus-studio.by`).
2. On the server copy the site to `/var/www/remake/` and add an nginx server block:

   ```nginx
   server {
       listen 80;
       server_name tonus-studio.by www.tonus-studio.by;
       root /var/www/remake;
       index index.html;
       location / { try_files $uri $uri/ =404; }
       # optional, for photo recognition on the site:
       # location /api/ { proxy_pass http://127.0.0.1:8828/api/; client_max_body_size 8m; }
   }
   ```

   `nginx -t && systemctl reload nginx`.
3. HTTPS: `certbot --nginx -d tonus-studio.by -d www.tonus-studio.by` (auto-renewal is installed by certbot; check with `certbot renew --dry-run`).

**If the domain is not theirs** (or ownership is unknown): register a new one (e.g. `remake-salon.by` or `remake.by` if free), do the same three steps for it.

**Then fix Google.** In Google Business Profile (business.google.com, or "Edit profile" in Google Search / Maps while signed in as the owner) -> Contact -> Website: replace `tonus-studio.by` with the working URL; add the DIKIDI link as the booking link (Bookings / Appointment URL). Changes go through review, usually within a day. Update the website field on Yandex Maps (Yandex Business) the same way.

## Connecting Instagram Direct (Instagram Messaging API)

The demo only simulates Direct (`public/insta/`). For real Direct: switch @remake_minsk to a Business account linked to a Facebook Page, create a Meta app with the Instagram product and `instagram_business_manage_messages` (App Review + Business Verification for production), subscribe a webhook to `messages`. On an incoming image, download it, `POST` it to `http://127.0.0.1:8828/api/photo` with the length/density/last answers collected by quick replies, and send the returned `text` plus a DIKIDI link back via the Graph API. `kind: "handoff"` -> leave the thread to a person and notify the master in Telegram. Replies are allowed within 24 hours of the client's last message.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
