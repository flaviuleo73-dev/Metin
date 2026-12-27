type Kid = Node | string | null | undefined | false; type Props = Record<string, unknown>;
export function h<K extends keyof HTMLElementTagNameMap>(tag: K, p: Props = {}, ...kids: (Kid | Kid[])[]): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(p)) { if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v as EventListener); else if (k === 'style') e.style.cssText = v as string; else if (k in e && k !== 'list') (e as unknown as Props)[k] = v; else e.setAttribute(k, v === true ? '' : String(v)); }
  for (const c of kids.flat()) if (c != null && c !== false) e.append(c); return e;
}
export function s(tag: string, p: Record<string, string | number> = {}, ...kids: Node[]) { const e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [k, v] of Object.entries(p)) e.setAttribute(k, String(v)); e.append(...kids); return e; }
export const wait = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
export const fmt = (n: number) => Math.round(n).toLocaleString('en-GB');
export const clock = (x: number) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`;
export function image(src: string): Promise<HTMLImageElement> { return new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(src)); i.src = src; }); }
const PATHS: Record<string, string> = {
  back: 'M15 5l-7 7 7 7', hint: 'M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V17h5v-1.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3zM10 20h4', pause: 'M9 5v14M15 5v14', check: 'M5 12.5l4.5 4.5L19 7.5', lock: 'M7 11V8a5 5 0 0 1 10 0v3M5.5 11h13v9h-13z', eye: 'M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12zM12 9.2a2.8 2.8 0 1 0 0 5.6 2.8 2.8 0 0 0 0-5.6z',
  gear: 'M12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7zM12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3M5.5 5.5l2.1 2.1M16.4 16.4l2.1 2.1M18.5 5.5l-2.1 2.1M7.6 16.4l-2.1 2.1', file: 'M4 6h6l2 2.5h8V19H4z', people: 'M9 11a3.2 3.2 0 1 0 0-6.4A3.2 3.2 0 0 0 9 11zM3 19.5c0-3.6 2.6-5.6 6-5.6s6 2 6 5.6M16 5.2a3 3 0 0 1 0 5.7M17.5 14.3c2.2.7 3.5 2.5 3.5 5.2', flask: 'M9.5 3.5h5M10.5 3.5V9L5 18.6c-.5 1 .1 1.9 1.2 1.9h11.6c1.1 0 1.7-.9 1.2-1.9L13.5 9V3.500M7.7 14.500h8.6', note: 'M6 3.500h12v17H6zM9 8h6M9 11.500h6M9 15h4', medal: 'M8 3.500l4 6 4-6M12 9.500a5.3 5.3 0 1 0 0 10.6 5.3 5.3 0 0 0 0-10.600z',
};
export function icon(n: string) { return s('svg', { viewBox: '0 0 24 24', class: 'ic', 'aria-hidden': 'true' }, s('path', { d: PATHS[n], fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' })); }
export const stars = (n: number) => h('span', { className: 'stars', 'aria-label': `${n}/3` }, [1, 2, 3].map((i) => { const e = s('svg', { viewBox: '0 0 24 24', class: i <= n ? 'on' : '' }, s('path', { d: 'M12 2.600l2.7 6.2 6.7.600-5.1 4.4 1.5 6.600L12 16.900l-5.8 3.5 1.5-6.600L2.6 9.400l6.7-.600z' })); return e; }));
