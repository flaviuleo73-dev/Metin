"""Six locations. Each builder adds fixed decor and returns the surfaces on which hidden objects may rest."""
import random, math
from kit import *
from items import rrect, star

def cglass(col, a=.5):
    m = tint(col, a); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = rgb(col); b.inputs['Emission Strength'].default_value = .02; b.inputs['Coat Weight'].default_value = 1; return m

class Room:
    def __init__(s): s.surf, s.nomask = [], []
    def flat(s, x0, x1, y0, y1, z, h=1.0, w=1.0, blocks=None): d = dict(k='flat', x0=x0, x1=x1, y0=y0, y1=y1, z=z, h=h, w=w, blocks=blocks or []); s.surf.append(d); return d
    def wall(s, side, c, u0, u1, z0, z1, w=1.0, blocks=None): s.surf.append(dict(k='wall', side=side, c=c, x0=u0, x1=u1, y0=z0, y1=z1, w=w, blocks=blocks or [], h=.35))
    def lean(s, side, c, u0, u1, z=0, w=1.0): s.surf.append(dict(k='lean', side=side, c=c, x0=u0, x1=u1, z=z, w=w, y0=0, y1=2.2, blocks=[], h=.5))


R0 = random.Random(77)
def ru(a, b): return R0.uniform(a, b)
def put(fn, x=0, y=0, z=0, rx=0, ry=0, rz=0, bevel=.006, name='decor'):
    g = G(); fn(g); o = g.obj(name, bevel); o.matrix_world = [list(r) for r in t(x, y, z, rx, ry, rz)]
    from mathutils import Matrix
    o.matrix_world = Matrix(t(x, y, z, rx, ry, rz).tolist()); return o

OAK = ('#2c1a10', '#7a5132'); DARK = ('#1c0f0a', '#4e2c1a'); PINE = ('#5a3d22', '#a37c4c'); GREY = ('#33302b', '#6f675a'); TEAL = '#1f4a4c'

def planks(m, n, L, W, th=.03, gap=.006):
    def f(g):
        w = W / n
        for i in range(n): g.box(m[i % len(m)], w - gap, L, th, t(-W / 2 + (i + .5) * w, 0, ru(-.003, .003) - th))
    return f
def crate(sx, sy, sz, m=PINE, open_=True, label=None):
    w = wood(*m, .7)
    def f(g):
        k = max(2, int(sz / .14)); h = sz / k
        for i in range(k):
            for s in (-1, 1): g.box(w, sx, .022, h - .012, t(0, s * (sy / 2 - .011), i * h)); g.box(w, .022, sy, h - .012, t(s * (sx / 2 - .011), 0, i * h))
        for a in (-1, 1):
            for b in (-1, 1): g.box(w, .06, .03, sz + .01, t(a * (sx / 2 - .03), b * (sy / 2 + .008))); g.box(w, .03, .06, sz + .01, t(a * (sx / 2 + .008), b * (sy / 2 - .03)))
        if open_: g.box(wood(*DARK, .8), sx - .03, sy - .03, .02, t(0, 0, sz * .3))
        else:
            n = max(3, int(sx / .13))
            for i in range(n): g.box(w, sx / n - .008, sy, .022, t(-sx / 2 + (i + .5) * sx / n, 0, sz - .02))
        if label: g.txt(ink('#1a120c'), label, min(.13, sx / len(label) * 1.5), t(0, -sy / 2 - .001, sz * .5, 90), .003, 'Elite')
    return f
def barrel(r, h):
    def f(g):
        w = wood('#3a2415', '#7d5430', .6); p = spline([(r * .82, 0), (r, h * .5), (r * .82, h)], 8); g.lathe(w, p + [(r * .76, h), (r * .76, h - .03), (0, h - .03)], None, 40)
        for z in (.06, .3, .7, .94): q = r * (.82 + .18 * (1 - (2 * z - 1) ** 2)); g.lathe(iron(), [(q + .004, z * h - .02), (q + .01, z * h), (q + .004, z * h + .02)], None, 40)
    return f
def table(sx, sy, h, m=OAK, leg=.08, drawers=0, th=.06):
    w = wood(*m)
    def f(g):
        n = max(3, int(sy / .16))
        for i in range(n): g.box(w, sx, sy / n - .004, th, t(0, -sy / 2 + (i + .5) * sy / n, h - th))
        for a in (-1, 1):
            for b in (-1, 1): g.box(w, leg, leg, h - th, t(a * (sx / 2 - leg * .8), b * (sy / 2 - leg * .8)))
        g.box(w, sx - .12, .03, .13, t(0, -sy / 2 + .06, h - th - .13)); g.box(w, sx - .12, sy - .15, .03, t(0, 0, .16))
        for i in range(drawers): x = -sx / 2 + (i + .5) * sx / drawers; g.box(w, sx / drawers - .1, .02, .1, t(x, -sy / 2 + .045, h - th - .115)); g.sph(brass(), .018, t(x, -sy / 2 + .025, h - th - .065), n=12)
    return f
def shelf(sx, sy, hs, H, m=OAK, back=True):
    w = wood(*m)
    def f(g):
        for z in hs: g.box(w, sx, sy, .03, t(0, 0, z - .03))
        for a in (-1, 1): g.box(w, .035, sy, H, t(a * sx / 2))
        if back: g.box(wood(*DARK, .7), sx, .02, H, t(0, sy / 2))
    return f
def stool(g, h=.55):
    w = wood(*OAK); g.lathe(w, [(0, h - .04), (.18, h - .04), (.19, h - .02), (.18, h), (0, h)])
    for a in range(3): c, s = math.cos(a * 2.094), math.sin(a * 2.094); g.tube(w, [(.11 * c, .11 * s, h - .03), (.2 * c, .2 * s, 0)], .02)
    g.tor(w, .15, .012, t(0, 0, .2))
def marker(k):
    def f(g):
        y = plain('#d9a01e', .4, .3); g.add(y, [(-.075, -.06, 0), (.075, -.06, 0), (.075, .06, 0), (-.075, .06, 0), (-.06, 0, .2), (.06, 0, .2)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]); g.txt(ink(), str(k), .13, t(0, -.036, .083, 73.3), .004, 'AlegreyaB')
    return f
def tape(a, b, sag=.06, w=.085, text='MERROW HARBOUR POLICE   DO NOT CROSS'):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; ang = math.degrees(math.atan2(d[1], d[0]))
    P = lambda u: a + (b - a) * u - np.array([0, 0, sag * 4 * u * (1 - u)])
    def f(g):
        g.sheet(plain('#dba41f', .35, .3), lambda u, v: tuple(P(u) + np.array([0, .015 * math.sin(u * 23) * (v - .5), (v - .5) * w])), 60, 4)
        n = max(1, round(L / 1.75)); q = G(); 
        for i in range(n): q.txt(ink(), text, w * .72, t(L * (i + .5) / n, 0, 0), .001, 'AlegreyaB')
        off = np.array([d[1], -d[0], 0]) * .004
        if (off @ np.array([0, -1, 0])) < 0: off = -off
        v = q.verts(); g.add(ink(), [P(x / L) + off + np.array([0, .015 * math.sin(x / L * 23) * (y / w), y]) for x, y, z in v], q.F)
    return f
def chalk_body(g):
    c = plain('#ded8c8', .95)
    P = [(-.08, .78), (.06, .8), (.12, .68), (.08, .57), (.24, .5), (.5, .62), (.72, .5), (.76, .4), (.55, .46), (.3, .3), (.24, .0), (.3, -.35), (.24, -.75), (.34, -.86), (.12, -.86), (.08, -.4), (.0, -.12), (-.16, -.42), (-.42, -.66), (-.5, -.58), (-.36, -.34), (-.22, -.05), (-.24, .28), (-.46, .1), (-.4, -.14), (-.5, -.16), (-.6, .12), (-.36, .46), (-.12, .56), (-.15, .68)]
    S = spline(P, 6, True); g.tube(c, [(x + ru(-.004, .004), y + ru(-.004, .004), .002) for x, y in S], [ru(.012, .021) for _ in S], closed=True, n=6, flat=.25)
def shards(n, R, col='#6fb3a6'):
    def f(g):
        q = cglass(col, .6)
        for i in range(n):
            a, d, s = ru(0, 6.28), R * ru(0, 1) ** .7, ru(.02, .075); k = R0.randint(3, 5); g.pri(q, [(s * ru(.5, 1) * math.cos(j / k * 6.283), s * ru(.4, 1) * math.sin(j / k * 6.283)) for j in range(k)], .007, t(d * math.cos(a), d * math.sin(a), .003, ru(-14, 14), ru(-14, 14), ru(0, 360)))
    return f
def vase(kind, col, s=1):
    P = {0: [(.05, 0), (.09, .04), (.11, .14), (.05, .26), (.035, .32), (.07, .38)], 1: [(.05, 0), (.1, .06), (.13, .16), (.1, .24), (.12, .27)], 2: [(.06, 0), (.03, .03), (.02, .12), (.07, .2), (.08, .3)], 3: [(.04, 0), (.05, .1), (.03, .24), (.045, .44)]}[kind]
    def f(g): o = spline(P, 5); g.lathe(cglass(col, .55), [(x * s, z * s) for x, z in o] + [((x - .008) * s, z * s + .008 * s) for x, z in reversed(o)][:-1] + [(0, .012 * s)], None, 28)
    return f
def jar(col, h=.16, r=.055):
    def f(g): g.lathe(plain(col, .9), [(0, .004), (r * .92, .004), (r * .92, h * .72), (0, h * .76)]); g.lathe(tint('#cfe4de', .22), [(r, 0), (r, h * .85), (r * .8, h * .95), (r * .8, h)]); g.cyl(plain('#8d6238', .8), r * .78, .03, t(0, 0, h - .012)); g.box(paper(), r * 1.2, .002, h * .3, t(0, -r - .001, h * .25))
    return f
def books(n, up=True, s=1, L=None):
    cols = ['#5a1f1a', '#1f4442', '#4a3a1c', '#2b2f45', '#6b4a2a', '#33261f', '#4a5a4a']
    def f(g):
        x = 0; z = 0
        for i in range(n):
            th, h, d = ru(.03, .06) * s, ru(.2, .28) * s, ru(.15, .19) * s; c = cloth(R0.choice(cols)); p = paper('#d9caa4')
            if up:
                T = t(x + th / 2, 0, 0, 0, 0 if R0.random() < .85 else ru(3, 8)); g.box(c, th, d, h, T); g.box(p, th * .8, d * .96, .004, T @ t(0, .004, h)); g.box(brass(), th * 1.01, .003, .008, T @ t(0, -d / 2, h * .78)); g.box(brass(), th * 1.01, .003, .008, T @ t(0, -d / 2, h * .2)); x += th + .004
            else: T = t(ru(-.02, .02), ru(-.02, .02), z, 0, 0, ru(-14, 14)); g.box(c, h, d, th, T); g.box(p, h * .97, d * .98, th * .7, T @ t(.006, -.006, th * .15)); z += th + .001
    f.top = 0; return f
def papers(n, R, s=1):
    def f(g):
        for i in range(n):
            T = t(ru(-R, R), ru(-R, R), .002 + i * .0025, 0, 0, ru(0, 360)); c = ru(.004, .02); g.sheet(paper(R0.choice(['#e6d9b8', '#ddd0ae', '#cfc5a8'])), lambda u, v, c=c: ((u - .5) * .2 * s, (v - .5) * .28 * s, c * (2 * u - 1) ** 2 * v), 6, 6, T)
            for j in range(6): g.box(ink('#4a4438'), (.14 - .03 * (j % 3)) * s, .005 * s, .0008, T @ t(0, (.09 - j * .03) * s, .001 + c * .25))
    return f
def pendant(z, L, on=5):
    def f(g): g.cyl(iron(), .008, L, t(0, 0, z + .22)); g.lathe(paint('#1e4a47', '#7a6a50', .36), [(.04, z + .24), (.06, z + .2), (.24, z + .04), (.25, z), (.24, z + .01), (.05, z + .17)], None, 36); g.sph(glow('#ffd08a', on), .055, t(0, 0, z + .08))
    return f
def window(w, h, nx=2, ny=3, m=DARK, night='#1f5a7c', pw=.8):
    def f(g):
        W = wood(*m); g.box(glow(night, pw), w, .01, h, t(0, .05)); g.box(tint('#a8c8d0', .18), w, .006, h, t(0, .012))
        for i in range(nx + 1): g.box(W, .045, .06, h, t(-w / 2 + i * w / nx))
        for j in range(ny + 1): g.box(W, w + .045, .06, .045, t(0, 0, j * h / ny - .022))
        g.box(W, w + .22, .16, .05, t(0, -.04, -.07)); g.box(W, .09, .09, h + .1, t(-w / 2 - .06, 0, -.03)); g.box(W, .09, .09, h + .1, t(w / 2 + .06, 0, -.03)); g.box(W, w + .26, .1, .1, t(0, 0, h + .02))
        dr = tint('#dcecf0', .55)
        for i in range(140): x, z = ru(-w / 2, w / 2), ru(.02, h); g.sph(dr, ru(.004, .009), t(x, .005, z), (1, .4, ru(1, 3)), 6)
    return f
def net(sx, sz, n=16, droop=.2, m=None):
    m = m or plain('#6e6146', .95)
    def f(g):
        P = lambda u, v: (sx * (u - .5) * (1 - .15 * v), -.05 * math.sin(u * 14 + 3 * v) * v - .02, -sz * v * (1 + .1 * math.sin(u * 7)) - droop * 4 * u * (1 - u) * (1 - .3 * v))
        k = int(n * sz / sx)
        for i in range(-k, n + 1):
            for s in (1, -1):
                pts = []
                for j in range(k * 2 + 1):
                    v = j / (2 * k); u = (i + j / 2) / n
                    if s < 0: u = 1 - u
                    if 0 <= u <= 1: pts.append(P(u, v))
                if len(pts) > 2: g.tube(m, pts, .0045, n=4)
        g.tube(m, [P(i / 30, 0) for i in range(31)], .013, n=6)
    return f
def float_(r, col):
    def f(g): g.sph(cglass(col, .5), r); [g.tor(plain('#7d6238', .95), r * 1.01, .007, t(rx=a, rz=b), n=28) for a, b in ((0, 0), (90, 0), (90, 60), (90, 120))]; g.sph(cglass(col, .6), r * .2, t(0, 0, r))
    return f
def frame(w, h, kind):
    def f(g):
        b = metal('#a8823c', .35, '#4b3417', .6)
        for s in (-1, 1): g.box(b, w + .1, .06, .035, t(0, s * h / 2)); g.box(b, .06, h + .1, .035, t(s * w / 2))
        if kind == 'sea': g.box(plain('#24505a', .5), w, h * .5, .01, t(0, -h * .25)); g.box(plain('#8a9a8c', .5), w, h * .5, .01, t(0, h * .25)); g.pri(plain('#2c1a12'), [(-.09, -.02), (.09, -.02), (.06, -.05), (-.06, -.05)], .013); g.pri(plain('#d9cba8'), [(-.06, 0), (.05, 0), (0, .14)], .013)
        elif kind == 'man': g.box(plain('#2b211a', .5), w, h, .01); g.sph(plain('#a87a5a', .6), .06, t(0, .05, .008), (1, 1.25, .15)); g.pri(plain('#152a2e', .6), spline([(-.12, -h / 2), (-.1, -.05), (0, -.02), (.1, -.05), (.12, -h / 2)], 4), .013); g.sph(plain('#6a5a4a'), .063, t(0, .09, .006), (1, .8, .15))
        else: g.box(paper('#cdbf98'), w, h, .01); [g.tube(ink('#3a4a4a'), spline([(ru(-w / 2, w / 2) * .9, ru(-h / 2, h / 2) * .9, .011) for _ in range(5)], 6), .003, n=4) for _ in range(5)]
    return f
def notice(lines, w=.34, h=.44, col='#e2d3a8'):
    def f(g):
        g.box(paper(col), w, h, .004)
        for i, (s, sz) in enumerate(lines): g.txt(ink('#5a1a16' if i == 0 else '#1c1712'), s, sz, t(0, h / 2 - .07 - i * (h - .1) / len(lines), .004), .002, 'Elite')
        for a in (-1, 1): g.sph(brass(), .009, t(a * (w / 2 - .02), h / 2 - .02, .006), n=8)
    return f
def beam(L, m=DARK, s=.16): return lambda g: g.box(wood(*m, .6), L, s, s)
def wallT(side, c, u, z): return dict(x=u, y=c, z=z, rx=90) if side == 'b' else dict(x=c, y=u, z=z, rx=90, rz=90) if side == 'l' else dict(x=c, y=u, z=z, rx=90, rz=-90)
def nomask(R, o): o['nomask'] = 1; return o

def tin(g): c = R0.choice(['#5a4a2c', '#3c5a55', '#6b2f24', '#4a4f52']); r, h = ru(.05, .08), ru(.09, .17); g.lathe(paint(c, '#6a5a48', .42), [(r, 0), (r, h)]); g.lathe(iron(), [(r + .004, h - .01), (r + .004, h + .008), (0, h + .008)]); g.lathe(paper(), [(r + .001, h * .25), (r + .001, h * .7)])
def sbox(g): a, b, c = ru(.16, .28), ru(.12, .2), ru(.08, .17); w = R0.choice([wood(*OAK), wood(*PINE), paper('#8a6a44'), wood(*DARK)]); g.box(w, a, b, c); g.box(w, a + .012, b + .012, .03, t(0, 0, c)); g.box(paper(), a * .5, .002, c * .4, t(0, -b / 2 - .001, c * .25))
def rag(col):
    p, q = ru(0, 6), ru(0, 6); S = ru(.24, .34); return lambda g: g.sheet(cloth(col), lambda u, v: (S * (u - .5 + .05 * math.sin(7 * v + p)), S * (v - .5 + .06 * math.sin(6 * u + q)), (.05 + .025 * math.sin(9 * u + p) + .025 * math.sin(10 * v + q)) * (1 - (2 * max(abs(u - .5), abs(v - .5))) ** 4)), 28, 28)
def rods(g): [g.tube(cglass(R0.choice(['#3f8f86', '#c98a2c', '#5b8fb0', '#a84a3a']), .6), [(ru(-.04, .04), -.2, .012 + .012 * (i % 3)), (ru(-.05, .05), .2, .012 + .012 * (i % 3))], .009, n=8) for i in range(7)]
def blockp(g): [g.box(wood(*R0.choice([PINE, GREY, OAK]), .7), ru(.2, .36), ru(.05, .09), .035, t(ru(-.03, .03), ru(-.05, .05), i * .036, rz=ru(-30, 30))) for i in range(3)]
def basket(g): w = plain('#8a6538', .9); [g.tor(w, .1 + .045 * math.sin(i / 9 * 1.5), .012, t(0, 0, .012 + i * .018), n=28) for i in range(10)]; [g.tube(w, [(.1 * math.cos(a), .1 * math.sin(a), 0), (.145 * math.cos(a), .145 * math.sin(a), .18)], .008, n=5) for a in [i * .449 for i in range(14)]]; g.cyl(cloth('#6a5a40'), .125, .13)
KIT = dict(tin=tin, box=sbox, rods=rods, wood=blockp, basket=basket, rag1=lambda g: rag('#4a4436')(g), rag2=lambda g: rag('#5e2f26')(g), rag3=lambda g: rag('#2a4644')(g), books=lambda g: books(R0.randint(2, 4), False, ru(.9, 1.15))(g), booksup=lambda g: books(R0.randint(3, 6))(g), jar=lambda g: jar(R0.choice(['#2a5fa8', '#2f7a52', '#c9861f', '#8a2f28', '#6b5a48', '#d8cdb0']), ru(.13, .2), ru(.045, .065))(g), vase=lambda g: vase(R0.randint(0, 3), R0.choice(['#3f8f86', '#c98a2c', '#5b8fb0', '#a84a3a', '#4f7a4a']), ru(.65, .95))(g), float=lambda g: float_(ru(.07, .1), R0.choice(['#3f8f86', '#c98a2c', '#5b8fb0', '#5f8a4a']))(g), papers=lambda g: papers(3, .05, .9)(g), brick=lambda g: g.box(brick(), .2, .1, .065))
def fillers(R, kinds, n, seed, scale=1.0):
    '''fixed clutter: gives the scene its mess and partly hides things behind it'''
    from shapely.geometry import MultiPoint, box as bx
    global R0; R0 = random.Random(seed); fl = [q for q in R.surf if q['k'] == 'flat']; polys = {id(q): [bx(a, c, b, e) for a, b, c, e in q['blocks']] for q in fl}; done = 0
    for _ in range(n * 25):
        if done >= n: break
        q = R0.choices(fl, [max(.25, (x['x1'] - x['x0']) * (x['y1'] - x['y0'])) * (1.6 if x['z'] > .1 else 1) for x in fl])[0]; kd = R0.choice(kinds); G_ = G(); KIT[kd](G_); v = G_.verts() * scale; a = math.radians(R0.uniform(0, 360) if kd not in ('booksup', 'box', 'jar') else R0.uniform(-25, 25)); x, y = ru(q['x0'], q['x1']), ru(q['y0'], q['y1'])
        if kd == 'booksup': v[:, 0] -= v[:, 0].mean()
        lo = v[:, 2].min(); p = np.stack([v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a) + x, v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a) + y], 1); f = MultiPoint(p[:: max(1, len(p) // 200)]).convex_hull
        if v[:, 2].max() - lo > q['h'] or f.difference(bx(q['x0'] - .03, q['y0'] - .03, q['x1'] + .03, q['y1'] + .03)).area > 1e-3 or any(f.intersects(b) for b in polys[id(q)]): continue
        used = sum(b.area for b in polys[id(q)]); A = (q['x1'] - q['x0']) * (q['y1'] - q['y0'])
        if used + f.area > .42 * A and q['z'] > .1: continue
        G_.V = [np.column_stack([p, v[:, 2] - lo + q['z']])]; G_.obj('decor', .005); polys[id(q)].append(f); q.setdefault('polys', []).append(f); done += 1

def shell(R, wallm, wallmx, floor, cam=True, zc=3.5, back=True):
    if back: put(lambda g: g.box(wallm, 5, .2, zc), 0, 2.1, bevel=0)
    for s in (-1, 1): put(lambda g: g.box(wallmx, .2, 6, zc), s * 2.2, 0, bevel=0)
    put(floor, 0, 0); put(lambda g: g.box(wood(*DARK, .8), 5, 6, .1), 0, 0, zc, bevel=0)


def hotshop():
    R = Room(); world('#24424c', .28)
    shell(R, brick('#6b3a2a', '#40241b', '#4f4840', 3.4, .7, 1), brick('#5d3428', '#3a2119', '#4f4840', 3.4, .7, 2), planks([stone('#3a3835', '#6b655b', 3), stone('#33312f', '#5f594f', 4), stone('#403c37', '#726a5d', 3)], 9, 6, 5))
    # furnace
    st = stone('#4a423a', '#83766a', 6); dk = plain('#120a07', .9)
    def furnace(g):
        g.box(st, 1.5, .8, .55, t(0, 0)); arch = [(-.75, .0), (-.75, 1.0)] + [(x, y + 1.0) for x, y in circle(.75, 20, 0, 0, 180, 0)] + [(.75, 0)]; inner = [(.3, .12), (.3, .5)] + [(x, y + .5) for x, y in circle(.3, 16, 0, 0, 0, 180)] + [(-.3, .5), (-.3, .12)]
        g.pri(st, arch, .5, t(0, .4, .55, 90)); n = 18
        for i in range(n): a = 180 * (i + .5) / n; g.box(brick(), .13, .1, .17, t(.38 * math.cos(math.radians(a)), -.09, 1.07 + .38 * math.sin(math.radians(a)), 0, 90 - a) @ t(0, 0, -.085))
        T = t(0, -.103, .55, 90); g.pri(glow('#ff7a12', 1.1), list(reversed(inner)), .003, T @ t(0, .02, 0)); g.pri(glow('#ffab3e', 2.6), [(x * .6, y * .75 + .08) for x, y in inner], .003, T @ t(0, 0, .003))
        g.box(iron(), 1.0, .32, .035, t(0, -.25, .6)); g.box(iron(), 1.6, .9, .05, t(0, 0, .53)); g.lathe(iron(), [(.2, 0), (.2, 1.4)], t(0, .1, 2.25), 28)
        for z in (2.4, 2.9): g.tor(iron(), .205, .02, t(0, .1, z))
        for i in range(12): a = 180 * (i + .5) / 12; g.sph(iron(), .025, t(.62 * math.cos(math.radians(a)), -.1, 1.55 + .62 * math.sin(math.radians(a))), n=8)
    put(furnace, -.95, 1.55); R.flat(-1.42, -.48, 1.08, 1.4, .636, .3, .5)
    # shelves with glass
    hs = (.75, 1.25, 1.72, 2.2); put(shelf(1.35, .36, hs, 2.6), 1.12, 1.8)
    for z in hs: R.flat(.5, 1.75, 1.63, 1.96, z, .4, 2.0)
    for i, (x, z, k, c) in enumerate(((.62, .75, 1, '#3f8f86'), (1.62, 1.25, 0, '#c98a2c'), (.6, 1.72, 2, '#5b8fb0'), (1.05, 2.2, 0, '#2f8076'), (1.66, 2.2, 1, '#a84a3a'), (.64, 2.2, 3, '#c98a2c'), (1.7, 1.72, 3, '#3f8f86'))): put(vase(k, c, .95), x, 1.86, z)
    # bench on the right
    put(table(.85, 1.7, .85, OAK), 1.68, .35); R.flat(1.28, 2.05, -.45, 1.15, .85, .6, 2.0); R.flat(1.3, 2.0, -.4, 1.1, .19, .5, 1.0)
    put(lambda g: (g.box(iron(), .3, .22, .16), g.box(iron(), .1, .1, .1, t(0, 0, .16)), g.box(iron(), .12, .34, .08, t(0, 0, .24))), 1.95, .95, .85)
    # left: tool wall, barrel, crates
    put(lambda g: (g.box(wood(*OAK), .03, 1.5, .1), g.box(wood(*OAK), .03, 1.5, .1, t(0, 0, .75))), -2.085, .2, 1.45); R.wall('l', -2.06, -.5, .95, 1.2, 2.6, 1.6)
    put(barrel(.3, .8), -1.75, .55); R.flat(-1.96, -1.54, .34, .76, .77, .6, .7); put(crate(.62, .55, .42, PINE, False, 'WRENLOW'), -1.72, -.3, 0, 0, 0, 7); R.flat(-1.98, -1.46, -.52, -.08, .425, .6, 1.0)
    put(crate(.4, .36, .3, PINE, False), -1.05, .95, 0, 0, 0, -14); R.flat(-1.2, -.9, .82, 1.08, .305, .5, .6)
    # pipes, beams, pendant, blowpipes
    put(beam(4.6), 0, .6, 3.1); put(lambda g: (g.tube(copper(), spline([(-2.1, 1.9, 2.75), (-.3, 1.9, 2.75), (-.1, 1.9, 2.75), (.0, 1.9, 2.6), (.0, 1.9, .9)], 5), .035), [g.tor(brass(), .04, .012, t(x, 1.9, 2.75, 0, 90)) for x in (-1.9, -.5)], g.tor(paint('#a8402a'), .1, .014, t(0, 1.84, 1.55, 90)), g.box(brass(), .2, .015, .015, t(0, 1.84, 1.545)))); R.wall('b', 1.99, .14, .42, .5, 2.4, .9); R.wall('b', 1.14, -1.45, -.4, 1.85, 2.2, .5)
    put(pendant(2.15, .8), .35, .3); put(lambda g: [g.tube(iron(), [(x, 0, 0), (x * 1.06, .18, 1.5)], .011) for x in (-.09, -.02, .06, .13)], -.02, 1.78)
    put(notice([('WARNING', .055), ('HOT GLASS', .05), ('GLOVES ON', .045), ('T. WRENLOW', .03)]), **wallT('l', -2.09, 1.35, 1.9))
    # crime
    put(chalk_body, -.12, -.35, .001, 0, 0, 28, bevel=0); put(stool, .82, -.25, .18, 92, 0, 60); put(shards(46, .45), .62, -.85); put(shards(24, .3, '#c98a2c'), -.75, -.95)
    for k, (x, y, r) in enumerate(((-.62, -.5, 12), (.95, -.72, -18), (.12, .75, 6), (-1.15, .3, 20))): put(marker(k + 1), x, y, 0, 0, 0, r)
    put(tape((-2.1, -.75, .95), (1.75, -1.65, 1.02), .1)); put(tape((1.02, 1.6, 1.0), (2.1, 1.2, 1.12), .03, .07))
    R.flat(-1.35, 1.3, -1.35, 1.0, 0, .9, 3.2, [(-.42, .12, -.62, .12), (.5, 1.1, -.5, 0), (-1.3, -.8, .7, 1.1), (.86, 1.04, -.8, -.64), (-.7, -.54, -.58, -.42), (.04, .2, .67, .83), (-1.24, -1.06, .22, .38)]); R.lean('l', -2.09, 1.0, 1.5, 0, .5); R.lean('b', 1.99, .2, .4, 0, .4)
    light('AREA', (.35, .3, 2.12), 75, '#ffc27a', .45, (.35, .3, 0)); light('AREA', (-.95, .95, 1.0), 70, '#ff7a2c', .6, (-.6, -1.2, .1)); light('AREA', (1.3, -2.6, 3.3), 100, '#8fc4d6', 2.2, (0, .4, .6)); light('AREA', (-1.7, -2.2, 3.0), 45, '#ffd9a8', 1.4, (0, 1.2, 1.3)); light('AREA', (1.1, .9, 2.95), 26, '#ffd09a', .5, (1.1, 1.9, 1.4))
    fillers(R, ['vase', 'vase', 'jar', 'jar', 'tin', 'box', 'rods', 'rag1', 'rag2', 'brick', 'wood', 'basket'], 40, 11); camera((0, -5.2, 2.95), (0, .4, 1.2), 46); return R


def office():
    R = Room(); world('#24424c', .3); pl = plaster('#2f5655', '#1d3a3c')
    shell(R, pl, pl, planks([wood('#3a2012', '#7a4a28', .3), wood('#442616', '#86532e', .3), wood('#351c10', '#6f4224', .3)], 16, 6, 5))
    wn = wood('#2a150c', '#653a20', .35)
    def wains(L):
        def f(g):
            g.box(wn, L, .04, .85); g.box(wn, L, .08, .06, t(0, -.02, .85)); g.box(wn, L, .07, .12, t(0, -.02)); n = int(L / .5)
            for i in range(n): x = -L / 2 + (i + .5) * L / n; g.box(wn, L / n - .14, .03, .5, t(x, -.03, .22))
        return f
    put(wains(4.4), 0, 1.98); put(wains(5), -2.08, 0, 0, 0, 0, 90); put(wains(5), 2.08, 0, 0, 0, 0, -90)
    hs = (.45, .92, 1.38, 1.84, 2.28); put(shelf(1.25, .36, hs, 2.65, DARK), -1.4, 1.76)
    for z in hs: R.flat(-1.98, -.82, 1.6, 1.92, z, .36, 1.8)
    for x, z, n in ((-1.99, .45, 5), (-1.98, 1.38, 4), (-1.25, 1.84, 6), (-1.3, .92, 5), (-1.98, 2.28, 5)): put(books(n), x, 1.8, z)
    put(vase(0, '#3f8f86'), -.92, 1.8, 2.28); put(vase(1, '#c98a2c', .8), -.95, 1.82, 1.38)
    nomask(R, put(window(1.15, 1.35), .35, 1.97, 1.15)); 
    def curt(s): return lambda g: g.sheet(cloth('#6e2a24'), lambda u, v: (s * (u - .5) * (.42 - .12 * math.sin(math.pi * v)), -.05 - .035 * math.sin(u * 28), v * 1.85), 60, 20)
    put(curt(1), -.38, 1.95, .95); put(curt(-1), 1.12, 1.95, .95); put(lambda g: (g.tube(brass(), [(-1.0, 0, 0), (1.0, 0, 0)], .018), [g.sph(brass(), .035, t(s, 0, 0)) for s in (-1, 1)]), .37, 1.88, 2.84); R.flat(-.15, .86, 1.74, 1.9, 1.135, .5, .6)
    # desk
    put(table(1.9, .85, .8, DARK, .1, 3), .75, .75); put(lambda g: (g.box(leather('#1f4a3f'), .8, .5, .008), [g.box(brass(), .82, .012, .011, t(0, s * .25)) for s in (-1, 1)]), .7, .68, .8); R.flat(-.12, 1.62, .4, 1.12, .8, .7, 2.6, [(1.3, 1.6, .85, 1.12), (-.12, .25, .85, 1.12)])
    put(lambda g: (g.lathe(brass(), [(.11, 0), (.12, .02), (.03, .04), (.015, .06), (.015, .34)]), g.pri(plain('#1f6a52', .2, .8), [(-.17, 0), (.17, 0), (.14, .1), (-.14, .1)], .14, t(0, .07, .32, 90))), 1.45, .98, .8); put(books(4, False), .06, .98, .8); 
    # safe
    def safe(g): m = paint('#26302f', '#6a5a48', .36); g.box(m, .62, .55, .75); g.box(m, .52, .03, .62, t(0, -.285, .07)); g.cyl(brass(), .07, .03, t(-.08, -.3, .42, 90)); g.tor(brass(), .09, .012, t(.13, -.33, .42, 90)); [g.box(brass(), .012, .012, .18, t(.13, -.33, .42) @ t(ry=60 * i) @ t(0, 0, -.09)) for i in range(3)]; g.cyl(brass(), .02, .05, t(.13, -.3, .42, 90)); g.box(brass(), .16, .01, .05, t(0, -.303, .56))
    put(safe, -1.72, .75, 0, 0, 0, 80); R.flat(-1.97, -1.5, .48, 1.02, .75, .7, 1.0)
    # toppled chair, rug, cabinet
    def rug(g):
        g.box(cloth('#5a2420', 60), 2.1, 1.7, .012); g.box(cloth('#1f4442', 60), 1.86, 1.46, .015); g.box(cloth('#6b3a28', 60), 1.7, 1.3, .017); 
        for i in range(5):
            for j in range(4): g.pri(cloth('#a8843f', 60), star(4, .1, .045, 0), .019, t(-.66 + i * .33, -.48 + j * .32))
        for i in range(60): [g.box(plain('#b5a07a', .9), .008, .06, .005, t(-1.03 + i * .035, s * .87)) for s in (-1, 1)]
    put(rug, -.15, -.5, 0, 0, 0, -6)
    def chair(g):
        w = wood(*DARK, .3); l = leather('#5a2a1a'); g.box(l, .46, .44, .07, t(0, 0, .42)); g.box(w, .5, .48, .04, t(0, 0, .39)); [g.box(w, .045, .045, .4, t(a * .21, b * .2)) for a in (-1, 1) for b in (-1, 1)]; [g.box(w, .045, .045, .55, t(a * .21, .21, .42, -6)) for a in (-1, 1)]; g.box(l, .4, .05, .3, t(0, .235, .62, -6)); [g.sph(brass(), .011, t(-.2 + i * .04, -.225, .46), n=8) for i in range(11)]
    put(chair, -.75, .28, .23, 0, 88, 25); put(table(.75, .4, .62, OAK, .05, 1), 1.72, -.35, 0, 0, 0, -90); R.flat(1.55, 1.9, -.68, -.02, .62, .6, 1.0); R.flat(1.56, 1.88, -.64, -.06, .19, .35, .5)
    put(crate(.5, .42, .34, PINE, False, 'FRAGILE'), -1.68, -.35, 0, 0, 0, 80); R.flat(-1.85, -1.5, -.56, -.14, .345, .7, .7)
    put(frame(.52, .38, 'sea'), **wallT('l', -2.07, .2, 1.95)); put(frame(.36, .48, 'man'), **wallT('r', 2.07, .95, 1.9)); put(frame(.5, .36, 'map'), **wallT('r', 2.07, .1, 1.85)); R.wall('l', -2.09, -.4, 1.4, 1.1, 2.7, .9, [(-.12, .52, 1.7, 2.2)]); R.wall('r', 2.09, -.4, 1.5, 1.1, 2.7, .9, [(.7, 1.2, 1.55, 2.25), (-.2, .4, 1.6, 2.1)]); R.wall('b', 1.99, 1.4, 2.0, 1.1, 2.7, .8)
    put(pendant(2.45, .9), .75, .2); put(shards(30, .32, '#8fc1b5'), -.35, -1.05); put(papers(9, .38), .45, -.45, .02); put(papers(5, .25), -.95, -.85, .01)
    put(lambda g: (g.box(wood(*OAK), .5, .36, .02), [g.box(wood(*OAK), .5, .02, .12, t(0, s * .17)) for s in (-1, 1)], [g.box(wood(*OAK), .02, .36, .12, t(s * .24)) for s in (-1, 1)]), .55, .02, .02, 0, 0, 24); R.flat(.36, .74, -.1, .14, .045, .4, .6)
    for k, (x, y, r) in enumerate(((-.2, -.15, 12), (1.05, -.75, -18), (-1.15, -1.1, 16))): put(marker(k + 5), x, y, .02 if abs(x) < 1 else 0, 0, 0, r)
    put(tape((-1.75, -1.65, 1.02), (2.1, -.75, .95), .1)); R.flat(-1.4, 1.3, -1.35, .25, .02, .9, 2.8, [(-1.1, -.35, -.05, .3), (.25, .85, -.2, .25), (-.3, -.1, -.25, -.05), (.94, 1.16, -.86, -.64)]); R.lean('r', 2.05, .15, .6, 0, .5); R.lean('b', 1.95, 1.72, 2.0, 0, .3); R.flat(-.05, 1.5, .42, 1.08, .19, .4, .7)
    light('AREA', (.75, .2, 2.42), 80, '#ffc27a', .45, (.75, .3, 0)); light('POINT', (1.45, .9, 1.08), 8, '#ffcf8a', .05); light('AREA', (.35, 1.75, 1.9), 40, '#7fc0dc', 1.0, (0, -1, .2)); light('AREA', (-1.5, -2.6, 3.3), 95, '#9fcad6', 2.0, (0, .4, .7)); light('AREA', (1.6, -2.4, 2.9), 55, '#ffd2a0', 1.4, (-.6, 1.0, 1.2)); light('AREA', (-1.35, .9, 3.0), 28, '#ffd09a', .5, (-1.4, 1.9, 1.3))
    fillers(R, ['booksup', 'booksup', 'books', 'box', 'box', 'papers', 'vase', 'tin', 'rag3', 'basket', 'jar'], 42, 12); camera((0, -5.2, 2.95), (0, .4, 1.2), 46); return R


def boathouse():
    R = Room(); world('#2c5464', .4); gw = [wood(*GREY, .7), wood('#2b2824', '#5d554a', .7), wood('#3a342c', '#7a6d5a', .7)]
    put(planks(gw, 22, 6, 5), 0, 0)
    for s in (-1, 1): put(planks(gw, 18, 3.6, 6), s * 2.1, 0, 1.75, 90, 0, 90 * -s)
    put(planks(gw, 7, 3.6, 1.5), -1.45, 2.0, 1.75, 90); put(planks(gw, 4, 3.6, .8), 1.8, 2.0, 1.75, 90); put(planks(gw, 10, .9, 2.4), .3, 2.0, 3.0, 90)
    put(lambda g: g.box(wood(*DARK, .8), 5, 6, .1), 0, 0, 3.5, bevel=0)
    # opening to the sea at blue hour
    def sea(g):
        [g.box(glow('#%02x%02x%02x' % tuple(int(a + (b - a) * (i / 47) ** .6) for a, b in zip((214, 150, 104), (62, 104, 128))), .5), 9, .01, .045, t(0, 7, .55 + i * .04)) for i in range(48)]; g.box(glow('#3e6880', .5), 9, .01, 3, t(0, 7.01, 2.4)); g.sheet(plain('#1c4350', .12, .6), lambda u, v: ((u - .5) * 9, v * 7 - .1, -.25 + .008 * math.sin(u * 60 + v * 25) + .006 * math.sin(v * 90 + 5 * math.sin(u * 20))), 90, 90); g.pri(plain('#16282c', .9), spline([(-1.3, 0), (-.6, .35), (-.2, .3), (.3, .55), (.9, .2), (1.5, 0)], 6), .02, t(.7, 6.7, .5, 90)); g.lathe(plain('#54605c', .8), [(.09, 1.0), (.06, 1.75), (.085, 1.77), (.085, 1.8), (.05, 1.82), (.05, 1.95), (0, 2.05)], t(1.0, 6.6), 16)
    nomask(R, put(sea, 0, 2.2, bevel=0)); put(beam(2.5), .35, 1.96, 2.5); put(beam(4.6), 0, .5, 3.1); [put(lambda g: g.box(wood(*DARK), .16, .16, 3.4), x, 1.96) for x in (-.72, 1.42)]
    # rowing boat on trestles
    def boat(g):
        m = paint('#2c5f63', '#8a6a44', .42, .35); w = wood(*PINE); L = 2.3; f = lambda s: lambda u, v: ((u - .5) * L * (1 + .06 * v), s * .36 * (math.sin(math.pi * (u * .92 + .04))) ** .55 * (.35 + .65 * v ** .6), .05 + .42 * v + .16 * (2 * u - 1) ** 4)
        for s in (-1, 1): g.sheet(m, f(s), 40, 10, None, .02); g.tube(w, [f(s)(u / 30, 1) for u in range(31)], .02)
        g.sheet(m, lambda u, v: (f(1)(u, 0)[0], (v - .5) * 2 * abs(f(1)(u, 0)[1]), f(1)(u, 0)[2]), 30, 4)
        for x in (-.6, .05, .65): g.box(w, .2, .62, .03, t(x, 0, .33))
        g.box(w, 1.6, .4, .02, t(0, 0, .1)); g.txt(plain('#e2d3ab'), 'MERROW GULL', .1, t(-.45, -.345, .33, 78), .004)
    put(boat, .95, .75, .38, 0, 0, 8); [put(lambda g: (g.box(wood(*PINE), .08, .8, .08, t(0, 0, .32)), [g.box(wood(*PINE), .06, .06, .36, t(0, s * .3, 0, s * 12)) for s in (-1, 1)]), x, .75, .0, 0, 0, 8) for x in (.25, 1.6)]
    for x in (.36, 1.0, 1.6): R.flat(x - .09, x + .09, .5, .98, .755 + (x - 1) * .0, .5, .5)
    R.flat(.2, 1.75, .45, 1.05, 0, .32, .6)
    # crates, barrel, shelves
    put(crate(.75, .6, .5, PINE, False, 'WRENLOW GLASS'), -1.62, 1.1, 0, 0, 0, 5); R.flat(-1.93, -1.32, .85, 1.36, .505, .8, .8, [(-1.95, -1.42, 1.0, 1.4)]); put(crate(.5, .42, .36, PINE, False, 'FRAGILE'), -1.72, 1.2, .5, 0, 0, -8); R.flat(-1.92, -1.52, 1.03, 1.36, .865, .7, .7); put(barrel(.3, .82), -1.72, .25); R.flat(-1.93, -1.51, .04, .46, .79, .7, .8)
    put(crate(.55, .5, .32, GREY, False), -1.62, -.5); R.flat(-1.86, -1.38, -.72, -.28, .325, .7, 1.0); put(crate(.6, .5, .4, PINE, False, 'TARROW'), 1.62, -.45, 0, 0, 0, -10); R.flat(1.36, 1.86, -.66, -.24, .405, .7, 1.0)
    for z in (1.5, 1.98): put(lambda g: (g.box(wood(*GREY), 1.15, .26, .03), [g.box(iron(), .02, .24, .02, t(s * .45, 0, -.02)) for s in (-1, 1)], [g.box(iron(), .02, .02, .2, t(s * .45, .12, -.2)) for s in (-1, 1)]), -1.44, 1.84, z - .03); R.flat(-1.98, -.9, 1.74, 1.94, z, .42, 1.1)
    for z in (1.35, 1.85): put(lambda g: g.box(wood(*GREY), .26, 1.2, .03), 1.93, .55, z - .03); R.flat(1.82, 2.03, 0, 1.12, z, .42, 1.1)
    R.wall('l', -2.06, -.5, 1.5, 1.1, 2.75, 1.4); R.wall('r', 2.06, -.6, 1.2, 2.3, 2.85, .5); R.wall('b', 1.96, -1.95, -.9, 2.3, 2.95, 1.3); R.wall('b', 1.96, -1.2, -.85, .6, 1.4, .7); R.flat(-.55, 1.25, 1.55, 1.85, 0, .6, .7)
    put(net(1.6, .85, 18, .18), .3, 1.86, 2.78, bevel=0); 
    for x, y, z, r, c in ((-.35, 1.8, 2.45, .11, '#3f8f86'), (.55, 1.8, 2.28, .13, '#6fae6a'), (.95, 1.82, 2.5, .09, '#c98a2c'), (-1.2, .55, .12, .12, '#3f8f86'), (1.35, -.05, .1, .1, '#5b8fb0')): put(float_(r, c), x, y, z, 20, 14)
    put(pendant(2.3, .9), -.35, .35); put(notice([('NOTICE', .055), ('NO LANDING', .045), ('AFTER DARK', .045), ('HARBOUR OFFICE', .028)]), **wallT('b', 1.955, 1.76, 1.75)); put(lambda g: g.tube(plain('#6e6146', .95), spline([(ru(-.35, .35), ru(-.25, .25), ru(.01, .08)) for _ in range(50)], 5), .008, n=5), .25, .25)
    put(stool, -.62, -.1, .18, 92, 0, -50); put(shards(34, .4, '#c98a2c'), -.3, -.95); put(shards(20, .25), .75, -.35); put(lambda g: g.tube(plain('#ded8c8', .95), [(x * 1.25, y * .8, .002) for x, y in circle(.3, 40)], .013, closed=True, n=6, flat=.25), .35, -.75, bevel=0)
    for k, (x, y, r) in enumerate(((.05, -.45, 12), (.95, -.75, -16), (-.95, -.6, 14))): put(marker(k + 8), x, y, 0, 0, 0, r)
    put(tape((-2.05, -.85, 1.0), (1.75, -1.65, 1.02), .1)); put(tape((-.66, 1.86, 1.05), (1.36, 1.86, .9), .05, .08)); R.flat(-1.3, 1.3, -1.35, .35, 0, .9, 3.0, [(-.95, -.35, -.35, .2), (-.03, .13, -.53, -.37), (.86, 1.04, -.83, -.67), (-1.03, -.87, -.68, -.52), (.05, .5, .1, .4), (1.2, 1.5, -.2, .1)]); R.lean('l', -2.08, .5, .85, 0, .5); R.lean('b', 1.96, -1.2, -.85, 0, .6)
    light('AREA', (-.35, .3, 2.26), 85, '#ffc27a', .45, (-.35, .2, 0)); light('AREA', (.35, 3.2, 2.2), 130, '#7fc0dc', 2.0, (0, 0, .3)); light('AREA', (1.5, -2.6, 3.3), 95, '#8fc4d6', 2.0, (0, .4, .7)); light('AREA', (-1.6, -2.4, 2.9), 50, '#ffd2a0', 1.4, (.3, 1.2, 1.2)); light('AREA', (-1.4, .9, 2.95), 22, '#ffd09a', .5, (-1.6, 1.9, 1.4))
    fillers(R, ['float', 'float', 'tin', 'box', 'wood', 'wood', 'basket', 'rag1', 'rag3', 'jar', 'vase'], 40, 13); camera((0, -5.2, 2.95), (0, .4, 1.2), 46); return R


def cam_close(): camera((0, -2.75, 3.0), (0, .12, .12), 46)
def tray(sx, sy, h, m): return lambda g: (g.box(m, sx, sy, .015), [g.box(m, sx, .02, h, t(0, s * sy / 2)) for s in (-1, 1)], [g.box(m, .02, sy, h, t(s * sx / 2)) for s in (-1, 1)])

def bench():
    R = Room(); world('#24424c', .3); W = [wood('#3a2415', '#8a5c36', .5), wood('#45291a', '#96653c', .5), wood('#301c11', '#7a4f2e', .5)]
    put(planks(W, 9, 3.4, 3.4, .1), 0, 0, 0, 0, 0, 90); put(planks([wood(*DARK, .6)], 5, 3.6, 1.6, .06), 0, 1.7, .8, 90, 0, 0)
    put(lambda g: g.box(brick('#6b3a2a', '#40241b', '#4f4840', 5, .7, 1), 4, .1, 3), 0, 1.78, -1, bevel=0); put(lambda g: g.box(W[0], 3.6, .3, .1), 0, 1.75, -.06)
    put(shelf(2.6, .32, (.42, .84), .95, OAK, False), 0, 1.5); R.flat(-1.2, 1.2, 1.36, 1.62, .42, .38, 1.3); R.flat(-1.2, 1.2, 1.36, 1.62, .84, .4, .8); R.flat(-1.2, 1.2, 1.36, 1.6, 0, .36, .9)
    put(lambda g: g.box(steel(), .75, .6, .045), .1, .25); R.flat(-.24, .44, -.02, .52, .045, .6, 1.2)
    put(tray(.62, .5, .1, iron()), -.75, .72, 0, 0, 0, 4); put(lambda g: g.sheet(plain('#b89a68', .95), lambda u, v: ((u - .5) * .58, (v - .5) * .46, .05 + .015 * math.sin(u * 11) * math.sin(v * 9)), 20, 20), -.75, .72, 0, 0, 0, 4); R.flat(-1.0, -.5, .52, .92, .066, .6, .8)
    put(crate(.62, .46, .24, PINE, False, 'CULLET'), .82, .95, 0, 0, 0, -5); R.flat(.56, 1.08, .76, 1.14, .245, .6, 1.0); put(books(3, False, 1.5), -.9, 0, 0, 0, 0, 12); 
    put(crate(.5, .4, .16, OAK, False), .92, -.35, 0, 0, 0, 8); R.flat(.72, 1.12, -.5, -.2, .165, .6, .9)
    for i, c in enumerate(('#2a5fa8', '#2f7a52', '#c9861f', '#8a2f28', '#d8cdb0')): put(jar(c, .2, .07), -1.1 + i * .17, 1.12 + .02 * (i % 2)); 
    put(lambda g: (g.lathe(iron(), [(0, 0), (.13, 0), (.15, .03), (.05, .06), (.05, .12)]), g.sph(brass(), .05, t(0, 0, .14)), g.lathe(brass(), [(.03, .14), (.025, .3), (.035, .31), (.035, .34)]), g.lathe(glow('#5aa8ff', 5), [(0, .34), (.022, .37), (0, .5)], None, 12)), .42, .92)
    put(shards(60, .5), -.2, -.55); put(shards(30, .3, '#2a5fa8'), .5, -.75); put(vase(1, '#3f8f86', 1.3), -.35, 1.02, .15, 78, 0, 40); put(papers(4, .15, 1.4), -.75, -.55); [put(lambda g: g.tube(iron(), [(0, -.8, .02), (0, .8, .02)], .014), x, y, .002, 0, 0, r) for x, y, r in ((.55, .1, 24), (-.45, -.15, -62))]
    put(lambda g: g.tube(plain('#ded8c8', .95), [(x * 1.2, y, .002) for x, y in circle(.27, 40)], .012, closed=True, n=6, flat=.25), .22, -.55, bevel=0)
    for k, (x, y, r) in enumerate(((-.5, .3, 14), (.72, .42, -18), (.0, -.95, 8))): put(marker(k + 11), x, y, 0, 0, 0, r)
    put(tape((-1.45, -.5, .3), (1.0, -2.05, .34), .05, .09)); R.flat(-1.08, 1.08, -1.2, 1.25, 0, .8, 5.0, [(-.3, .5, -.08, .58), (-1.1, -.4, .4, 1.25), (.48, 1.16, .7, 1.2), (-1.15, -.65, -.18, .18), (.66, 1.2, -.58, -.12), (.28, .56, .8, 1.06), (-.58, -.42, .22, .38), (.64, .8, .34, .5), (-.08, .08, -1.03, -.87)]); R.flat(-1.05, -.76, -.1, .1, .21, .5, .5)
    light('AREA', (-.9, .3, 2.6), 60, '#ffc27a', .5, (0, 0, 0)); light('AREA', (1.9, -.9, 2.4), 55, '#86bfd6', 1.0, (0, .2, 0)); light('AREA', (0, -2.4, 3.2), 22, '#ffe0bd', 1.4, (0, .6, .2)); light('AREA', (1.8, 1.0, 1.0), 14, '#ff8a3c', .5, (0, .8, .2)); fillers(R, ['jar', 'jar', 'vase', 'rods', 'rods', 'tin', 'box', 'rag1', 'rag2', 'brick', 'wood', 'books'], 34, 14, 1.05); cam_close(); return R


def desk():
    R = Room(); world('#24424c', .3); d = wood('#2c150b', '#6e3c20', .28); d2 = wood('#371c0f', '#80492a', .3)
    put(planks([d, d2], 5, 3.4, 3.4, .1), 0, 0, 0, 0, 0, 90); put(lambda g: g.box(plaster('#2f5655', '#1d3a3c'), 4, .1, 2), 0, 1.78, 0, bevel=0)
    put(lambda g: (g.box(leather('#1f4a3f'), 1.5, 1.05, .012), [g.box(metal('#a8823c', .35), 1.52, .02, .016, t(0, s * .52)) for s in (-1, 1)], [g.box(metal('#a8823c', .35), .02, 1.05, .016, t(s * .75)) for s in (-1, 1)]), -.05, -.1)
    def pig(g):
        g.box(d, 2.5, .36, .04, t(0, 0, .4)); g.box(d, 2.5, .36, .04, t(0, 0, .8)); g.box(wood(*DARK), 2.5, .02, .84, t(0, .18)); [g.box(d2, .035, .36, .82, t(-1.23 + i * .492)) for i in range(6)]
    put(pig, 0, 1.45); [(R.flat(-1.2 + i * .492, -.78 + i * .492, 1.3, 1.6, .0, .36, .32), R.flat(-1.2 + i * .492, -.78 + i * .492, 1.3, 1.6, .44, .34, .32)) for i in range(5)]; R.flat(-1.2, 1.2, 1.3, 1.6, .84, .4, 1.0)
    put(books(4, True, .95), -1.18, 1.46, .44); put(books(5, True, .95), .3, 1.48, 0); put(papers(5, .05, .8), .55, 1.45, .44)
    def drawer(g): g.box(d2, .8, .55, .02); [g.box(d2, .8, .025, .16, t(0, s * .27)) for s in (-1, 1)]; [g.box(d2, .025, .55, .16, t(s * .39)) for s in (-1, 1)]; g.box(d2, .02, .52, .13); g.tor(brass(), .05, .012, t(0, -.3, .08, 60), 180, 360)
    put(drawer, -.62, -.98, 0, 0, 0, 9); R.flat(-.95, -.68, -1.15, -.78, .025, .6, .6); R.flat(-.56, -.3, -1.12, -.74, .025, .6, .6)
    put(books(4, False, 1.6), .95, .62, 0, 0, 0, -12); R.flat(.78, 1.12, .5, .74, .29, .6, .5, ); put(books(2, False, 1.7), -.95, .7, 0, 0, 0, 16); R.flat(-1.12, -.78, .58, .82, .165, .6, .6)
    put(crate(.52, .42, .17, OAK, False), .88, -.55, 0, 0, 0, -9); R.flat(.68, 1.08, -.7, -.4, .175, .6, .9)
    put(lambda g: (g.lathe(brass(), [(.15, 0), (.16, .03), (.04, .06), (.02, .08), (.02, .5)]), g.pri(plain('#1f6a52', .2, .8), [(-.27, 0), (.27, 0), (.22, .15), (-.22, .15)], .2, t(0, .1, .48, 90))), -.45, 1.02)
    put(papers(8, .3, 1.5), .3, -.65); put(papers(5, .2, 1.5), -.5, .3, .014); put(papers(3, .08, 1.5), .35, .3, .014); put(shards(40, .4, '#c98a2c'), .35, .72); put(shards(22, .25), -.1, -.95); put(lambda g: g.sheet(plain('#0f1c33', .15, .5), lambda u, v: (.2 * v * math.cos(6.283 * u) * (1 + .3 * math.sin(6.283 * u * 3)), .15 * v * math.sin(6.283 * u) * (1 + .3 * math.cos(6.283 * u * 2)), .002), 40, 3), .05, .05, .013, bevel=0)
    for k, (x, y, r) in enumerate(((-.2, .62, 12), (.62, .12, -18), (-.02, -1.12, 8))): put(marker(k + 14), x, y, .014 if k == 1 else 0, 0, 0, r)
    put(tape((-.73, -2.0, .34), (1.35, -.75, .3), .05, .09)); R.flat(-1.08, 1.08, -1.2, 1.2, .014, .8, 5.0, [(-1.05, -.18, -1.3, -.65), (.72, 1.2, .4, .85), (-1.2, -.7, .48, .92), (.6, 1.18, -.8, -.3), (-.65, -.25, .85, 1.2), (-.28, -.12, .54, .7), (.54, .7, .04, .2), (-.1, .06, -1.2, -1.04)])
    light('AREA', (-.45, .75, .95), 14, '#ffcf8a', .35, (-.3, 0, 0)); light('AREA', (.9, .3, 2.6), 50, '#ffc27a', .5, (0, 0, 0)); light('AREA', (-1.9, -.9, 2.4), 52, '#86bfd6', 1.0, (0, .2, 0)); light('AREA', (0, -2.4, 3.2), 22, '#ffe0bd', 1.4, (0, .7, .2)); fillers(R, ['books', 'booksup', 'box', 'papers', 'papers', 'tin', 'jar', 'rag3', 'rag2', 'vase'], 32, 15, 1.0); cam_close(); return R


def skiff():
    R = Room(); world('#2c5464', .4); P = [wood(*GREY, .7), wood('#2b2824', '#5d554a', .7), wood('#3a342c', '#7a6d5a', .7)]; m = paint('#8a3426', '#8a6a44', .42, .35); w = wood('#4a2f1b', '#97693f', .5)
    hw = lambda y: .86 * max(0, 1 - ((y + .3) / 2.05) ** 2 if y > -.3 else 1) ** .5
    ys = [-1.7 + i * .1 for i in range(35)]
    put(lambda g: g.sheet(plain('#17333c', .08, .8), lambda u, v: ((u - .5) * 5, (v - .5) * 6, -.12 + .012 * math.sin(u * 50 + v * 22)), 90, 90), 0, .4, bevel=0)
    for s in (-1, 1):
        prof = lambda u, v, s=s: (s * (hw(-1.7 + 3.4 * u) + .02) * (.72 + .28 * v ** .7), -1.7 + 3.4 * u, .02 + .4 * v); put(lambda g: g.sheet(m, prof, 50, 10, None, .03), bevel=0); put(lambda g: g.tube(w, [prof(i / 40, 1) for i in range(41)], .035))
        def ribs(g):
            for y in [-1.4 + i * .3 for i in range(10)]: h = hw(y); g.tube(w, [(s * (h * .1), y, .03), (s * h * .72, y, .05), (s * h * .9, y, .22), (s * h * .99, y, .41)], .022, n=6)
        put(ribs)
    put(lambda g: [g.box(P[i % 3], .128, 3.3 - abs(i - 4) * .22, .03, t(-.54 + i * .135, -.1 - abs(i - 4) * .06, .01)) for i in range(9)]); R.flat(-.56, .56, -1.25, 1.1, .045, .7, 3.4, [(-.9, .9, -.72, -.38), (-.9, .9, .38, .72)])
    for y in (-.55, .55): put(lambda g: g.box(w, 2 * hw(y) - .06, .32, .045), 0, y, .34); R.flat(-hw(y) + .08, hw(y) - .08, y - .13, y + .13, .385, .6, 1.5)
    # quay on both sides and behind
    for s in (-1, 1): put(planks(P, 5, 4.6, .8, .06), s * 1.32, 0, .46); put(lambda g: [g.cyl(w, .08, .75, t(0, y)) for y in (-.5, 1.0)], s * .99, 0, -.1); 
    R.flat(.98, 1.2, -1.0, 1.7, .462, .7, 1.7, [(.9, 1.1, -.6, -.4), (.9, 1.1, .9, 1.1)]); R.flat(-1.2, -.98, -1.0, 1.7, .462, .7, 1.7, [(-1.1, -.9, -.6, -.4), (-1.1, -.9, .9, 1.1)])
    put(planks(P, 8, 4, 1.1, .06), 0, 2.05, .47, 0, 0, 90); R.flat(-.95, .95, 1.62, 2.2, .472, .7, 2.2); put(crate(.55, .42, .3, PINE, False, 'WRENLOW'), .62, 2.25, .47, 0, 0, -6); R.flat(.4, .86, 2.08, 2.42, .775, .5, .6); put(crate(.5, .4, .24, PINE, False, 'No. 6'), -.85, 2.3, .47, 0, 0, 9); R.flat(-1.05, -.65, 2.14, 2.46, .715, .5, .6)
    put(net(1.0, .55, 13, .04), -.1, 1.2, .42, 60, 0, 10, bevel=0); put(lambda g: g.tube(plain('#6e6146', .95), spline([(ru(-.32, .32), ru(-.22, .22), ru(.01, .09)) for _ in range(60)], 5), .008, n=5), .2, -.02, .05)
    for x, y, z, r, c in ((-.35, 1.25, .2, .1, '#3f8f86'), (.1, 1.32, .18, .11, '#6fae6a'), (-1.1, .3, .55, .09, '#c98a2c')): put(float_(r, c), x, y, z, 20, 14)
    put(shards(34, .3), -.15, -.98, .045); put(shards(20, .2, '#c98a2c'), 1.08, .2, .465); put(lambda g: g.tube(plain('#ded8c8', .95), [(x, y, .002) for x, y in circle(.2, 40)], .011, closed=True, n=6, flat=.25), .28, -.98, .045, bevel=0)
    for x, y, z, r, k in ((-.32, .1, .045, 14, 17), (.4, -.55, .385, -12, 18), (-1.1, -.1, .462, 20, 19)): put(marker(k), x, y, z, 0, 0, r)
    R.surf[0]['blocks'] += [(-.4, -.24, .02, .18), (-.1, .5, -.25, .2)]; R.surf[1]['blocks'] += [(.3, .5, -.65, -.45)]; put(tape((-1.3, -.62, .72), (1.1, -1.97, .7), .05, .09))
    light('AREA', (-1.2, .8, 2.7), 62, '#ffc27a', .5, (0, 0, .2)); light('AREA', (1.9, 1.6, 2.4), 70, '#7fc0dc', 1.2, (0, .2, .2)); light('AREA', (.3, -2.4, 3.3), 30, '#d5e4e4', 1.5, (0, .6, .3)); fillers(R, ['float', 'tin', 'wood', 'rag1', 'rag3', 'box', 'jar', 'basket', 'papers'], 32, 16, .9); camera((0, -2.55, 3.4), (0, .12, .3), 44); return R


# builder, evidence, scale (scene units per real metre - one value for everything), tone, largest real object in metres
SCENES = dict(hotshop=(hotshop, 'ev_ash', 1.3, '#5a3a26', 9), bench=(bench, 'ev_rag', 1.9, '#5a3820', .33), office=(office, 'ev_box', 1.3, '#4a3a2a', 9), desk=(desk, 'ev_letter', 1.9, '#4e3420', .33), boathouse=(boathouse, 'ev_lantern', 1.3, '#4c4a40', 9), skiff=(skiff, 'ev_photos', 1.45, '#48463c', .45))
