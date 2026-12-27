/** Scene viewer: pinch, pan, forgiving taps on an id mask, and patches that dissolve a found object into the clean plate. */
import { h, image } from './dom.ts'; import data from './data/scenes.json';
export const W = 1536, H = 2048, MW = 768, MH = 1024;
export const MAX_CSS_W = 1800; // width of the scene in css px at maximum zoom (art/verify.py reads this)
export interface ItemInfo { id: string; vis: number; thin: number; box: number[] }
export const DATA = data as unknown as Record<string, Record<'a' | 'b', { evidence: string; items: ItemInfo[] }>>;
export interface Art { full: HTMLImageElement; clean: HTMLImageElement; ids: Uint8Array; items: ItemInfo[]; evidence: string }

export async function loadArt(scene: string, arr: 'a' | 'b'): Promise<Art> {
  const [full, clean, buf] = await Promise.all([image(`./scenes/${scene}_${arr}.webp`), image(`./scenes/${scene}_clean.webp`), fetch(`./scenes/${scene}_${arr}.ids`).then((r) => { if (!r.ok) throw new Error('ids'); return r.arrayBuffer(); })]);
  const b = new Uint8Array(buf), ids = new Uint8Array(MW * MH); let p = 0; for (let i = 0; i < b.length; i += 3) { const n = b[i + 1] | (b[i + 2] << 8); ids.fill(b[i], p, p + n); p += n; } if (p !== MW * MH) throw new Error('mask');
  return { full, clean, ids, ...DATA[scene][arr] };
}
/** canvas with the clean plate, shaped to one object plus its contact shadow; never touches pixels of other objects still in place */
export function patch(a: Art, id: string, gone: Set<string>): HTMLCanvasElement {
  const k = a.items.findIndex((x) => x.id === id) + 1, R = 20, bx = a.items[k - 1].box, x0 = Math.max(0, bx[0] - R), y0 = Math.max(0, bx[1] - R), x1 = Math.min(MW, bx[2] + R + 1), y1 = Math.min(MH, bx[3] + R + 1), w = x1 - x0, hh = y1 - y0, d = new Float32Array(w * hh).fill(99);
  for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) if (a.ids[(y + y0) * MW + x + x0] === k) d[y * w + x] = 0;
  const T = (i: number, j: number, c: number) => { if (d[j] + c < d[i]) d[i] = d[j] + c; };
  for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) { const i = y * w + x; if (x) T(i, i - 1, 1); if (y) { T(i, i - w, 1); if (x) T(i, i - w - 1, 1.41); if (x < w - 1) T(i, i - w + 1, 1.41); } }
  for (let y = hh - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) { const i = y * w + x; if (x < w - 1) T(i, i + 1, 1); if (y < hh - 1) { T(i, i + w, 1); if (x) T(i, i + w - 1, 1.41); if (x < w - 1) T(i, i + w + 1, 1.41); } }
  const m = h('canvas', { width: w, height: hh }), mc = m.getContext('2d')!, im = mc.createImageData(w, hh);
  for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) { const i = y * w + x, o = a.ids[(y + y0) * MW + x + x0]; let v = Math.min(1, Math.max(0, (R - d[i]) / (R - 5))); v = v * v * (3 - 2 * v); if (o && o !== k && !gone.has(a.items[o - 1].id)) v = 0; im.data[i * 4 + 3] = v * 255; }
  mc.putImageData(im, 0, 0);
  const c = h('canvas', { width: w * 2, height: hh * 2, className: 'patch' }), g = c.getContext('2d')!; g.drawImage(m, 0, 0, w * 2, hh * 2); g.globalCompositeOperation = 'source-in'; g.drawImage(a.clean, x0 * 2, y0 * 2, w * 2, hh * 2, 0, 0, w * 2, hh * 2); c.style.cssText = `left:${x0 * 2}px;top:${y0 * 2}px;width:${w * 2}px;height:${hh * 2}px`; return c;
}

export class Stage {
  el: HTMLElement; world: HTMLElement; s = 1; x = 0; y = 0; min = .2; max = MAX_CSS_W / W; twin?: Stage; onTap: (x: number, y: number, cx: number, cy: number) => void = () => {}; private pt = new Map<number, { x: number; y: number }>(); private moved = false; private ro: ResizeObserver; private raf = 0; private fitted = false;
  constructor(public art: Art) {
    const im = art.full.cloneNode() as HTMLImageElement; im.className = 'plate'; im.draggable = false; im.alt = ''; this.world = h('div', { className: 'world' }, im); this.el = h('div', { className: 'stage' }, this.world);
    this.el.addEventListener('pointerdown', (e) => this.down(e)); this.el.addEventListener('pointermove', (e) => this.move(e)); for (const n of ['pointerup', 'pointercancel'] as const) this.el.addEventListener(n, (e) => this.up(e));
    this.el.addEventListener('wheel', (e) => { e.preventDefault(); const r = this.el.getBoundingClientRect(); this.zoom(e.clientX - r.left, e.clientY - r.top, this.s * Math.exp(-e.deltaY * .002)); }, { passive: false }); this.ro = new ResizeObserver(() => this.fit()); this.ro.observe(this.el);
  }
  destroy() { this.ro.disconnect(); cancelAnimationFrame(this.raf); }
  fit() { const w = this.el.clientWidth, hh = this.el.clientHeight; if (!w || !hh) return; const m = Math.max(w / W, hh / H); if (!this.fitted) { this.s = m; this.x = (w - W * m) / 2; this.y = (hh - H * m) / 2; this.fitted = true; } this.min = m; this.apply(); }
  apply(sync = true) { const w = this.el.clientWidth, hh = this.el.clientHeight; this.s = Math.min(Math.max(this.max, this.min), Math.max(this.min, this.s)); this.x = Math.min(0, Math.max(w - W * this.s, this.x)); this.y = Math.min(0, Math.max(hh - H * this.s, this.y)); this.world.style.transform = `translate3d(${this.x}px,${this.y}px,0) scale(${this.s})`; if (sync && this.twin) { this.twin.s = this.s; this.twin.x = this.x; this.twin.y = this.y; this.twin.apply(false); } }
  zoom(cx: number, cy: number, n: number) { n = Math.min(Math.max(this.max, this.min), Math.max(this.min, n)); this.x = cx - ((cx - this.x) * n) / this.s; this.y = cy - ((cy - this.y) * n) / this.s; this.s = n; this.apply(); }
  private down(e: PointerEvent) { cancelAnimationFrame(this.raf); try { this.el.setPointerCapture(e.pointerId); } catch { /* synthetic */ } if (!this.pt.size) this.moved = false; else this.moved = true; this.pt.set(e.pointerId, { x: e.clientX, y: e.clientY }); this.sx = e.clientX; this.sy = e.clientY; }
  private sx = 0; private sy = 0;
  private move(e: PointerEvent) {
    const p = this.pt.get(e.pointerId); if (!p) return; const q = { x: e.clientX, y: e.clientY };
    if (this.pt.size === 1) { if (!this.moved && Math.hypot(q.x - this.sx, q.y - this.sy) < 9) return; if (!this.moved) { this.moved = true; } else { this.x += q.x - p.x; this.y += q.y - p.y; } this.apply(); }
    else { const o = [...this.pt.entries()].find(([k]) => k !== e.pointerId)![1], r = this.el.getBoundingClientRect(), d0 = Math.hypot(p.x - o.x, p.y - o.y) || 1, d1 = Math.hypot(q.x - o.x, q.y - o.y), mx = (q.x + o.x) / 2 - r.left, my = (q.y + o.y) / 2 - r.top; this.x += (q.x - p.x) / 2; this.y += (q.y - p.y) / 2; this.zoom(mx, my, (this.s * d1) / d0); }
    this.pt.set(e.pointerId, q);
  }
  private up(e: PointerEvent) { if (!this.pt.delete(e.pointerId) || this.pt.size || this.moved || e.type === 'pointercancel') return; const r = this.el.getBoundingClientRect(), cx = e.clientX - r.left, cy = e.clientY - r.top; this.onTap((cx - this.x) / this.s / 2, (cy - this.y) / this.s / 2, cx, cy); }
  /** nearest wanted object within a finger's reach; a tap squarely on another object is given less slack */
  hit(mx: number, my: number, want: Set<string>): string | null {
    const id = (x: number, y: number) => { if (x < 0 || y < 0 || x >= MW || y >= MH) return null; const v = this.art.ids[y * MW + x]; return v ? this.art.items[v - 1].id : null; }; const c = id(mx | 0, my | 0); if (c && want.has(c)) return c;
    const r = (c ? 9 : 17) / this.s / 2; let best = r * r + 1, res: string | null = null; const R = Math.ceil(r); for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) { const d = dx * dx + dy * dy; if (d > r * r || d >= best) continue; const q = id((mx + dx) | 0, (my + dy) | 0); if (q && want.has(q)) { best = d; res = q; } } return res;
  }
  centre(id: string): [number, number] { const b = this.art.items.find((i) => i.id === id)!.box; return [b[0] + b[2], b[1] + b[3]]; }
  remove(id: string, gone: Set<string>, animate = true) { const c = patch(this.art, id, gone); if (!animate) c.classList.add('in'); this.world.append(c); if (animate) requestAnimationFrame(() => requestAnimationFrame(() => c.classList.add('in'))); return c; }
  glideTo(id: string, scale: number) { const [ix, iy] = this.centre(id), w = this.el.clientWidth, hh = this.el.clientHeight, s0 = this.s, x0 = this.x, y0 = this.y, s1 = Math.max(this.s, Math.min(this.max, scale)), t0 = performance.now(); const go = (t: number) => { const u = Math.min(1, (t - t0) / 420), e = 1 - (1 - u) ** 3; this.s = s0 + (s1 - s0) * e; this.x = x0 + (w / 2 - ix * s1 - x0) * e; this.y = y0 + (hh / 2 - iy * s1 - y0) * e; this.apply(); if (u < 1) this.raf = requestAnimationFrame(go); }; this.raf = requestAnimationFrame(go); }
  ring(id: string, cls = 'ring') { const b = this.art.items.find((i) => i.id === id)!.box, [x, y] = this.centre(id), r = Math.max(70, Math.max(b[2] - b[0], b[3] - b[1]) * 1.15); const e = h('div', { className: cls, style: `left:${x - r}px;top:${y - r}px;width:${2 * r}px;height:${2 * r}px` }); this.world.append(e); return e; }
}
