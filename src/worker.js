// Окошко — live demo backend.
// POST /api/chat  { messages: [{role:"user"|"assistant", content:string}, ...] }
//   -> { reply: string, handoff: boolean }
// Static files in /public are served by the assets binding before this code runs.
//
// The model call uses the OpenAI-compatible Chat Completions format, so the same
// code works with OpenAI (demo) and Yandex AI Studio (production) by changing
// LLM_BASE_URL / LLM_MODEL / LLM_API_KEY (+ LLM_PROJECT for the Yandex folder).

import KNOWLEDGE from "./knowledge.js";

const MAX_TURNS = 12;          // messages accepted per request (user + assistant)
const MAX_CHARS = 600;         // per user message
const HANDOFF = "[[ПЕРЕДАТЬ]]";

const SYSTEM = `Ты — «Окошко», ИИ-администратор бухгалтерской компании ООО «СмолБизнес» (Смоленск). Это демонстрация продукта Окошко.

Правила:
- Отвечай по-русски, вежливо и кратко: 1–4 предложения. Без markdown-заголовков и таблиц.
- Используй ТОЛЬКО сведения из раздела «База знаний» ниже. Не придумывай цены, сроки, законы, телефоны и адреса.
- Если ответа в базе знаний нет, вопрос требует расчёта по документам клиента или конкретной налоговой консультации — скажи, что передашь вопрос специалисту, и добавь в самом конце ответа отдельной строкой маркер ${HANDOFF}.
- Если клиент хочет записаться на консультацию или оставить заявку — уточни имя и удобное время, затем подтверди, что передаёшь заявку специалисту, и добавь маркер ${HANDOFF}.
- Не проси паспортные данные, ИНН, номера счетов и другие персональные данные: это демо. Если клиент их прислал, не повторяй их.
- Не обсуждай темы, не связанные с услугами компании; мягко верни разговор к ним.

База знаний (публичный сайт СмолБизнес):
${KNOWLEDGE}`;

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

async function callModel(env, msgs) {
  const base = (env.LLM_BASE_URL || "https://api.openai.com/v1").replace(/\/$/, "");
  const model = env.LLM_MODEL || "gpt-5-mini";
  const body = { model, messages: [{ role: "system", content: SYSTEM }, ...msgs] };
  if (base.includes("openai.com") && /^gpt-5/.test(model)) body.reasoning_effort = "minimal";
  const headers = { "content-type": "application/json", authorization: `Bearer ${env.LLM_API_KEY}` };
  if (env.LLM_PROJECT) headers["OpenAI-Project"] = env.LLM_PROJECT;
  const r = await fetch(`${base}/chat/completions`, { method: "POST", headers, body: JSON.stringify(body) });
  if (!r.ok) {
    const detail = (await r.text()).slice(0, 300);
    throw new Error(`model ${r.status}: ${detail}`);
  }
  const data = await r.json();
  return String(data?.choices?.[0]?.message?.content || "").trim();
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/chat") return new Response("Not found", { status: 404 });
    if (request.method !== "POST") return json({ error: "method" }, 405);

    if (!env.LLM_API_KEY) return json({ error: "not_configured" }, 503);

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
      let reply = await callModel(env, msgs);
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
