"""Converts art/build -> public/: webp scenes, run-length id masks, silhouettes, scenes.json. Safe to run before all renders exist."""
import sys, os, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import items, random
from PIL import Image, ImageDraw
B = os.path.join(HERE, 'build'); O = os.path.join(HERE, '..', 'public'); [os.makedirs(os.path.join(O, d), exist_ok=True) for d in ('scenes', 'sil', 'people', 'img')]
def webp(src, dst, q=84, size=None):
    if not os.path.exists(src): print('missing', os.path.basename(src)); return
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src): return
    im = Image.open(src).convert('RGB'); im = im.resize(size, Image.LANCZOS) if size else im; im = im.point([round(255 * (v / 255) ** .84) for v in range(256)] * 3) if '/scenes/' in dst else im; im.save(dst, quality=q, method=6)
out = {}
for n in 'hotshop bench office desk boathouse skiff'.split():
    webp(f'{B}/{n}_clean.png', f'{O}/scenes/{n}_clean.webp'); out[n] = {}
    for a in 'ab':
        webp(f'{B}/{n}_{a}.png', f'{O}/scenes/{n}_{a}.webp'); J = json.load(open(f'{B}/{n}_{a}.json')); m = np.load(f'{B}/{n}_{a}.mask.npy').ravel(); cut = np.flatnonzero(np.diff(m)) + 1; st = np.r_[0, cut]; en = np.r_[cut, len(m)]; r = bytearray()
        for s, e in zip(st, en):
            L = int(e - s)
            while L > 0: k = min(L, 65535); r += bytes((int(m[s]), k & 255, k >> 8)); L -= k
        open(f'{O}/scenes/{n}_{a}.ids', 'wb').write(r); out[n][a] = dict(evidence=J['evidence'], items=[dict(id=i, vis=J['items'][i]['vis'], thin=J['items'][i]['thin'], box=J['items'][i]['bbox']) for i in J['ids']])
json.dump(out, open(os.path.join(HERE, '..', 'src', 'data', 'scenes.json'), 'w'), separators=(',', ':'))
for w in 'odile maud felix tarrow corvin beckwith'.split():
    for e in 'calm nervous caught'.split(): webp(f'{B}/p_{w}_{e}.png', f'{O}/people/{w}_{e}.webp', 86)
for p in 'photo_a photo_umbrella photo_scarf photo_satchel title'.split(): webp(f'{B}/{p}.png', f'{O}/img/{p}.webp', 86)
if os.path.exists(f'{B}/title.png'):
    im = Image.open(f'{B}/title.png').convert('RGB'); w, h = im.size; s = int(w * .92); c = im.crop((int(w * .5 - s / 2), int(h * .645 - s / 2), int(w * .5 + s / 2), int(h * .645 + s / 2)))
    for k in (180, 192, 512): c.resize((k, k), Image.LANCZOS).save(f'{O}/img/icon-{k}.png')
if '--sil' in sys.argv:
    reset()
    for id in list(items.LIB) + list(items.EV):
        g = G(); (items.LIB.get(id) or items.EV[id])['fn'](g, random.Random(1)); g.normalise(1); v = g.verts(); v = v - (v.max(0) + v.min(0)) / 2; hgt = np.ptp(v[:, 2]); el = 78 if hgt < .33 else 22; az = 0 if hgt < .33 else -24
        p = v @ t(rz=az)[:3, :3].T @ t(rx=90 - el)[:3, :3].T if False else (t(rx=-(90 - el)) @ t(rz=az))[:3, :3] @ v.T; X, Y = p[0], p[1]; 
        if hgt >= .33: pass
        k = max(np.ptp(X), np.ptp(Y)); N = 480; X = (X - (X.max() + X.min()) / 2) / k * N * .94 + N / 2; Y = N / 2 - (Y - (Y.max() + Y.min()) / 2) / k * N * .94; im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); [d.polygon([(X[i], Y[i]) for i in f], fill=255) for f in g.F]; im = im.resize((120, 120), Image.LANCZOS); z = Image.new('RGBA', (120, 120), (255, 255, 255, 0)); z.putalpha(im); z.save(f'{O}/sil/{id}.webp', lossless=True)
print('packed')
