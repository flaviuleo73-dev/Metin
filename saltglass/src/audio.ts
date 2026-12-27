/** Everything is synthesised on the phone: glass chimes, rain, foghorn and a slow generative score. No audio files. */
import { S } from './save.ts';
let ac: AudioContext | null = null, master: GainNode, mus: GainNode, sfx: GainNode, verb: ConvolverNode, timer = 0, step = 0;
let tense = false;
function boot() {
  if (ac) return; const K = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext; if (!K) return;
  ac = new K(); master = ac.createGain(); master.gain.value = .9; master.connect(ac.destination); mus = ac.createGain(); sfx = ac.createGain(); mus.gain.value = 0; sfx.gain.value = 1;
  verb = ac.createConvolver(); const n = ac.sampleRate * 2.6, b = ac.createBuffer(2, n, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3; } verb.buffer = b;
  const w = ac.createGain(); w.gain.value = .35; verb.connect(w); w.connect(master); mus.connect(master); mus.connect(verb); sfx.connect(master); sfx.connect(verb); rain(); apply();
}
export function unlock() { boot(); if (ac && ac.state !== 'running') void ac.resume(); }
export function apply() { if (!ac) return; const t = ac.currentTime; mus.gain.setTargetAtTime(S.music ? .55 : 0, t, .4); clearInterval(timer); if (S.music) timer = window.setInterval(bar, 3800), bar(); }
export const setTense = (v: boolean) => { tense = v; };
document.addEventListener('visibilitychange', () => { if (!ac) return; if (document.hidden) void ac.suspend(); else void ac.resume(); });
function rain() {
  if (!ac) return; const n = ac.sampleRate * 4, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = l * .92 + (Math.random() * 2 - 1) * .08; d[i] = l * 1.4 + (Math.random() < .0009 ? (Math.random() - .5) * .9 : 0); }
  const s = ac.createBufferSource(); s.buffer = b; s.loop = true; const f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1500; f.Q.value = .35; const g = ac.createGain(); g.gain.value = .16; s.connect(f); f.connect(g); g.connect(mus); s.start();
}
const hz = (m: number) => 440 * 2 ** ((m - 69) / 12);
function tone(out: AudioNode, f: number, t: number, a: number, d: number, v: number, type: OscillatorType = 'sine', lp = 0) {
  if (!ac) return; const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); o.connect(g);
  if (lp) { const q = ac.createBiquadFilter(); q.frequency.value = lp; g.connect(q); q.connect(out); } else g.connect(out); o.start(t); o.stop(t + a + d + .05);
}
const CH = [[38, 57, 60, 65], [34, 53, 58, 62], [41, 57, 60, 67], [36, 55, 58, 64], [38, 53, 57, 64], [31, 55, 58, 62], [34, 57, 62, 65], [33, 55, 61, 64]], SC = [74, 77, 79, 81, 84, 86];
function bar() {
  if (!ac || ac.state !== 'running' || document.hidden) return; const t = ac.currentTime + .05, c = CH[step++ % CH.length];
  tone(mus, hz(c[0]), t, .5, 3.6, .22, 'triangle', 320); c.slice(1).forEach((m, i) => { tone(mus, hz(m), t + i * .06, 1.2, 3, .045, 'sawtooth', 700); tone(mus, hz(m) * 1.004, t + i * .06, 1.2, 3, .04, 'sawtooth', 600); });
  for (let i = 0; i < 4; i++) if (Math.random() < .5) chime(mus, hz(SC[Math.floor(Math.random() * SC.length)]), t + i * .95 + (i % 2 ? .16 : 0), .04); if (tense) for (let i = 0; i < 8; i++) tone(mus, hz(c[0] + 12), t + i * .475, .01, .16, .1, 'triangle', 500);
  if (step % 9 === 4) { tone(mus, 87, t, .4, 2.6, .12, 'sawtooth', 210); tone(mus, 65, t + .1, .4, 2.6, .1, 'sawtooth', 180); }
}
function chime(out: AudioNode, f: number, t: number, v: number) { tone(out, f, t, .003, 1.1, v); tone(out, f * 2.76, t, .002, .5, v * .4); tone(out, f * 5.4, t, .001, .18, v * .22); }
function noise(t: number, d: number, v: number, f: number, q = 1) { if (!ac) return; const n = Math.ceil(ac.sampleRate * d), b = ac.createBuffer(1, n, ac.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2; const s = ac.createBufferSource(); s.buffer = b; const w = ac.createBiquadFilter(); w.type = 'bandpass'; w.frequency.value = f; w.Q.value = q; const g = ac.createGain(); g.gain.value = v; s.connect(w); w.connect(g); g.connect(sfx); s.start(t); }
export function play(n: 'find' | 'evidence' | 'miss' | 'hint' | 'tap' | 'page' | 'win' | 'star' | 'lose' | 'bad' | 'good' | 'caught' | 'tick', k = 1) {
  if (!ac || !S.sfx) return; const t = ac.currentTime + .005;
  if (n === 'find') { const m = [74, 77, 79, 81, 84, 86, 89, 93][Math.min(7, k - 1)]; chime(sfx, hz(m), t, .2); chime(sfx, hz(m + 7), t + .07, .12); }
  else if (n === 'evidence') [62, 69, 74, 81].forEach((m, i) => chime(sfx, hz(m), t + i * .09, .18)); else if (n === 'miss') { tone(sfx, 120, t, .004, .13, .22, 'triangle'); noise(t, .06, .12, 500); }
  else if (n === 'hint') [81, 86, 93].forEach((m, i) => chime(sfx, hz(m), t + i * .06, .1)); else if (n === 'tap') { tone(sfx, 520, t, .002, .05, .07, 'triangle'); noise(t, .02, .06, 2500); } else if (n === 'page') noise(t, .16, .16, 1900, .6);
  else if (n === 'win') [62, 65, 69, 74, 77, 81].forEach((m, i) => chime(sfx, hz(m), t + i * .1, .18)); else if (n === 'star') chime(sfx, hz(79 + k * 4), t, .22); else if (n === 'lose') [65, 62, 58].forEach((m, i) => tone(sfx, hz(m), t + i * .2, .02, .5, .14, 'triangle')); else if (n === 'bad') { tone(sfx, 150, t, .005, .2, .2, 'sawtooth', 400); tone(sfx, 142, t, .005, .22, .2, 'sawtooth', 400); }
  else if (n === 'good') { chime(sfx, hz(77), t, .16); chime(sfx, hz(84), t + .09, .16); } else if (n === 'caught') { noise(t, .5, .3, 3200, .5); [50, 56, 62].forEach((m) => tone(sfx, hz(m), t, .01, 1.4, .13, 'sawtooth', 900)); } else if (n === 'tick') tone(sfx, 900, t, .001, .04, .08, 'square', 1800);
}
