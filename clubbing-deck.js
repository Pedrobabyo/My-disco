/* My Clubbing : les deux platines dans un seul processeur, pour un calage exact à l'échantillon près. */
const mk = () => ({ st: null, g: [1, 1, 1], gt: [1, 1, 1], len: 0, sr: 32000, bpm: 120, b0: 0, pos: 0, play: false, cur: 0, tr: 1, sync: false,
  loop: null, slip: null, rev: false, scr: false, tgt: 0, brake: false, spin: 0, gate: 0, crush: 0, hold: [0, 0], hn: 0, last: [0, 0], off: [0, 0], jump: false });
class Decks extends AudioWorkletProcessor {
  constructor() {
    super(); this.d = [mk(), mk()]; this.n = 0;
    this.port.onmessage = ({ data: m }) => this.on(m);
  }
  beat(d, p = d.pos) { return (p - d.b0) / d.sr * d.bpm / 60; }
  ratio(o, d) { let r = o.bpm / d.bpm; while (r > 1.42) r /= 2; while (r < 0.71) r *= 2; return r; }
  to(d, p) { d.pos = p; d.jump = true; }
  /* place le deck sur le même temps de la mesure que l'autre */
  snap(d, o) {
    if (!d.sync || !o.play || !o.st || !d.st) return;
    d.tr = o.tr * this.ratio(o, d);
    const same = Math.abs(this.ratio(o, d) - o.bpm / d.bpm) < 0.01, n = same ? 4 : 1;
    let e = (this.beat(o) - this.beat(d)) % n; if (e > n / 2) e -= n; if (e < -n / 2) e += n;
    this.to(d, d.pos + e * 60 / d.bpm * d.sr);
  }
  on(m) {
    const d = this.d[m.d], o = this.d[1 - m.d];
    switch (m.k) {
      case "load": Object.assign(d, mk(), { sync: d.sync, gt: d.gt, g: d.g, gate: d.gate, crush: d.crush, tr: m.keep ? d.tr : 1, st: m.st, len: m.len, sr: m.sr, bpm: m.bpm, b0: m.b0, pos: m.b0 }); break;
      case "play": if (!d.st) break; if (d.pos >= d.len - 10) this.to(d, d.b0); d.play = true; d.brake = false; d.spin = 0; this.snap(d, o); break;
      case "stop": d.play = false; d.brake = !!m.brake; break;
      case "spin": d.play = false; d.spin = 1; d.cur = -5; break;
      case "seek": this.to(d, m.p); if (d.slip !== null) d.slip = m.p; if (d.play && m.q) this.snap(d, o); break;
      case "sync": d.sync = m.v; if (m.v) { o.sync = false; if (d.play) this.snap(d, o); else if (o.st && o.play) d.tr = o.tr * this.ratio(o, d); } break;
      case "tr": d.tr = m.v; break;
      case "grid": d.bpm = m.bpm; d.b0 = m.b0; break;
      case "loop": d.loop = m.v; if (m.v && d.pos >= m.v[1]) this.to(d, m.v[0] + (d.pos - m.v[0]) % (m.v[1] - m.v[0])); break;
      case "roll": if (m.v) { if (d.slip === null) d.slip = d.pos; const l = m.v * 60 / d.bpm * d.sr, a = d.b0 + Math.floor((d.slip - d.b0) / l) * l; d.keep = d.keep === undefined ? d.loop : d.keep; d.loop = [a, a + l]; }
        else { d.loop = d.keep || null; d.keep = undefined; if (d.slip !== null) this.to(d, d.slip); d.slip = null; } break;
      case "rev": if (m.v) { d.slip = d.pos; d.rev = true; } else { d.rev = false; if (d.slip !== null) this.to(d, d.slip); d.slip = null; } break;
      case "scr": if (m.on !== undefined) { if (m.on) { d.scr = true; d.tgt = d.pos; } else { d.scr = false; if (d.play) this.snap(d, o); } } else d.tgt += m.v * d.sr; break;
      case "stem": d.gt[m.i] = m.v; break;
      case "gate": d.gate = m.v; break;
      case "crush": d.crush = m.v; break;
    }
  }
  process(_, outs) {
    const N = outs[0][0].length;
    for (let i = 0; i < 2; i++) {
      const d = this.d[i], o = this.d[1 - i], L = outs[i][0], R = outs[i][1] || L;
      if (!d.st) { L.fill(0); R.fill(0); continue; }
      if (d.sync && o.st && o.play) d.tr = o.tr * this.ratio(o, d);
      let want = d.play ? d.tr : 0;
      if (d.rev) want = -want;
      const short = x => x.loop && (x.loop[1] - x.loop[0]) < 0.99 * 60 / x.bpm * x.sr;
      if (d.sync && d.play && o.play && !d.scr && !o.scr && !d.rev && !o.rev && !short(d) && !short(o)) {
        let e = this.beat(o) - this.beat(d); e -= Math.round(e); if (Math.abs(e) < 0.4) want += Math.max(-0.02, Math.min(0.02, e * 0.4));
      }
      const q = d.sr / sampleRate, last = d.len - 2;
      const k = d.brake ? 0 : d.spin ? 1 / (0.45 * sampleRate) : 1 / (0.006 * sampleRate), bs = d.tr / (0.9 * sampleRate);
      for (let s = 0; s < N; s++) {
        if (d.scr) d.cur += (Math.max(-12, Math.min(12, (d.tgt - d.pos) / (0.03 * d.sr))) - d.cur) * 0.006;
        else if (d.brake) { d.cur = Math.max(0, d.cur - bs); }
        else d.cur += (want - d.cur) * k;
        d.pos += d.cur * q;
        if (d.slip !== null && d.play) d.slip += d.tr * q;
        if (d.loop && !d.scr && d.pos >= d.loop[1] && d.pos < d.loop[1] + d.sr) { d.pos -= d.loop[1] - d.loop[0]; d.jump = true; }
        let l = 0, r = 0; const p = d.pos;
        if (p >= 0 && p < last && Math.abs(d.cur) > 0.0005) {
          const a = p | 0, f = p - a;
          for (let j = 0; j < d.st.length; j++) {
            d.g[j] += (d.gt[j] - d.g[j]) * 0.002; const g = d.g[j] / 32768; if (g < 1e-8) continue;
            const A = d.st[j][0], B = d.st[j][1], x = (A[a] + (A[a + 1] - A[a]) * f) * g; l += x; r += B ? (B[a] + (B[a + 1] - B[a]) * f) * g : x;
          }
          const v = Math.min(1, Math.abs(d.cur) * 6); l *= v; r *= v;
        }
        if (d.gate) { let b = this.beat(d) * d.gate; b -= Math.floor(b); const e = b < 0.5 ? Math.min(1, b * 25) : Math.max(0, 1 - (b - 0.5) * 25); l *= e; r *= e; }
        if (d.crush) { if (++d.hn >= 1 + d.crush * 14) { d.hn = 0; const z = Math.pow(2, 10 - d.crush * 6); d.hold[0] = Math.round(l * z) / z; d.hold[1] = Math.round(r * z) / z; } l = d.hold[0]; r = d.hold[1]; }
        if (d.jump) { d.off[0] = d.last[0] - l; d.off[1] = d.last[1] - r; d.jump = false; }
        d.off[0] *= 0.99; d.off[1] *= 0.99;
        L[s] = d.last[0] = l + d.off[0]; R[s] = d.last[1] = r + d.off[1];
      }
      if (d.play && d.pos >= last && !d.loop) { d.play = false; d.cur = 0; this.port.postMessage({ end: i }); }
      if (d.spin && Math.abs(d.cur) < 0.02) d.spin = 0;
      if (d.brake && d.cur === 0) d.brake = false;
      if (d.pos < 0 && !d.play && d.cur < 0) { d.pos = 0; d.cur = 0; }
    }
    if ((this.n += N) >= 1024) { this.n = 0; this.port.postMessage({ s: this.d.map(d => [d.pos, d.cur, d.tr, d.play]), t: currentTime }); }
    return true;
  }
}
registerProcessor("decks", Decks);
