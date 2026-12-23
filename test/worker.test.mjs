// Runs the Worker with a fake Yandex reply: node test/worker.test.mjs
import assert from "node:assert/strict";
import worker from "../src/worker.js";

const env = { YANDEX_API_KEY: "k", YANDEX_FOLDER_ID: "f1", YANDEX_MODEL: "aliceai-llm-flash" };
const post = (content, { e = env, origin = "https://x.test", lang = "ru" } = {}) =>
  worker.fetch(new Request("https://x.test/api/chat", {
    method: "POST", headers: { origin, "content-type": "application/json" },
    body: JSON.stringify({ messages: [{ role: "user", content }], lang }),
  }), e);
let sent, status = 200, answer = "Готово.";
globalThis.fetch = async (url, init) => {
  sent = { url, headers: init.headers, body: JSON.parse(init.body) };
  return new Response(JSON.stringify({ result: { alternatives: [{ message: { text: answer } }] } }), { status });
};
console.error = () => {};

let r = await post("Сколько стоит ООО?");
assert.deepEqual(await r.json(), { reply: "Готово.", handoff: false });
assert.equal(sent.body.modelUri, "gpt://f1/aliceai-llm-flash/latest");
assert.equal(sent.headers.authorization, "Api-Key k");
assert.equal(sent.headers["x-data-logging-enabled"], "false");
assert.deepEqual(sent.body.messages.at(-1), { role: "user", text: "Сколько стоит ООО?" });
answer = "Передам специалисту.\n[[ПЕРЕДАТЬ]]";
assert.deepEqual(await (await post("Запишите меня")).json(), { reply: "Передам специалисту.", handoff: true });
status = 403;
r = await post("Тест"); assert.equal(r.status, 502); assert.equal((await r.json()).error, "model_error");
status = 200; answer = "";
assert.equal((await post("Тест")).status, 502);
assert.equal((await post("Тест", { e: {} })).status, 503);
assert.equal((await post("Тест", { origin: "https://evil.test" })).status, 403);
console.log("ok");
