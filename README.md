# Окошко — сайт продукта и живой демо

- `public/` — статический сайт (одна страница).
- `src/worker.js` — `POST /api/chat`: живой демо ИИ-администратора «СмолБизнес».
- `src/knowledge.js` — база знаний демо: публичный текст сайта smolbiz.siyahkare.workers.dev.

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
