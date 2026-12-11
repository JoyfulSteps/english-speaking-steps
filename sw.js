const APP = "speaking-steps-app-f6ae442b89", AUDIO = "speaking-steps-audio-v1";
const FILES = ["./", "./index.html", "./ref.json", "./cards.json", "./manifest.webmanifest", "./icon.svg", "./icon-192.png", "./icon-512.png"];
self.addEventListener("install", e => e.waitUntil(caches.open(APP).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("speaking-steps-app-") && k !== APP).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin) return;
  if (u.pathname.includes("/audio/")) {
    // thẻ <audio> xin từng khúc (Range): tải cả file rồi tự cắt
    e.respondWith(caches.open(AUDIO).then(async c => {
      let hit = await c.match(u.href);
      if (!hit) { const net = await fetch(u.href); if (!net.ok) return net; await c.put(u.href, net.clone()); hit = net; }
      const m = /bytes=(\d+)-(\d*)/.exec(r.headers.get("range") || "");
      if (!m) return hit;
      const b = await hit.arrayBuffer(), s = +m[1], t = m[2] ? Math.min(+m[2], b.byteLength - 1) : b.byteLength - 1;
      return new Response(b.slice(s, t + 1), { status: 206, headers: { "Content-Type": "audio/mpeg", "Content-Range": `bytes ${s}-${t}/${b.byteLength}`, "Content-Length": String(t - s + 1), "Accept-Ranges": "bytes" } });
    }));
    return;
  }
  // trang: thử mạng 2,5 giây, không được thì dùng bản đã lưu
  e.respondWith((async () => {
    const c = await caches.open(APP), old = await c.match(r, { ignoreSearch: true });
    const net = fetch(r).then(x => { if (x.ok) c.put(r, x.clone()); return x; });
    if (!old) return net;
    net.catch(() => {});
    return Promise.race([net.catch(() => old), new Promise(f => setTimeout(() => f(old), 2500))]);
  })());
});
