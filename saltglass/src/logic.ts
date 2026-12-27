/** Case generator: picks a culprit, hands out traits and guarantees exactly one logical solution. No DOM, no text. */
export const SUSPECTS = ['maud', 'felix', 'tarrow', 'corvin', 'beckwith'] as const;
export const TRAITS = ['sole', 'stain', 'hand', 'habit', 'print', 'extra'] as const;
export type Suspect = (typeof SUSPECTS)[number];
export type Trait = (typeof TRAITS)[number];
export type Profile = Record<Trait, string>;
export const VALUES: Record<Trait, string[]> = {
  sole: ['deck', 'hobnail', 'smooth'], stain: ['cobalt', 'copper', 'amber'], hand: ['left', 'right'],
  habit: ['aniseed', 'cloves', 'pipe'], print: ['loop', 'whorl', 'arch'], extra: ['umbrella', 'scarf', 'satchel'],
};
/** scene order, the evidence each holds and the trait that evidence proves */
export const STEPS = [
  { scene: 'hotshop', ev: 'ev_ash', trait: 'sole' }, { scene: 'bench', ev: 'ev_rag', trait: 'stain' },
  { scene: 'office', ev: 'ev_box', trait: 'hand' }, { scene: 'desk', ev: 'ev_letter', trait: 'habit' },
  { scene: 'boathouse', ev: 'ev_lantern', trait: 'print' }, { scene: 'skiff', ev: 'ev_photos', trait: 'extra' },
] as const;
export type Scene = (typeof STEPS)[number]['scene'];
export type Ev = (typeof STEPS)[number]['ev'];
export const SCENES = STEPS.map((s) => s.scene) as Scene[];

export interface Mystery { seed: number; culprit: Suspect; decisive: Ev; people: Record<Suspect, Profile> }

export function rng(seed: number) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const shuffle = <T,>(a: readonly T[], r: () => number): T[] => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };

/** traits of the culprit that nobody else shares */
export function uniqueTraits(m: Pick<Mystery, 'culprit' | 'people'>): Trait[] {
  return TRAITS.filter((t) => SUSPECTS.every((s) => s === m.culprit || m.people[s][t] !== m.people[m.culprit][t]));
}
export function fits(m: Mystery, s: Suspect): Trait[] { return TRAITS.filter((t) => m.people[s][t] === m.people[m.culprit][t]); }

export function generate(seed: number, avoid: Suspect[] = [], lastDecisive?: Ev): Mystery {
  const r = rng(seed); const pick = <T,>(a: readonly T[]) => a[Math.floor(r() * a.length)];
  const pool = SUSPECTS.filter((s) => !avoid.includes(s)); const culprit = pick(pool.length ? pool : SUSPECTS);
  const step = pick(STEPS.filter((s) => s.ev !== lastDecisive));
  for (;;) {
    const people = {} as Record<Suspect, Profile>;
    for (const s of SUSPECTS) people[s] = Object.fromEntries(TRAITS.map((t) => [t, pick(VALUES[t])])) as Profile;
    const k = people[culprit];
    for (const s of SUSPECTS) if (s !== culprit) people[s][step.trait] = pick(VALUES[step.trait].filter((v) => v !== k[step.trait]));
    const m: Mystery = { seed, culprit, decisive: step.ev, people };
    const u = uniqueTraits(m);
    // every other clue is shared by one to three innocents; innocents look guilty to different degrees, never fully
    const shared = TRAITS.filter((t) => t !== step.trait).every((t) => { const n = SUSPECTS.filter((s) => s !== culprit && people[s][t] === k[t]).length; return n >= 1 && n <= 3; });
    const counts = SUSPECTS.filter((s) => s !== culprit).map((s) => fits(m, s).length);
    if (u.length === 1 && u[0] === step.trait && shared && counts.every((n) => n >= 1 && n <= 4) && Math.max(...counts) >= 3) return m;
  }
}

/** checks an arrest; explains the first thing that does not add up */
export function judge(m: Mystery, s: Suspect, ev: Ev): { ok: true } | { ok: false; trait: Trait; kind: 'person' | 'evidence'; other?: Suspect } {
  const t = STEPS.find((x) => x.ev === ev)!.trait;
  if (s !== m.culprit) { const bad = TRAITS.filter((x) => m.people[s][x] !== m.people[m.culprit][x]); return { ok: false, trait: bad.includes(t) ? t : bad[0], kind: 'person' }; }
  if (ev !== m.decisive) return { ok: false, trait: t, kind: 'evidence', other: SUSPECTS.find((x) => x !== s && m.people[x][t] === m.people[s][t]) };
  return { ok: true };
}
