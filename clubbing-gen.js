/* My Clubbing : fabrique les morceaux (batterie, basse, mélodie séparées) et analyse les fichiers importés. */
const SR = 32000, TAU = Math.PI * 2;
let seed = 1; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const hz = m => 440 * Math.pow(2, (m - 69) / 12);
const buf = s => new Float32Array(Math.ceil(s * SR));
function biq(x, type, f, q = 0.7) {
  const w = TAU * Math.min(f, SR * 0.45) / SR, c = Math.cos(w), a = Math.sin(w) / 2 / q; let b0, b1, b2;
  if (type === "lp") { b1 = 1 - c; b0 = b2 = b1 / 2; } else if (type === "hp") { b1 = -(1 + c); b0 = b2 = (1 + c) / 2; } else { b0 = a; b1 = 0; b2 = -a; }
  const n = 1 + a, a1 = -2 * c / n, a2 = (1 - a) / n; b0 /= n; b1 /= n; b2 /= n; let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) { const v = x[i], y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = v; y2 = y1; y1 = y; x[i] = y; } return x;
}
const noise = (s, d) => { const b = buf(s); for (let i = 0; i < b.length; i++) b[i] = (rnd() * 2 - 1) * Math.exp(-i / SR / d); return b; };
function kick(hard) { const b = buf(0.42); let p = 0; for (let i = 0; i < b.length; i++) { const t = i / SR; p += TAU * (46 + (hard ? 210 : 130) * Math.exp(-t * (hard ? 42 : 34))) / SR; b[i] = Math.tanh(Math.sin(p) * (hard ? 2.4 : 1.5)) * Math.exp(-t * (hard ? 8 : 9.5)) * Math.min(1, (0.42 - t) * 40) + (t < 0.004 ? (rnd() - 0.5) * 0.5 : 0); } return b; }
function clap() { const b = buf(0.28); for (let i = 0; i < b.length; i++) { const t = i / SR; let e = Math.exp(-Math.max(0, t - 0.024) * 19); if (t < 0.024) e = Math.exp(-(t % 0.009) * 260); b[i] = (rnd() * 2 - 1) * e; } return biq(biq(b, "bp", 1500, 0.8), "hp", 700); }
const hat = d => biq(biq(noise(d * 5, d), "hp", 7800), "hp", 6000);
function snare() { const n = biq(noise(0.25, 0.06), "hp", 1800), b = buf(0.25); for (let i = 0; i < b.length; i++) { const t = i / SR; b[i] = n[i] * 0.8 + Math.sin(TAU * 195 * t) * Math.exp(-t * 26) * 0.5; } return b; }
function perc(f, d) { const b = buf(d * 5); let p = 0; for (let i = 0; i < b.length; i++) { const t = i / SR; p += TAU * f * (1 + 0.35 * Math.exp(-t * 60)) / SR; b[i] = Math.sin(p) * Math.exp(-t / d); } return b; }
/* onde en dents de scie adoucie contre le repliement */
function saw(b, f, g, ph) { const dt = f / SR; let p = ph; for (let i = 0; i < b.length; i++) { let v = 2 * p - 1; if (p < dt) { const t = p / dt; v -= t + t - t * t - 1; } else if (p > 1 - dt) { const t = (p - 1) / dt; v -= t * t + t + t + 1; } b[i] += v * g; p += dt; if (p >= 1) p -= 1; } }
function svf(b, f0, f1, dec, q) { let l = 0, h = 0, bd = 0; for (let i = 0; i < b.length; i++) { const f = 2 * Math.sin(Math.PI * Math.min(5200, f1 + (f0 - f1) * Math.exp(-i / SR / dec)) / SR); l += f * bd; h = b[i] - l - q * bd; bd += f * h; b[i] = l; } return b; }
function env(b, a, r) { const A = a * SR, R = r * SR, n = b.length; for (let i = 0; i < n; i++) b[i] *= Math.min(1, i / A, (n - i) / R); return b; }
function bassN(m, s, kind) {
  const b = buf(s), f = hz(m);
  if (kind === "sub") { for (let i = 0; i < b.length; i++) { const t = i / SR; b[i] = Math.tanh(1.6 * Math.sin(TAU * f * t) + 0.35 * Math.sin(TAU * 2 * f * t)) * 0.8; } }
  else { saw(b, f, 0.55, 0); for (let i = 0; i < b.length; i++) b[i] += Math.sin(TAU * f * i / SR) * 0.55; svf(b, kind === "acid" ? 2600 : 1500, kind === "acid" ? 260 : 220, kind === "acid" ? 0.09 : 0.12, kind === "acid" ? 0.35 : 0.8); for (let i = 0; i < b.length; i++) b[i] = Math.tanh(b[i] * 1.5); }
  return env(b, 0.004, 0.02);
}
function chord(ns, s, o, side) { const b = buf(s); ns.forEach((m, k) => { for (const c of [-1, 1]) saw(b, hz(m) * (1 + c * 0.0035 * (side ? 1.35 : 1)), 0.16, rnd()); }); svf(b, o.f0, o.f1, o.dec, o.q || 0.7); return env(b, o.a || 0.004, o.r || 0.06); }
function organ(ns, s, side) { const b = buf(s); for (const m of ns) { const f = hz(m) * (side ? 1.0015 : 0.9985); for (let i = 0; i < b.length; i++) { const t = i / SR; b[i] += (Math.sin(TAU * f * t) + 0.5 * Math.sin(TAU * 2 * f * t) + 0.25 * Math.sin(TAU * 3 * f * t)) * 0.24 * Math.exp(-t * 5); } } return env(b, 0.003, 0.03); }
function pluck(m, s) { const b = buf(s), f = hz(m); for (let i = 0; i < b.length; i++) { const t = i / SR, w = TAU * f * t; b[i] = (Math.sin(w + 1.6 * Math.exp(-t * 14) * Math.sin(w * 2)) + 0.25 * Math.sin(w * 3) * Math.exp(-t * 20)) * Math.exp(-t * 6) * 0.45; } return env(b, 0.002, 0.03); }
const add = (d, s, at, g) => { at = Math.round(at); const n = Math.min(s.length, d.length - at); for (let i = Math.max(0, -at); i < n; i++) d[at + i] += s[i] * g; };

/* b : basse sur 16 pas (0 rien, 1 fondamentale, 2 octave, 3 quinte) ; c : accords ; prog : degrés du mode mineur */
const X = s => [...s].map(c => c === "." ? 0 : c === "x" ? 1 : +c);
const ST = {
  disco: { n: "Nu disco", bpm: [114, 120], sw: 0.1, k: 0, kp: "x...x...x...x...", hc: "x.x.x.x.x.x.x.x.", ho: "..x...x...x...x.", b: ["1.2.1.2.1.2.1.23", "1..21.2.1..2132."], bk: "saw", c: ["..x..x....x..x..", "x..x..x...x..x.."], ck: "organ", prog: [[0, 3, 6, 2], [0, 5, 3, 4]], seven: 1, clap: 1, lead: 0.6 },
  house: { n: "House", bpm: [121, 125], sw: 0.12, k: 0, kp: "x...x...x...x...", hc: "..x...x...x...x.", ho: "..x...x...x...x.", b: ["1..1..1...2..1..", "..1...1..1.2..1."], bk: "saw", c: ["x..x..x..x..x...", "..x..x....x..x.x"], ck: "stab", prog: [[0, 0, 5, 6], [0, 6, 5, 6]], seven: 1, clap: 1, lead: 0.7 },
  deep: { n: "Deep house", bpm: [118, 122], sw: 0.16, k: 0, kp: "x...x...x...x...", hc: ".xx..xx..xx..xx.", ho: "..x...x...x...x.", b: ["1.....1...1..3..", "1...1.....2.1..."], bk: "sub", c: ["...x......x.....", "x.....x........."], ck: "pad", prog: [[0, 3, 0, 3], [0, 5, 3, 3]], seven: 1, clap: 1, lead: 0.8 },
  tech: { n: "Tech house", bpm: [125, 128], sw: 0.08, k: 1, kp: "x...x...x...x...", hc: "x.xxx.xxx.xxx.xx", ho: "..x...x...x...x.", b: ["..1..12...1..1..", ".11..1.2.11..13."], bk: "acid", c: ["......x.........", "...x..........x."], ck: "stab", prog: [[0, 0, 0, 0], [0, 0, 6, 0]], seven: 0, clap: 1, perc: 1, lead: 0.3 },
  techno: { n: "Techno", bpm: [130, 135], sw: 0, k: 1, kp: "x...x...x...x...", hc: "..x...x...x...x.", ho: "..x...x...x...x.", b: ["..11..11..11..11", ".111.111.111.112"], bk: "acid", c: ["...x..x.........", "x..x..x..x..x..x"], ck: "stab", prog: [[0, 0, 0, 0], [0, 0, 1, 0]], seven: 0, clap: 0, perc: 1, lead: 0.5 },
  trance: { n: "Trance", bpm: [134, 138], sw: 0, k: 1, kp: "x...x...x...x...", hc: "x.x.x.x.x.x.x.x.", ho: "..x...x...x...x.", b: ["..1...1...1...1.", ".111.111.111.111"], bk: "saw", c: ["x...............", "x...x...x...x..."], ck: "pad", prog: [[0, 5, 2, 6], [5, 6, 0, 0]], seven: 0, clap: 1, lead: 1, arp: 1 },
  afro: { n: "Afro house", bpm: [119, 122], sw: 0.1, k: 0, kp: "x...x...x...x...", hc: "x.xxx.xxx.xxx.xx", ho: "..............x.", b: ["1..1..1.....3...", "1.....1..1....2."], bk: "sub", c: ["...x......x.....", "......x.....x..."], ck: "organ", prog: [[0, 0, 5, 6], [0, 3, 0, 4]], seven: 1, clap: 0, perc: 2, lead: 0.7 },
  garage: { n: "UK garage", bpm: [130, 133], sw: 0.22, k: 0, kp: "x.........x.....", hc: "x.x.x.xxx.x.x.x.", ho: "......x.......x.", b: ["1..1..2...1..3..", "1.....12..1...2."], bk: "sub", c: ["..x..x....x..x..", "x..x......x..x.."], ck: "organ", prog: [[0, 5, 3, 4], [0, 6, 5, 4]], seven: 1, clap: 2, lead: 0.6 }
};
const MIN = [0, 2, 3, 5, 7, 8, 10], deg = (r, d) => r + MIN[((d % 7) + 7) % 7] + 12 * Math.floor(d / 7);
const BARS = 64;
function make(t) {
  const s = ST[t.style]; seed = (t.seed * 7919 + 13) >>> 0; for (let i = 0; i < 9; i++) rnd();
  const pick = a => a[Math.floor(rnd() * a.length)], bs = 60 / t.bpm * SR, st = bs / 4, n = Math.round(BARS * 4 * bs) + SR;
  const D = new Float32Array(n), B = new Float32Array(n), L = new Float32Array(n), R = new Float32Array(n), duck = new Float32Array(n).fill(1);
  const root = t.key + 36 > 45 ? t.key + 24 : t.key + 36;
  const pr = pick(s.prog), bp = [X(pick(s.b)), X(pick(s.b))], cp = X(pick(s.c)), kp = X(s.kp), hc = X(s.hc), ho = X(s.ho);
  const K = kick(s.k), C = clap(), S = snare(), H = hat(0.022), O = hat(0.075), P = [perc(320, 0.05), perc(210, 0.07), perc(150, 0.09), biq(noise(0.12, 0.03), "bp", 5200, 1.2)];
  const pp = s.perc ? Array.from({ length: 16 }, (_, i) => rnd() < (s.perc === 2 ? 0.55 : 0.3) && i % 4 ? 1 + Math.floor(rnd() * 3) : 0) : null;
  const lead = Array.from({ length: 32 }, (_, i) => (s.arp ? rnd() < 0.85 : rnd() < (i % 4 === 0 ? 0.6 : i % 2 ? 0.16 : 0.4)) ? pick([0, 2, 4, 6, 7, 9]) : -1);
  const cache = {}, get = (k, f) => cache[k] || (cache[k] = f());
  const at = (bar, i) => (bar * 16 + i + (i % 2 ? s.sw * 2 : 0)) * st;
  for (let b = 0; b < BARS; b++) {
    const intro = b < 8, brk = b >= 32 && b < 40, out = b >= 56, fill = b % 8 === 7, d = pr[(b >> (pr[0] === pr[1] ? 0 : 0)) % 4];
    const onK = !brk && !(fill && (b === 15 || b === 47)), onB = b >= 8 && !brk && !out, onC = b >= 16 && b < 56, onL = (b >= 24 && b < 32) || (b >= 34 && b < 56), full = (b >= 16 && b < 32) || (b >= 40 && b < 56);
    for (let i = 0; i < 16; i++) {
      const p = at(b, i);
      if (kp[i] && (onK || (fill && !brk && i < 8))) { add(D, K, p, 0.92); const len = Math.min(n - p, bs * 0.95) | 0, p0 = p | 0; for (let j = 0; j < len; j++) duck[p0 + j] = Math.min(duck[p0 + j], 0.28 + 0.72 * Math.min(1, j / (bs * 0.55))); }
      if (!brk || b >= 36) { if (hc[i] && (b >= 4 || i % 4 === 2)) add(D, H, p, (i % 4 === 2 ? 0.34 : 0.2) * (0.8 + rnd() * 0.4)); }
      if (!brk && ho[i] && b >= 4) add(D, O, p, b >= 8 ? 0.26 : 0.17);
      if (!brk && s.clap && (i === 4 || i === 12) && b >= 4) add(D, s.clap === 2 ? S : C, p, s.clap === 2 ? 0.5 : 0.75);
      if (pp && !brk && b >= (s.perc === 2 ? 0 : 8) && pp[i]) add(D, P[pp[i] - 1], p, 0.32 * (0.7 + rnd() * 0.5));
      if (s.perc && !brk && b >= 8) add(D, P[3], p, i % 4 === 0 ? 0.22 : 0.13);
      if (b >= 38 && b < 40 && (b === 39 || i % 2 === 0)) add(D, S, p, 0.12 + 0.3 * ((b - 38) * 16 + i) / 32);
      if (fill && !brk && !intro && i >= 12) add(D, S, p, 0.16 + 0.05 * (i - 12));
      const bn = bp[b % 2][i];
      if (bn && onB) { const m = deg(root, d) + (bn === 2 ? 12 : bn === 3 ? 7 : 0), ln = s.bk === "sub" ? 2.6 : 1.6; add(B, get("b" + m, () => bassN(m, ln * st / SR, s.bk)), p, 0.62); }
      if (onC && cp[i]) {
        const ns = [0, 2, 4].concat(s.seven ? 6 : 7).map(x => { let m = deg(root + 24, d + x); while (m > root + 38) m -= 12; return m; });
        const o = brk ? { f0: 900 + (b - 32) * 380, f1: 700 + (b - 32) * 330, dec: 0.4, a: 0.01 } : { f0: 3400, f1: 520, dec: 0.13 }, key = "c" + d + (brk ? b : "");
        for (const [side, Z] of [[0, L], [1, R]]) add(Z, get(key + side, () => s.ck === "organ" ? organ(ns, 3.4 * st / SR, side) : s.ck === "pad" ? chord(ns, 7 * st / SR, { f0: brk ? o.f0 : 2200, f1: brk ? o.f1 : 800, dec: 0.5, a: 0.02, r: 0.25 }, side) : chord(ns, 2.6 * st / SR, o, side)), p, full ? 0.72 : 0.6);
      }
      if (onL) { const q = lead[(b % 2) * 16 + i]; if (q >= 0 && (s.lead >= 0.5 || b % 4 > 1)) { const m = deg(root + 36, d + q), z = get("l" + m, () => pluck(m, 3 * st / SR)), g = 0.32 * s.lead * (brk ? 1.15 : 1); add(i % 4 < 2 ? L : R, z, p, g); add(i % 4 < 2 ? R : L, z, p, g * 0.55); } }
    }
    if (brk || (b >= 32 && b < 40)) { const ns = [0, 2, 4].map(x => deg(root + 12, d + x)); for (const [side, Z] of [[0, L], [1, R]]) add(Z, get("p" + d + side, () => chord(ns, 16 * st / SR, { f0: 1300, f1: 900, dec: 1, a: 0.15, r: 0.3 }, side)), b * 16 * st, 0.42); }
  }
  /* montée avant la reprise, impact dessus */
  const rl = Math.round(16 * bs), r0 = Math.round(36 * 4 * bs); let lp = 0; for (let i = 0; i < rl; i++) { const x = i / rl, w = rnd() * 2 - 1; lp += (w - lp) * (1 - x * 0.85); const v = (w - lp) * x * x * 0.32; L[r0 + i] += v; R[r0 + i] += v; }
  const boom = noise(1.6, 0.4); biq(boom, "lp", 2600); for (const b of [16, 40]) { add(L, boom, b * 4 * bs, 0.4); add(R, boom, b * 4 * bs, 0.4); }
  /* écho pointé puis petite salle */
  const dl = Math.round(bs * 0.75); for (let i = dl; i < n; i++) { const a = L[i - dl], b = R[i - dl]; L[i] += b * 0.24; R[i] += a * 0.24; }
  for (const [Z, c] of [[L, [1187, 1433, 1601]], [R, [1213, 1399, 1657]]]) { const w = c.map(x => new Float32Array(x)), ix = [0, 0, 0], lpf = [0, 0, 0]; for (let i = 0; i < n; i++) { let y = 0; for (let j = 0; j < 3; j++) { const v = w[j][ix[j]]; lpf[j] += (v - lpf[j]) * 0.5; w[j][ix[j]] = Z[i] * 0.3 + lpf[j] * 0.78; if (++ix[j] === c[j]) ix[j] = 0; y += v; } Z[i] += y * 0.22; } }
  for (let i = 0; i < n; i++) { const g = duck[i]; B[i] *= g; const h = 0.35 + 0.65 * g; L[i] *= h; R[i] *= h; }
  return { st: [[D], [B], [L, R]], len: n, sr: SR, bpm: t.bpm, b0: 0, end: Math.round(BARS * 4 * bs) };
}
function pack(st, len, sr) {
  let pk = 0; for (let i = 0; i < len; i += 3) { let v = 0; for (const s of st) v += s[0][i]; v = Math.abs(v); if (v > pk) pk = v; }
  const g = pk > 0 ? 0.82 / pk : 1, hop = sr / 100, m = Math.ceil(len / hop), hi = new Uint8Array(m), lo = new Uint8Array(m); let l = 0;
  for (let j = 0; j < m; j++) { let a = 0, b = 0; for (let i = Math.floor(j * hop), e = Math.min(len, Math.floor((j + 1) * hop)); i < e; i += 2) { let v = 0; for (const s of st) v += s[0][i]; v *= g; l += (v - l) * Math.min(1, 1500 / sr); a = Math.max(a, Math.abs(v)); b = Math.max(b, Math.abs(l)); } hi[j] = Math.min(255, a * 255); lo[j] = Math.min(255, b * 330); }
  const I = st.map(s => s.map(c => { const o = new Int16Array(len); for (let i = 0; i < len; i++) { const v = c[i] * g; o[i] = Math.max(-1, Math.min(1, v)) * 32767; } return o; }));
  return { st: I, hi, lo };
}
/* tempo d'un fichier : attaques des graves, puis autocorrélation */
function tempo(x, sr, hint) {
  const hop = Math.round(sr / 200), n = Math.floor(x.length / hop), e = new Float32Array(n); let l = 0, k = Math.min(1, 1100 / sr), pv = 0;
  for (let j = 0; j < n; j++) { let s = 0; for (let i = j * hop; i < (j + 1) * hop; i++) { l += (x[i] - l) * k; s += l * l; } s = Math.log(1e-6 + s / hop); e[j] = Math.max(0, s - pv); pv = s; }
  const fr = sr / hop, a = Math.min(n >> 2, fr * 30) | 0, w = Math.min(n - a, fr * 90) | 0, z = e.subarray(a, a + w); let mean = 0; for (const v of z) mean += v / w;
  const ac = lag => { const i = lag | 0, f = lag - i; let s = 0; for (let j = 0; j + i + 1 < w; j++) s += (z[j] - mean) * ((z[j + i] * (1 - f) + z[j + i + 1] * f) - mean); return s / (w - i); };
  let best = 120, bv = -1e9;
  const score = b => { const p = fr * 60 / b; return (ac(p) + 0.6 * ac(2 * p) + 0.5 * ac(4 * p)) * Math.exp(-0.5 * Math.pow(Math.log2(b / 122) / 0.7, 2)); };
  if (hint >= 60 && hint <= 200) { best = hint; while (best > 176) best /= 2; while (best < 72) best *= 2; } else for (let b = 72; b < 176; b += 0.5) { const v = score(b); if (v > bv) { bv = v; best = b; } }
  const c = best, w2 = hint ? 1.2 : 0.6; bv = -1e9; for (let b = c - w2; b <= c + w2; b += 0.05) { const p = fr * 60 / b, v = ac(8 * p) + ac(16 * p); if (v > bv) { bv = v; best = b; } }
  best = Math.round(best * 20) / 20; if (Math.abs(best - Math.round(best)) < 0.11) best = Math.round(best);
  const p = fr * 60 / best; let o = 0; bv = -1; for (let q = 0; q < p; q += 0.5) { let s = 0; for (let t = q; t < n - 1; t += p) s += e[t | 0]; if (s > bv) { bv = s; o = q; } }
  /* premier temps : celui des quatre où les graves attaquent le plus, toutes les quatre mesures comptées */
  let bar = 0; bv = -1; for (let j = 0; j < 4; j++) { let s = 0, c4 = 0; for (let t = o + j * p; t < n - 2; t += 4 * p) { s += Math.max(e[t | 0], e[(t | 0) + 1]); c4++; } s /= c4 || 1; if (s > bv * 1.04) { bv = s; bar = j; } }
  return { bpm: best, b0: Math.round((o + bar * p) * hop) };
}
onmessage = ({ data: m }) => {
  try {
    let r; if (m.track) r = make(m.track); else { const st = [m.ch], sr = m.sr, len = m.ch[0].length, t = m.bpm ? { bpm: m.bpm, b0: m.b0 } : tempo(m.ch[0], sr, m.hint); r = { st, len, sr, ...t, end: len }; }
    const p = pack(r.st, r.len, r.sr);
    postMessage({ id: m.id, ...p, len: r.len, sr: r.sr, bpm: r.bpm, b0: r.b0, end: r.end }, p.st.flat().map(a => a.buffer));
  } catch (e) { postMessage({ id: m.id, err: String(e) }); }
};
