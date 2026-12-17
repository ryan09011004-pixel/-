// 트립보드 영업시간: 구글 Places API(New)에서 장소의 정기 영업시간을 찾아 OSM opening_hours 형식으로 돌려준다.
// 키는 Netlify 환경 변수 GOOGLE_PLACES_KEY 에만 둔다 (페이지나 저장소에 넣지 않는다).
const HEAD = { "Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=86400", "Content-Type": "application/json" };
const out = (code, body) => ({ statusCode: code, headers: HEAD, body: JSON.stringify(body) });
const D = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"];
const t = (h, m) => `${String(h).padStart(2, "0")}:${String(m || 0).padStart(2, "0")}`;

// periods → "Mo 11:00-22:00; Tu off; ..." (같은 시간인 요일은 묶는다)
function toOSM(periods) {
  if (!Array.isArray(periods) || !periods.length) return "";
  if (periods.length === 1 && periods[0].open && !periods[0].close) return "Mo-Su 00:00-24:00";
  const per = Array.from({ length: 7 }, () => []);
  for (const p of periods) {
    if (!p.open) continue;
    const o = p.open, c = p.close || { day: o.day, hour: 24, minute: 0 };
    let end = t(c.hour, c.minute);
    if (c.day !== o.day && !(c.hour === 0 && (c.minute || 0) === 0)) end = t(c.hour, c.minute);      // 자정 넘김: 22:00-02:00
    else if (c.day !== o.day) end = "24:00";
    per[o.day].push(`${t(o.hour, o.minute)}-${end}`);
  }
  const order = [1, 2, 3, 4, 5, 6, 0], txt = order.map(d => per[d].length ? per[d].join(",") : "off");
  const groups = [];
  order.forEach((d, i) => { const g = groups[groups.length - 1]; if (g && g.v === txt[i]) g.end = d; else groups.push({ start: d, end: d, v: txt[i] }); });
  return groups.map(g => `${g.start === g.end ? D[g.start] : D[g.start] + "-" + D[g.end]} ${g.v}`).join("; ");
}

export const handler = async (event) => {
  if (event.httpMethod === "OPTIONS") return { statusCode: 204, headers: { ...HEAD, "Access-Control-Allow-Methods": "GET" }, body: "" };
  const key = process.env.GOOGLE_PLACES_KEY;
  if (!key) return out(503, { error: "no_key" });
  // 다른 사이트에서 이 함수를 불러 쓰지 못하게 (요금 보호)
  const from = String(event.headers?.origin || event.headers?.referer || "");
  if (from && !/^https:\/\/([a-z0-9-]+--)?admirable-mermaid-77c72c\.netlify\.app/.test(from)) return out(403, { error: "origin" });
  const q = String(event.queryStringParameters?.q || "").trim().slice(0, 200);
  if (q.length < 2) return out(400, { error: "bad_query" });
  const lat = +event.queryStringParameters?.lat, lng = +event.queryStringParameters?.lng;
  const body = { textQuery: q, languageCode: "ko", pageSize: 1 };
  if (Number.isFinite(lat) && Number.isFinite(lng) && Math.abs(lat) <= 90 && Math.abs(lng) <= 180)
    body.locationBias = { circle: { center: { latitude: lat, longitude: lng }, radius: 500 } };
  try {
    const r = await fetch("https://places.googleapis.com/v1/places:searchText", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Goog-Api-Key": key, "X-Goog-FieldMask": "places.displayName,places.businessStatus,places.regularOpeningHours" },
      body: JSON.stringify(body),
    });
    if (!r.ok) { const e = await r.json().catch(() => null); return out(502, { error: "google", status: r.status, reason: String(e?.error?.status || ""), msg: String(e?.error?.message || "").replace(/AIza[0-9A-Za-z_-]+/g, "***").slice(0, 200) }); }
    const p = (await r.json())?.places?.[0];
    if (!p) return out(404, { error: "not_found" });
    return out(200, { name: p.displayName?.text || "", status: p.businessStatus || "", oh: toOSM(p.regularOpeningHours?.periods) });
  } catch { return out(502, { error: "fetch" }); }
};
