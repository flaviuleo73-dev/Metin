/** All player-facing text lives in text/<lang>/*.json. To add Romanian: copy text/en to text/ro, translate, add it to LANGS. */
import ui from './text/en/ui.json'; import items from './text/en/items.json'; import ach from './text/en/achievements.json'; import case1 from './text/en/case1.json';
const LANGS = { en: { ui, items, ach, case1 } };
const L = LANGS.en;
export const t = (k: string, v: Record<string, string | number> = {}) => ((L.ui as Record<string, string>)[k] ?? k).replace(/\{(\w+)\}/g, (_, n) => String(v[n] ?? ''));
export const itemName = (id: string) => (L.items as Record<string, string>)[id] ?? id;
export const ACH = L.ach as unknown as Record<string, [string, string]>;
export type Line = [string, 'calm' | 'nervous' | 'caught', string];
export interface Person { name: string; short: string; role: string; alibi: string; relation: string; box: string; boat: string; claim: string; refute: string; break: string; motive: string; confession: string }
export const C = L.case1 as unknown as {
  title: string; number: string; victim: string; blurb: string; places: Record<string, [string, string]>; odile: string; odilerole: string; intro: Line[]; twist1: Line[]; twist2: Line[]; ready: Line[]; arrest: Line[]; thread: Line[];
  facts: Record<string, Record<string, string>>; seen: Record<string, Record<string, string>>; lab: Record<string, Record<string, Record<string, string>>>; letter: string[]; suspects: Record<string, Person>; decisive: Record<string, string>;
  boxhints: { sum: string; odd: string; even: string; big: string; tag: string; pos: string[] };
};
