// 트립보드 계정: 아이디·비밀번호로 로그인해서 어느 기기에서든 내 여행을 이어서 쓴다 (Netlify Blobs).
// 구글(ID 토큰)·네이버(OAuth)로도 로그인할 수 있다. 키는 Netlify 환경 변수에만 둔다:
//   GOOGLE_CLIENT_ID, NAVER_CLIENT_ID, NAVER_CLIENT_SECRET
// 비밀번호는 scrypt 해시로만 저장하고, 로그인하면 무작위 토큰을 준다 (저장소에는 토큰의 해시만 둔다).
import { connectLambda, getStore } from "@netlify/blobs";
import { randomBytes, scryptSync, timingSafeEqual, createHash } from "node:crypto";

const ORIGIN = /^https:\/\/([a-z0-9-]+--)?admirable-mermaid-77c72c\.netlify\.app$/;
const ID = /^[a-z0-9_]{3,20}$/, TRIP = /^[A-Za-z0-9_-]{1,40}$/;
const SITE = "https://admirable-mermaid-77c72c.netlify.app";
const NAVER_CB = SITE + "/.netlify/functions/account";   // 구글·네이버에 등록하는 돌아오는 주소 (물음표 없이)
const sha = (s) => createHash("sha256").update(s).digest("hex");
const hashPw = (pw, salt) => scryptSync(pw, salt, 32, { N: 16384, r: 8, p: 1 }).toString("hex");

export const handler = async (event) => {
  const origin = String(event.headers?.origin || "");
  const head = { "Access-Control-Allow-Origin": ORIGIN.test(origin) ? origin : "https://admirable-mermaid-77c72c.netlify.app",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS", "Access-Control-Allow-Headers": "Content-Type,Authorization", "Cache-Control": "no-store", "Content-Type": "application/json", "Vary": "Origin" };
  const out = (code, body) => ({ statusCode: code, headers: head, body: JSON.stringify(body) });
  if (event.httpMethod === "OPTIONS") return { statusCode: 204, headers: head, body: "" };
  // 돌아오는 주소는 하나라서 내용으로 구분한다: 구글은 g_csrf_token 폼, 네이버는 ?code=&state=
  const qs = event.queryStringParameters || {};
  const ctype = String(event.headers?.["content-type"] || "");
  let qop = String(qs.op || "");
  if (!qop && event.httpMethod === "POST" && /x-www-form-urlencoded/.test(ctype)) qop = "google_cb";
  if (!qop && event.httpMethod === "GET" && qs.state && (qs.code || qs.error)) qop = "naver_cb";
  if (origin && !ORIGIN.test(origin) && qop !== "google_cb") return out(403, { error: "origin" });   // google_cb는 구글 화면에서 보내는 폼
  connectLambda(event);
  const users = getStore({ name: "tripboard-users" }), sessions = getStore({ name: "tripboard-sessions" }), trips = getStore({ name: "tripboard-trips" }), sums = getStore({ name: "tripboard-sums" });

  let b = {};
  if (event.httpMethod === "POST" && qop !== "google_cb") {
    const raw = event.isBase64Encoded ? Buffer.from(event.body || "", "base64").toString() : event.body || "{}";
    if (raw.length > 450000) return out(413, { error: "too_big" });
    try { b = JSON.parse(raw); } catch { return out(400, { error: "bad_json" }); }
  }
  const q = event.queryStringParameters || {};
  const op = qop === "google_cb" || qop === "naver_cb" ? qop : String(b.op || q.op || "");

  const newSession = async (id, name) => {
    const token = randomBytes(32).toString("base64url");
    await sessions.setJSON(sha(token), { id, name: name || "", at: Date.now() });
    return token;
  };
  // 소셜 계정은 처음 들어올 때 만들어 둔다 (빈 여행 목록 포함)
  const ensureSocial = async (id, name, via) => {
    const u = await users.get(id, { type: "json" });
    if (!u) { await users.setJSON(id, { via, name, created: Date.now() }); await sums.setJSON("idx/" + id, {}); }
    else if (name && u.name !== name) await users.setJSON(id, { ...u, name });
  };

  // 어떤 로그인 버튼을 보여 줄지 (키가 들어 있는 것만)
  if (op === "config") return out(200, { google: process.env.GOOGLE_CLIENT_ID || "", naver: !!(process.env.NAVER_CLIENT_ID && process.env.NAVER_CLIENT_SECRET) });

  // 구글: 휴대폰·브라우저에 로그인된 구글 계정을 고르면 받는 ID 토큰을 구글에 확인한다
  if (op === "google") {
    const cid = process.env.GOOGLE_CLIENT_ID; if (!cid) return out(503, { error: "no_google" });
    const cred = String(b.credential || ""); if (cred.length < 100 || cred.length > 4000) return out(400, { error: "bad_cred" });
    const r = await fetch("https://oauth2.googleapis.com/tokeninfo?id_token=" + encodeURIComponent(cred)).catch(() => null);
    const t = r?.ok ? await r.json().catch(() => null) : null;
    if (!t || t.aud !== cid || !["accounts.google.com", "https://accounts.google.com"].includes(t.iss) || +t.exp * 1000 < Date.now() || !t.sub) return out(401, { error: "google_bad" });
    const id = "g_" + t.sub, name = String(t.name || t.given_name || "구글 사용자").slice(0, 40);
    await ensureSocial(id, name, "google");
    return out(200, { id, name, token: await newSession(id, name) });
  }

  // 구글(넘어갔다 돌아오는 방식): 홈 화면 앱처럼 팝업이 안 되는 곳에서 쓴다. 구글이 이 주소로 폼을 보낸다.
  if (op === "google_cb") {
    const back = (frag) => ({ statusCode: 303, headers: { Location: SITE + "/#" + frag, "Cache-Control": "no-store" }, body: "" });
    const cid = process.env.GOOGLE_CLIENT_ID; if (!cid || event.httpMethod !== "POST") return back("login_err=google");
    const raw = event.isBase64Encoded ? Buffer.from(event.body || "", "base64").toString() : event.body || "";
    const f = new URLSearchParams(raw), cred = String(f.get("credential") || ""), csrf = String(f.get("g_csrf_token") || "");
    const ck = /(?:^|;\s*)g_csrf_token=([^;]+)/.exec(String(event.headers?.cookie || ""))?.[1] || "";
    if (!csrf || csrf !== ck || cred.length < 100 || cred.length > 4000) return back("login_err=google");
    const r = await fetch("https://oauth2.googleapis.com/tokeninfo?id_token=" + encodeURIComponent(cred)).catch(() => null);
    const t = r?.ok ? await r.json().catch(() => null) : null;
    if (!t || t.aud !== cid || !["accounts.google.com", "https://accounts.google.com"].includes(t.iss) || +t.exp * 1000 < Date.now() || !t.sub) return back("login_err=google");
    const id = "g_" + t.sub, name = String(t.name || t.given_name || "구글 사용자").slice(0, 40);
    await ensureSocial(id, name, "google");
    const token = await newSession(id, name);
    return back(`login=${encodeURIComponent(token)}&id=${encodeURIComponent(id)}&name=${encodeURIComponent(name)}&state=google`);
  }

  // 네이버: 네이버 로그인 화면 → 이 주소로 돌아오면 코드를 토큰으로 바꾸고, 앱으로 돌려보낸다
  if (op === "naver_start") {
    const cid = process.env.NAVER_CLIENT_ID; if (!cid) return out(503, { error: "no_naver" });
    const st = String(q.state || ""); if (!/^[A-Za-z0-9_-]{16,64}$/.test(st)) return out(400, { error: "bad_state" });
    const u = `https://nid.naver.com/oauth2.0/authorize?response_type=code&client_id=${encodeURIComponent(cid)}&redirect_uri=${encodeURIComponent(NAVER_CB)}&state=${st}`;
    return { statusCode: 302, headers: { Location: u, "Cache-Control": "no-store" }, body: "" };
  }
  if (op === "naver_cb") {
    const back = (frag) => ({ statusCode: 302, headers: { Location: SITE + "/#" + frag, "Cache-Control": "no-store" }, body: "" });
    const cid = process.env.NAVER_CLIENT_ID, sec = process.env.NAVER_CLIENT_SECRET, st = String(q.state || ""), code = String(q.code || "");
    if (!cid || !sec || !code || !/^[A-Za-z0-9_-]{16,64}$/.test(st)) return back("login_err=naver");
    try {
      const tr = await fetch(`https://nid.naver.com/oauth2.0/token?grant_type=authorization_code&client_id=${encodeURIComponent(cid)}&client_secret=${encodeURIComponent(sec)}&code=${encodeURIComponent(code)}&state=${st}`).then(r => r.json());
      if (!tr?.access_token) return back("login_err=naver");
      const me = await fetch("https://openapi.naver.com/v1/nid/me", { headers: { Authorization: "Bearer " + tr.access_token } }).then(r => r.json());
      const nid = me?.response?.id; if (!nid) return back("login_err=naver");
      const id = "n_" + sha("naver:" + nid).slice(0, 24), name = String(me.response.nickname || me.response.name || "네이버 사용자").slice(0, 40);
      await ensureSocial(id, name, "naver");
      const token = await newSession(id, name);
      return back(`login=${encodeURIComponent(token)}&id=${encodeURIComponent(id)}&name=${encodeURIComponent(name)}&state=${st}`);
    } catch { return back("login_err=naver"); }
  }

  // 가입 · 로그인
  if (op === "signup" || op === "login") {
    if (event.httpMethod !== "POST") return out(405, { error: "method" });
    const id = String(b.id || "").trim().toLowerCase(), pw = String(b.pw || "");
    if (!ID.test(id) || /^[gn]_/.test(id)) return out(400, { error: "bad_id" });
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
    return out(200, { id, name: id, token: await newSession(id, id) });
  }

  // 그 밖의 요청은 로그인 토큰이 있어야 한다
  const tok = String(event.headers?.authorization || "").replace(/^Bearer\s+/i, "");
  if (tok.length < 20) return out(401, { error: "auth" });
  const ses = await sessions.get(sha(tok), { type: "json" });
  if (!ses?.id) return out(401, { error: "auth" });
  const me = ses.id, key = (t) => `${me}/${t}`;

  if (op === "logout") { await sessions.delete(sha(tok)); return out(200, { ok: true }); }
  if (op === "me") return out(200, { id: me, name: ses.name || me });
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
