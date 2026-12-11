"""Dựng trang Speaking từng bước.

    python _src/build.py

Đọc levels.json, parts.json, ref.json, cards.json, audio_manifest.json, template.html, dsp.js
Ghi index.html, ref.json, cards.json, sw.js, manifest.webmanifest, icon*.{svg,png}, .nojekyll ở thư mục gốc.
"""
import hashlib, json, struct, sys, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gen_audio as g

load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
put = lambda n, t: (ROOT / n).write_text(t, encoding="utf-8", newline="\n")


def icon(size):
    bg, fg, hot, r = (15, 118, 110, 255), (255, 255, 255, 255), (255, 154, 92, 255), size * .22
    steps = [(.18, .62, .16, fg), (.36, .48, .16, fg), (.54, .34, .16, fg), (.72, .20, .13, hot)]  # bậc thang đi lên
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            dx, dy = max(r - x, 0, x - (size - 1 - r)), max(r - y, 0, y - (size - 1 - r))
            c = (0, 0, 0, 0) if dx * dx + dy * dy > r * r else bg
            if c is bg:
                for sx, sy, sw, col in steps:
                    if sx <= x / size <= sx + sw - .03 and sy <= y / size <= .80: c = col
            rows += bytes(c)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(bytes(rows), 9)) + ch(b"IEND", b"")


def main():
    man = load("audio_manifest.json") if (HERE / "audio_manifest.json").exists() else {}
    have = lambda v, t: (lambda f: f if f in man and (ROOT / "audio" / f).exists() else "")(g.name(v, t))
    parts = load("parts.json")
    for t in parts["p1"] + parts["p3"]:
        for x in t["qs"]:
            x["qa"], x["aa"] = have("alice", x["q"]), have("chris", x["a"])
    for x in parts["p2"]:
        x["aa"] = have("chris", x["a"])
    levels, ref, cards = load("levels.json"), load("ref.json"), load("cards.json")
    used = [s["a"] for l in levels for s in l["s"]] + [x[k] for t in parts["p1"] + parts["p3"] for x in t["qs"] for k in ("qa", "aa") if x[k]]
    used += [x["aa"] for x in parts["p2"] if x["aa"]] + [r[3] for p in ref for gr in p["g"] for r in gr[1] if r[3]]
    used = sorted(set(used))
    for f in used:
        assert (ROOT / "audio" / f).exists(), f
    for f in (ROOT / "audio").glob("*.mp3"):
        if f.name.startswith("j-") and f.name not in used: print("thua:", f.name); f.unlink()
    mb = round(sum((ROOT / "audio" / f).stat().st_size for f in used) / 1e6)
    data = {"levels": levels, **parts, "files": used, "mb": mb}
    dsp = (HERE / "dsp.js").read_text(encoding="utf-8").split('if (typeof module')[0]
    html = (HERE / "template.html").read_text(encoding="utf-8").replace("/*DSP*/", dsp)
    safe = dump(data).replace("</", "<\\/")
    put("index.html", html.replace("/*DATA*/null", safe))
    put("ref.json", dump(ref)); put("cards.json", dump(cards))
    bid = hashlib.sha1((html + safe + dump(ref) + dump(cards)).encode()).hexdigest()[:10]
    put("sw.js", """const APP = "speaking-steps-app-%s", AUDIO = "speaking-steps-audio-v1";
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
      const m = /bytes=(\\d+)-(\\d*)/.exec(r.headers.get("range") || "");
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
""" % bid)
    put("manifest.webmanifest", json.dumps({"name": "Speaking từng bước", "short_name": "Speaking", "id": "./", "start_url": "./", "scope": "./", "display": "standalone", "lang": "vi", "background_color": "#f6f7f5", "theme_color": "#0f766e",
        "icons": [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"}, {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False, indent=2))
    put("icon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#0f766e"/><path fill="#fff" d="M18 62h13v18H18zM36 48h13v32H36zM54 34h13v46H54z"/><path fill="#ff9a5c" d="M72 20h10v60H72z"/></svg>\n')
    (ROOT / "icon-192.png").write_bytes(icon(192)); (ROOT / "icon-512.png").write_bytes(icon(512))
    put(".nojekyll", ""); put(".gitignore", "__pycache__/\n_src/pool.json\n")
    n = lambda xs, k: f"{sum(1 for x in xs if x[k])}/{len(xs)}"
    p1 = [x for t in parts["p1"] for x in t["qs"]]; p3 = [x for t in parts["p3"] for x in t["qs"]]
    print(f"index {len(html) + len(safe):,} ky tu · {len(used)} audio, {mb} MB · cau hoi P1 {n(p1, 'qa')} P3 {n(p3, 'qa')} · cau mau P1 {n(p1, 'aa')} P2 {n(parts['p2'], 'aa')} P3 {n(p3, 'aa')}")


main()
