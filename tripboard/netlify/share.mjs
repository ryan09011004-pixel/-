// 트립보드 '같이 하기' 저장소 (Netlify Blobs). 코드 6자리 = 여행 하나.
import { connectLambda, getStore } from "@netlify/blobs";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET,POST,OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Cache-Control": "no-store", "Content-Type": "application/json" };
const ok = (code, body) => ({ statusCode: code, headers: CORS, body: JSON.stringify(body) });
const CODE = /^[A-Z0-9]{6}$/;
export const handler = async (event) => {
  if (event.httpMethod === "OPTIONS") return { statusCode: 204, headers: CORS, body: "" };
  connectLambda(event);
  const store = getStore({ name: "tripboard-shared" });
  if (event.httpMethod === "GET") {
    const code = String(event.queryStringParameters?.code || "").toUpperCase();
    if (!CODE.test(code)) return ok(400, { error: "bad_code" });
    const d = await store.get(code, { type: "json" });
    return d ? ok(200, d) : ok(404, { error: "not_found" });
  }
  if (event.httpMethod === "POST") {
    let b; try { b = JSON.parse(event.isBase64Encoded ? Buffer.from(event.body || "", "base64").toString() : event.body || "{}"); } catch { return ok(400, { error: "bad_json" }); }
    const code = String(b.code || "").toUpperCase();
    if (!CODE.test(code) || !b.state || typeof b.state !== "object") return ok(400, { error: "bad_request" });
    const body = JSON.stringify(b.state); if (body.length > 400000) return ok(413, { error: "too_big" });
    const at = Date.now();
    await store.setJSON(code, { state: b.state, at, by: String(b.by || "").slice(0, 40) });
    return ok(200, { at });
  }
  return ok(405, { error: "method" });
};
