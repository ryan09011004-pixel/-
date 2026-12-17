// 트립보드 계정: 아이디·비밀번호로 로그인해서 어느 기기에서든 내 여행을 이어서 쓴다 (Netlify Blobs).
// 비밀번호는 scrypt 해시로만 저장하고, 로그인하면 무작위 토큰을 준다 (저장소에는 토큰의 해시만 둔다).
import { connectLambda, getStore } from "@netlify/blobs";
import { randomBytes, scryptSync, timingSafeEqual, createHash } from "node:crypto";

const ORIGIN = /^https:\/\/([a-z0-9-]+--)?admirable-mermaid-77c72c\.netlify\.app$/;
const ID = /^[a-z0-9_]{3,20}$/, TRIP = /^[A-Za-z0-9_-]{1,40}$/;
const sha = (s) => createHash("sha256").update(s).digest("hex");
const hashPw = (pw, salt) => scryptSync(pw, salt, 32, { N: 16384, r: 8, p: 1 }).toString("hex");

export const handler = async (event) => {
  const origin = String(event.headers?.origin || "");
  const head = { "Access-Control-Allow-Origin": ORIGIN.test(origin) ? origin : "https://admirable-mermaid-77c72c.netlify.app",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS", "Access-Control-Allow-Headers": "Content-Type,Authorization", "Cache-Control": "no-store", "Content-Type": "application/json", "Vary": "Origin" };
  const out = (code, body) => ({ statusCode: code, headers: head, body: JSON.stringify(body) });
  if (event.httpMethod === "OPTIONS") return { statusCode: 204, headers: head, body: "" };
  if (origin && !ORIGIN.test(origin)) return out(403, { error: "origin" });
  connectLambda(event);
  const users = getStore({ name: "tripboard-users" }), sessions = getStore({ name: "tripboard-sessions" }), trips = getStore({ name: "tripboard-trips" }), sums = getStore({ name: "tripboard-sums" });

  let b = {};
  if (event.httpMethod === "POST") {
    const raw = event.isBase64Encoded ? Buffer.from(event.body || "", "base64").toString() : event.body || "{}";
    if (raw.length > 450000) return out(413, { error: "too_big" });
    try { b = JSON.parse(raw); } catch { return out(400, { error: "bad_json" }); }
  }
  const q = event.queryStringParameters || {};
  const op = String(b.op || q.op || "");

  // 가입 · 로그인
  if (op === "signup" || op === "login") {
    if (event.httpMethod !== "POST") return out(405, { error: "method" });
    const id = String(b.id || "").trim().toLowerCase(), pw = String(b.pw || "");
    if (!ID.test(id)) return out(400, { error: "bad_id" });
    if (pw.length < 6 || pw.length > 100) return out(400, { error: "bad_pw" });
    let u = await users.get(id, { type: "json" });
    if (op === "signup") {
      if (u) return out(409, { error: "taken" });
      const salt = randomBytes(16).toString("hex");
      u = { salt, hash: hashPw(pw, salt), created: Date.now(), fails: [] };
      await users.setJSON(id, u);
      await sums.setJSON("idx/" + id, {});   // 빈 목록을 미리 만들어 둔다 (없는 키를 읽으면 '없음'이 1분쯤 캐시됨)
    } else {
      if (!u) return out(401, { error: "wrong" });
      const now = Date.now(), recent = (u.fails || []).filter(t => now - t < 15 * 60e3);
      if (recent.length >= 8) return out(429, { error: "locked" });
      const ok = timingSafeEqual(Buffer.from(hashPw(pw, u.salt), "hex"), Buffer.from(u.hash, "hex"));
      if (!ok) { u.fails = [...recent, now]; await users.setJSON(id, u); return out(401, { error: "wrong" }); }
      if (recent.length) { u.fails = []; await users.setJSON(id, u); }
    }
    const token = randomBytes(32).toString("base64url");
    await sessions.setJSON(sha(token), { id, at: Date.now() });
    return out(200, { id, token });
  }

  // 그 밖의 요청은 로그인 토큰이 있어야 한다
  const tok = String(event.headers?.authorization || "").replace(/^Bearer\s+/i, "");
  if (tok.length < 20) return out(401, { error: "auth" });
  const ses = await sessions.get(sha(tok), { type: "json" });
  if (!ses?.id) return out(401, { error: "auth" });
  const me = ses.id, key = (t) => `${me}/${t}`;

  if (op === "logout") { await sessions.delete(sha(tok)); return out(200, { ok: true }); }
  if (op === "me") return out(200, { id: me });
  // 목록은 계정마다 한 장(index)에 모아 둔다: 저장소의 list()는 새 글이 늦게(최대 1분) 보이기 때문
  const readIdx = async () => (await sums.get("idx/" + me, { type: "json" }).catch(() => null)) || {};
  const writeIdx = (x) => sums.setJSON("idx/" + me, x);
  if (op === "list") {
    const idx = await readIdx();
    return out(200, { rows: Object.entries(idx).map(([id, sm]) => ({ id, ...sm })) });
  }
  const trip = String(b.trip || q.trip || "");
  if (!TRIP.test(trip)) return out(400, { error: "bad_trip" });
  if (op === "get") { const d = await trips.get(key(trip), { type: "json" }); return d ? out(200, d) : out(404, { error: "not_found" }); }
  if (op === "save") {
    if (!b.state || typeof b.state !== "object") return out(400, { error: "bad_state" });
    const sm = b.sum && typeof b.sum === "object" ? { ...b.sum } : {};
    for (const k of Object.keys(sm)) if (typeof sm[k] === "string") sm[k] = sm[k].slice(0, k === "hint" ? 600 : 100);
    await trips.setJSON(key(trip), { state: b.state, at: Date.now() });
    const idx = await readIdx(); idx[trip] = sm; await writeIdx(idx);
    return out(200, { ok: true });
  }
  if (op === "del") { await trips.delete(key(trip)); const idx = await readIdx(); delete idx[trip]; await writeIdx(idx); return out(200, { ok: true }); }
  return out(400, { error: "op" });
};
