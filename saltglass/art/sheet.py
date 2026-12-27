"""Contact sheet of the library: python sheet.py out.png [ids...]"""
import sys, random, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kit import *; import items
out = sys.argv[1]; ids = sys.argv[2:] or list(items.LIB) + list(items.EV); print(len(items.LIB), 'objects')
reset(); setup(1500, 1500, 24); world('#8fa3a8', .5); n = math.ceil(math.sqrt(len(ids)))
G().box(wood('#4a2f1c', '#7a5232'), 30, 30, .1, t(0, 0, -.1)).obj('floor')
for i, id in enumerate(ids):
    o = items.build(id, random.Random(i + 1)); d = items.LIB.get(id) or items.EV[id]; s = .8 / d['size']; o.scale = (s, s, s); o.location = (i % n - n / 2 + .5, n / 2 - .5 - i // n, 0); o.rotation_euler[2] = math.radians(15)
light('AREA', (-4, -5, 9), 900, '#ffd9a8', 3, (0, 0, 0)); light('AREA', (7, 5, 7), 500, '#a8d0ff', 4, (0, 0, 0))
c = camera((0, -n * 1.35, n * 1.75), (0, -.1, 0)); c.data.type = 'ORTHO'; c.data.ortho_scale = n * 1.0
render(out)
