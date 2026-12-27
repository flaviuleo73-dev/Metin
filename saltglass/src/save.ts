import type { Ev, Mystery, Scene, Suspect } from './logic.ts';
export type Mode = 'classic' | 'sil' | 'time' | 'diff';
export type Ask = 'alibi' | 'relation' | 'box' | 'boat';
export interface Run { m: Mystery; intro: boolean; twist1: boolean; twist2: boolean; ready: boolean; scenes: Partial<Record<Scene, boolean>>; arr: Record<Scene, 'a' | 'b'>; lab: Partial<Record<Ev, boolean>>; asked: Partial<Record<Suspect, Ask[]>>; broken: Suspect[]; score: number; wrong: number; closed: boolean }
export interface Search { scene: Scene; arr: 'a' | 'b'; mode: Mode; inCase: boolean; targets: string[]; found: string[]; score: number; time: number; hints: number; best: number }
export interface Rec { score: number; stars: number; time: number }
export interface Save {
  game: 'saltglass'; v: 1; xp: number; music: boolean; sfx: boolean; run: Run | null; search: Search | null; closed: number; culprits: Suspect[]; lastDecisive?: Ev;
  rec: Record<string, Rec>; ach: string[]; found: number; combo: number; lastArr: Partial<Record<Scene, 'a' | 'b'>>; recent: Partial<Record<Scene, string[]>>;
}
const KEY = 'saltglass.save.v1';
export const fresh = (): Save => ({ game: 'saltglass', v: 1, xp: 0, music: true, sfx: true, run: null, search: null, closed: 0, culprits: [], rec: {}, ach: [], found: 0, combo: 0, lastArr: {}, recent: {} });
export function parse(txt: string): Save | null {
  try {
    const t = txt.trim(); const o = JSON.parse(t.startsWith('{') ? t : decodeURIComponent(escape(atob(t.replace(/\s/g, '')))));
    if (!o || o.game !== 'saltglass' || o.v !== 1 || typeof o.xp !== 'number' || typeof o.rec !== 'object' || !Array.isArray(o.ach) || !Array.isArray(o.culprits)) return null;
    if (o.run && !(o.run.m?.culprit && o.run.m.people && o.run.scenes && o.run.lab)) return null;
    return { ...fresh(), ...o };
  } catch { return null; }
}
export let S: Save = fresh();
export function setSave(n: Save) { S = n; }
export let onSaveError: { fn: () => void } = { fn: () => {} };
export function load() { try { const t = localStorage.getItem(KEY); if (t) { const p = parse(t); if (p) S = p; else localStorage.setItem(KEY + '.broken', t); } } catch { /* private mode */ } }
export function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { onSaveError.fn(); } }
export const encode = () => btoa(unescape(encodeURIComponent(JSON.stringify(S))));
export const RANKS = [0, 40000, 120000, 260000, 450000, 700000, 1000000, 1500000];
export const rank = (xp = S.xp) => { let i = 0; while (i + 1 < RANKS.length && xp >= RANKS[i + 1]) i++; return i; };
