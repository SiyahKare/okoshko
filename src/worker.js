// Окошко — live demo backend.
// POST /api/chat  { messages: [{role:"user"|"assistant", content:string}, ...] }
//   -> { reply: string, handoff: boolean }
// Static files in /public are served by the assets binding before this code runs.
//
// The answers come from Yandex AI Studio (Alice AI), connected the same way as the
// SmolBiz site assistant. Secrets: YANDEX_API_KEY, YANDEX_FOLDER_ID. Setting: YANDEX_MODEL.

import { KNOWLEDGE_RU, KNOWLEDGE_EN } from "./knowledge.js";

const YANDEX_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion";
const MAX_TURNS = 12;          // messages accepted per request (user + assistant)
const MAX_CHARS = 600;         // per user message
const HANDOFF = "[[ПЕРЕДАТЬ]]";

const LANG_NAME = { ru: "русском", en: "английском", tr: "турецком" };

// Russian conversations get the Russian site text; English and Turkish ones the English text
// (the two versions of the SmolBiz site carry the same facts).
function systemPrompt(lang, useRu) {
  const fallback = LANG_NAME[lang] || "русском";
  return `Ты — «Окошко», ИИ-администратор бухгалтерской компании ООО «СмолБизнес» (SmolBiz, Смоленск). Это демонстрация продукта Окошко.

Правила:
- Отвечай на языке последнего сообщения клиента: русском, английском или турецком. Если язык неясен — на ${fallback}.
- Отвечай вежливо и кратко: 1–4 предложения. Без markdown-заголовков и таблиц.
- Используй ТОЛЬКО сведения из раздела «База знаний» ниже. Не придумывай цены, сроки, законы, телефоны и адреса.
- Если ответа в базе знаний нет, вопрос требует расчёта по документам клиента или конкретной налоговой консультации — скажи, что передашь вопрос специалисту, и добавь в самом конце ответа отдельной строкой маркер ${HANDOFF}.
- Если клиент хочет записаться на консультацию или оставить заявку — уточни имя и удобное время, затем подтверди, что передаёшь заявку специалисту, и добавь маркер ${HANDOFF}.
- Не проси паспортные данные, ИНН, номера счетов и другие персональные данные: это демо. Если клиент их прислал, не повторяй их.
- Не обсуждай темы, не связанные с услугами компании; мягко верни разговор к ним.

База знаний (публичный сайт СмолБизнес):
${useRu ? KNOWLEDGE_RU : KNOWLEDGE_EN}`;
}

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

function cleanMessages(input) {
  if (!Array.isArray(input) || input.length === 0) return null;
  const msgs = input.slice(-MAX_TURNS).map((m) => ({
    role: m && m.role === "assistant" ? "assistant" : "user",
    content: String((m && m.content) || "").slice(0, MAX_CHARS).trim(),
  })).filter((m) => m.content);
  if (!msgs.length || msgs[msgs.length - 1].role !== "user") return null;
  return msgs;
}

async function callModel(env, msgs, system) {
  const r = await fetch(YANDEX_URL, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      authorization: `Api-Key ${env.YANDEX_API_KEY}`,
      "x-folder-id": env.YANDEX_FOLDER_ID,
      "x-data-logging-enabled": "false",
    },
    body: JSON.stringify({
      modelUri: `gpt://${env.YANDEX_FOLDER_ID}/${env.YANDEX_MODEL || "aliceai-llm-flash"}/latest`,
      completionOptions: { stream: false, temperature: 0.3, maxTokens: "500" },
      messages: [{ role: "system", text: system }, ...msgs.map((m) => ({ role: m.role, text: m.content }))],
    }),
    signal: AbortSignal.timeout(15000),
    redirect: "manual",
  });
  // Status only: no visitor text or key in the logs. 401 key, 403 role, 400 folder or model name.
  if (!r.ok) throw new Error(`yandex ${r.status}`);
  const data = await r.json();
  const text = String(data?.result?.alternatives?.[0]?.message?.text || "").trim();
  if (!text) throw new Error("yandex empty answer");
  return text;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/chat") return new Response("Not found", { status: 404 });
    if (request.method !== "POST") return json({ error: "method" }, 405);

    // Only our own pages may spend the model quota.
    const origin = request.headers.get("origin");
    if (origin && origin !== url.origin) return json({ error: "origin" }, 403);

    if (!env.YANDEX_API_KEY || !env.YANDEX_FOLDER_ID) return json({ error: "not_configured" }, 503);

    if (env.RL) {
      const ip = request.headers.get("cf-connecting-ip") || "anon";
      try {
        const { success } = await env.RL.limit({ key: ip });
        if (!success) return json({ error: "rate_limited" }, 429);
      } catch (_) { /* limiter unavailable: continue */ }
    }

    let payload;
    try { payload = await request.json(); } catch (_) { return json({ error: "bad_json" }, 400); }
    const msgs = cleanMessages(payload && payload.messages);
    if (!msgs) return json({ error: "bad_messages" }, 400);

    try {
      const lang = ["ru", "en", "tr"].includes(payload.lang) ? payload.lang : "ru";
      const lastUser = msgs[msgs.length - 1].content;
      const useRu = /[А-Яа-яЁё]/.test(lastUser) || (lang === "ru" && !/[A-Za-zÇĞİÖŞÜçğıöşü]{3,}/.test(lastUser));
      let reply = await callModel(env, msgs, systemPrompt(lang, useRu));
      const handoff = reply.includes(HANDOFF);
      reply = reply.split(HANDOFF).join("").trim();
      if (!reply) reply = "Передаю ваш вопрос специалисту.";
      return json({ reply, handoff });
    } catch (e) {
      console.error(String(e));
      return json({ error: "model_error" }, 502);
    }
  },
};
