// 트립보드 서비스 워커: 페이지는 항상 새 버전을 먼저 받고, 인터넷이 없을 때만 저장해 둔 것을 쓴다.
const CACHE = "tripboard-v1";
const SHELL = ["/", "/manifest.webmanifest", "/icon-192.png", "/icon-512.png", "/apple-touch-icon.png"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/.netlify/")) return;   // 함수 호출·외부 요청은 건드리지 않는다
  e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(CACHE).then(c => c.put(r.mode === "navigate" ? "/" : r, cp)); } return res; })
    .catch(() => caches.match(r.mode === "navigate" ? "/" : r).then(m => m || caches.match("/"))));
});
