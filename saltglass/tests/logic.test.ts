import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { generate, judge, SUSPECTS, STEPS, TRAITS, VALUES } from '../src/logic.ts';
const J = (p: string) => JSON.parse(fs.readFileSync(new URL(p, import.meta.url), 'utf8'));
test('5000 cases: exactly one suspect+evidence pair is accepted', () => {
  const seen: Record<string, number> = {}, dec: Record<string, number> = {};
  for (let i = 0; i < 5000; i++) {
    const m = generate(i * 7919 + 3); let ok = 0;
    for (const s of SUSPECTS) for (const e of STEPS) if (judge(m, s, e.ev).ok) ok++;
    assert.equal(ok, 1); assert.equal(SUSPECTS.filter((s) => TRAITS.every((t) => m.people[s][t] === m.people[m.culprit][t])).length, 1);
    seen[m.culprit] = (seen[m.culprit] || 0) + 1; dec[m.decisive] = (dec[m.decisive] || 0) + 1;
  }
  assert.equal(Object.keys(seen).length, 5); assert.equal(Object.keys(dec).length, 6);
});
test('replay changes the culprit', () => { for (let i = 0; i < 500; i++) { const a = generate(i); assert.notEqual(generate(i + 1000, [a.culprit]).culprit, a.culprit); } });
test('text exists for every trait, suspect, item and scene', () => {
  const c = J('../src/text/en/case1.json'), it = J('../src/text/en/items.json'), sc = J('../src/data/scenes.json');
  for (const s of STEPS) for (const v of VALUES[s.trait]) { assert.ok(c.facts[s.trait][v]); assert.ok(c.seen[s.trait][v]); assert.ok(c.lab[s.ev][s.trait][v]); }
  const refs = SUSPECTS.map((s) => { const p = c.suspects[s]; for (const k of ['name', 'short', 'role', 'alibi', 'relation', 'box', 'boat', 'claim', 'refute', 'break', 'motive', 'confession']) assert.ok(p[k], s + k); return p.refute; });
  assert.equal(new Set(refs).size, 5);
  for (const s of STEPS) for (const a of ['a', 'b']) { const x = sc[s.scene][a]; assert.equal(x.evidence, s.ev); assert.ok(x.items.length >= 46); for (const i of x.items) { assert.ok(it[i.id], i.id); assert.ok(fs.existsSync(new URL(`../public/sil/${i.id}.webp`, import.meta.url))); } }
  assert.equal(new Set(Object.values(it)).size, Object.keys(it).length, 'names must be unique');
});
