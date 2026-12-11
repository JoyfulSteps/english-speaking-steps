/* Phân tích một bản ghi (mono 16 kHz): sóng âm, cao độ, chỗ dừng, vệt gió. Chỉ đo, không chấm điểm. */
function dsp(x, sr = 16000) {
  const sec = x.length / sr, hop = sec > 25 ? 320 : 160, win = 512, fps = sr / hop;
  const n = Math.max(0, Math.floor((x.length - win) / hop));
  if (n < 8) return null;
  const rms = new Float32Array(n), zr = new Float32Array(n);
  for (let f = 0; f < n; f++) {
    const o = f * hop; let s = 1e-9, h = 0;
    for (let i = 2; i < win; i++) { const v = x[o + i], d = v - 2 * x[o + i - 1] + x[o + i - 2]; s += v * v; h += d * d; }
    rms[f] = Math.sqrt(s / win); zr[f] = Math.sqrt(h / s);
  }
  const pct = (a, p) => { const b = Float32Array.from(a).sort(); return b[Math.min(b.length - 1, Math.floor(p * b.length))]; };
  const peak = pct(rms, .97), floor = pct(rms, .08);
  if (peak < .002) return null;
  const thr = Math.max(peak * .06, Math.min(floor * 2.5, peak * .22), .0015);
  // tiếng gió s, f, sh: nhiều năng lượng ở tần số cao dù nhỏ
  const windy = f => zr[f] > 1.05 && rms[f] > Math.max(peak * .02, floor * 1.6);
  const mask = new Uint8Array(n);
  for (let f = 0; f < n; f++) mask[f] = rms[f] > thr || windy(f) ? 1 : 0;
  const runs = (a, val) => { const r = []; for (let i = 0; i < a.length;) { let j = i; while (j < a.length && a[j] === a[i]) j++; if (a[i] === val) r.push([i, j]); i = j; } return r; };
  for (const [i, j] of runs(mask, 0)) if (i > 0 && j < n && j - i < .07 * fps) mask.fill(1, i, j);
  for (const [i, j] of runs(mask, 1)) if (j - i < .05 * fps) mask.fill(0, i, j);
  const on = runs(mask, 1);
  if (!on.length) return null;
  const s0 = on[0][0], e0 = on[on.length - 1][1];
  const pauses = runs(mask, 0).filter(([i, j]) => i > s0 && j < e0 && j - i >= (sec > 8 ? .5 : .28) * fps).map(([i, j]) => [(i - s0) / fps, (j - s0) / fps]);

  // cao độ: tự tương quan chuẩn hoá ở 8 kHz
  const m = x.length >> 1, y = new Float32Array(m);
  for (let i = 0; i < m; i++) y[i] = (x[2 * i] + x[2 * i + 1]) / 2;
  const W = 320, L0 = 20, L1 = 135, f0 = new Float32Array(n), nc = new Float32Array(L1 + 2);
  for (let f = s0; f < e0; f++) {
    if (!mask[f] || rms[f] < peak * .05) continue;
    const c = (f * hop + win / 2) >> 1, a = c - ((W + L1) >> 1);
    if (a < 0 || a + W + L1 >= m) continue;
    let e1 = 1e-9; for (let i = 0; i < W; i++) e1 += y[a + i] * y[a + i];
    let best = 0;
    for (let L = L0; L <= L1; L++) {
      let r = 0, e2 = 1e-9; for (let i = 0; i < W; i++) { const v = y[a + i + L]; r += y[a + i] * v; e2 += v * v; }
      nc[L] = r / Math.sqrt(e1 * e2); if (nc[L] > best) best = nc[L];
    }
    if (best < .5) continue;
    for (let L = L0 + 1; L < L1; L++) if (nc[L] >= best * .9 && nc[L] >= nc[L - 1] && nc[L] >= nc[L + 1]) { f0[f] = 8000 / L; break; }
  }
  const hz = Array.from(f0).filter(v => v > 0);
  const st = new Array(n).fill(null);
  let range = 0;
  if (hz.length > 6) {
    const med = pct(hz, .5);
    for (let f = 0; f < n; f++) if (f0[f]) st[f] = 12 * Math.log2(f0[f] / med);
    const med3 = (i, k) => { const b = []; for (let j = Math.max(0, i - k); j <= Math.min(n - 1, i + k); j++) if (st[j] != null) b.push(st[j]); b.sort((p, q) => p - q); return b.length ? b[b.length >> 1] : null; };
    const loc = st.map((v, i) => v == null ? null : med3(i, Math.round(.12 * fps)));
    for (let f = 0; f < n; f++) if (st[f] != null && Math.abs(st[f] - loc[f]) > 5) st[f] = null; // nhảy quãng tám
    for (const [i, j] of runs(st.map(v => v == null ? 0 : 1), 1)) if (j - i < .04 * fps) st.fill(null, i, j);
    const sm = st.map((v, i) => v == null ? null : med3(i, 2));
    for (let f = 0; f < n; f++) st[f] = sm[f] == null ? null : Math.max(-14, Math.min(14, sm[f]));
    const ok = st.filter(v => v != null);
    if (ok.length > 6) range = pct(ok, .9) - pct(ok, .1);
  }
  const wind = new Uint8Array(n);
  for (let f = s0; f < e0; f++) wind[f] = windy(f) && !f0[f] ? 1 : 0;
  for (const [i, j] of runs(wind, 1)) if (j - i < .03 * fps) wind.fill(0, i, j);
  return { dur: (e0 - s0) / fps, fps, env: Array.from(rms.slice(s0, e0), v => Math.min(1, v / peak)), st: st.slice(s0, e0), wind: wind.slice(s0, e0), pauses, range };
}
if (typeof module !== "undefined") module.exports = dsp;
