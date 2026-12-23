# Окошко — сайт продукта и живой демо

ИИ-администратор для малого бизнеса с живым демо на трёх языках (RU / EN / TR).

> Продукт [SiyahKare](https://siyahkare.com) · Статус: работает · [Демо](https://okoshko.siyahkare.com) · [Страница продукта](https://siyahkare.com/#/products/okoshko)

- `public/index.html` — сайт на русском (мастер). `public/en/`, `public/tr/` — генерируются: `python3 build.py` (переводы в `build.py`; сборка падает, если остался непереведённый русский текст).
- `src/worker.js` — `POST /api/chat`: живой демо ИИ-администратора «СмолБизнес».
- `src/knowledge.js` — база знаний демо: публичный текст сайта smolbiz.siyahkare.workers.dev (RU и EN). Бот отвечает на языке клиента: русский, английский, турецкий.

Отвечает Alice AI LLM Flash через Yandex AI Studio, подключение такое же, как у ассистента СмолБизнес.

| Переменная | Где | Значение |
| --- | --- | --- |
| `YANDEX_API_KEY` | секрет в Cloudflare (Settings → Variables and Secrets) | API-ключ сервисного аккаунта с ролью `ai.languageModels.user` |
| `YANDEX_FOLDER_ID` | секрет в Cloudflare | ID каталога Yandex Cloud |
| `YANDEX_MODEL` | `wrangler.jsonc` | `aliceai-llm-flash` |

Без двух секретов демо отвечает «скоро заработает», сайт работает как обычно. Тест: `node test/worker.test.mjs`.
Лимит: 15 запросов в минуту с одного IP, 8 вопросов за сессию в браузере.

Деплой: Cloudflare Workers Builds, `npx wrangler deploy` при пуше в `main`.
Адрес: https://okoshko.siyahkare.workers.dev
