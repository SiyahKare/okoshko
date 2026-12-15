# Окошко — сайт продукта и живой демо

ИИ-администратор для малого бизнеса с живым демо на трёх языках (RU / EN / TR).

> Продукт [SiyahKare](https://siyahkare.com) · Статус: работает · [Демо](https://okoshko.siyahkare.workers.dev) · [Страница продукта](https://siyahkare.com/#/products/okoshko)

- `public/index.html` — сайт на русском (мастер). `public/en/`, `public/tr/` — генерируются: `python3 build.py` (переводы в `build.py`; сборка падает, если остался непереведённый русский текст).
- `src/worker.js` — `POST /api/chat`: живой демо ИИ-администратора «СмолБизнес».
- `src/knowledge.js` — база знаний демо: публичный текст сайта smolbiz.siyahkare.workers.dev (RU и EN). Бот отвечает на языке клиента: русский, английский, турецкий.

Модель вызывается в формате OpenAI Chat Completions, поэтому тот же код работает
с OpenAI (демо) и Yandex AI Studio (рабочая версия): меняются только переменные.

| Переменная | Где | Значение |
| --- | --- | --- |
| `LLM_API_KEY` | секрет в Cloudflare (Settings → Variables and Secrets) | ключ API |
| `LLM_BASE_URL` | `wrangler.jsonc` | `https://api.openai.com/v1` |
| `LLM_MODEL` | `wrangler.jsonc` | `gpt-5-mini` |
| `LLM_PROJECT` | необязательно | для Yandex — ID каталога |

Без `LLM_API_KEY` демо отвечает «скоро заработает», сайт работает как обычно.
Лимит: 15 запросов в минуту с одного IP, 8 вопросов за сессию в браузере.

Деплой: Cloudflare Workers Builds, `npx wrangler deploy` при пуше в `main`.
Адрес: https://okoshko.siyahkare.workers.dev
