"""Sculpted portraits: signed-distance heads + Cycles hair.  portraits.py <who> <calm|nervous|caught> out.png [w spp threads]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from skimage.measure import marching_cubes
from mathutils import Matrix
rng = np.random.default_rng(4)
A = lambda *v: np.array(v, float)

def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(P, c, r): q = P - A(*c); r = A(*r); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(P, a, b, ra, rb=None):
    a, b = A(*a), A(*b); rb = ra if rb is None else rb; d = b - a; h = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def poly(P, pts, rs): return np.minimum.reduce([cap(P, pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)])

BASE = dict(w=1, jaw=1, chin=.16, chinz=-.86, nose=1, nosew=1, nosez=-.24, cheek=.2, lip=1, eye=1, age=0, neck=.36, brow=1, skin='#c98f6b', lipc='#9c4a3c', iris='#4a6a60', fat=0, sh=1.0, ear=1)
WHO = dict(
    maud=dict(w=.96, jaw=.9, chin=.14, nose=1.02, nosew=.9, age=1, skin='#d3a183', lipc='#a35449', iris='#5b7a8a', neck=.29, sh=.86, brow=.7, lip=.85),
    felix=dict(w=.93, jaw=.86, chin=.13, nose=.92, nosew=.95, skin='#d9a585', lipc='#b0604f', iris='#4f7a4c', neck=.3, sh=.92, eye=1.05, brow=.8),
    tarrow=dict(w=1.08, jaw=1.22, chin=.2, nose=1.12, nosew=1.3, age=.8, skin='#a9683f', lipc='#87453a', iris='#51442c', neck=.45, sh=1.2, brow=1.35, fat=.05),
    corvin=dict(w=.92, jaw=.84, chin=.13, nose=.9, nosew=.82, skin='#b98663', lipc='#8f2f32', iris='#3a2a1c', neck=.27, sh=.84, eye=1.08, brow=.6, lip=1.2),
    beckwith=dict(w=1.05, jaw=1.12, chin=.17, nose=1.08, nosew=1.12, age=.6, skin='#d09a7c', lipc='#a05a4c', iris='#6a7a80', neck=.44, sh=1.15, fat=.1, brow=1.1),
    odile=dict(w=.98, jaw=.98, chin=.15, nose=.98, nosew=1, age=.45, skin='#8a5638', lipc='#7a3a34', iris='#3a2a1a', neck=.31, sh=.95, brow=.85, lip=1.15))
EXP = dict(calm=dict(up=15, lo=-15, bi=0, bo=0, mc=.0, mo=0, look=0, tilt=0, turn=-14), nervous=dict(up=25, lo=-19, bi=.085, bo=-.03, mc=-.045, mo=.012, look=20, tilt=5, turn=-20), caught=dict(up=36, lo=-24, bi=.02, bo=.075, mc=-.05, mo=.11, look=-4, tilt=-4, turn=-6))
EY, EZ, EX, ER = -.62, .03, .285, .165


class Face:
    def __init__(s, c, e): s.c, s.e = {**BASE, **c}, e; c = s.c; s.mz = -.56; s.jd = e['mo'] * .9
    def mouth(s, dz=0, y=0, n=7, w=.25):
        o = []
        for i in range(n): u = -1 + 2 * i / (n - 1); o.append((u * w, -.79 + y + .13 * u * u, s.mz + dz + s.e['mc'] * u * u + .012 * math.cos(u * 6)))
        return o
    def brow(s, sg, y=0): e = s.e; return [(sg * .1, -.8 + y, .2 + e['bi']), (sg * .25, -.79 + y, .255 + (e['bi'] + e['bo']) / 2 + .01), (sg * .42, -.68 + y, .23 + e['bo']), (sg * .5, -.58 + y, .17 + e['bo'])]
    def __call__(s, P):
        c, e = s.c, s.e; w, j, jd = c['w'], c['jaw'], s.jd
        d = ell(P, (0, .13, .32), (.7 * w, .85, .78)); d = smin(d, ell(P, (0, -.16, -.2), (.56 * w, .6, .72)), .18); d = smin(d, ell(P, (0, -.2, -.6 - jd * .6), (.44 * j * w, .46, .32)), .16); d = smin(d, ell(P, (0, -.6, c['chinz'] - jd), (c['chin'] * 1.15, c['chin'], c['chin'] * .9)), .16)
        if c['fat']: d = smin(d, ell(P, (0, -.25, -.95), (.42, .4, .2 + c['fat'])), .2)
        for g in (-1, 1):
            d = smin(d, ell(P, (g * .35 * w, -.5, -.14), (c['cheek'], c['cheek'], c['cheek'] * .8)), .16); d = smin(d, ell(P, (g * .27, -.52, -.42), (.17 + c['fat'], .17, .2)), .15)
        d = smax(d, -np.minimum(ell(P, (-EX, -.87, EZ + .02), (.16, .16, .105)), ell(P, (EX, -.87, EZ + .02), (.16, .16, .105))), .13)
        for g in (-1, 1): d = smin(d, poly(P, [(x, y + .07, z - .045) for x, y, z in s.brow(g)], [.05 * c['brow'], .062 * c['brow'], .055 * c['brow'], .03]), .09)
        n, nw, nz = c['nose'], c['nosew'], c['nosez']; d = smin(d, cap(P, (0, -.72, .14), (0, -.76 - .2 * n, nz + .05), .05 * nw, .082 * nw), .07); d = smin(d, ell(P, (0, -.79 - .2 * n, nz), (.092 * nw, .085, .078)), .05)
        for g in (-1, 1): d = smin(d, ell(P, (g * .098 * nw, -.86, nz - .025), (.062 * nw, .08, .055)), .035); d = smax(d, -ell(P, (g * .05 * nw, -.92 - .03 * n, nz - .085), (.03, .045, .03)), .02)
        # lips
        L = c['lip']; d = smin(d, ell(P, (0, -.6, s.mz - .02), (.3, .19, .2)), .12); mo = e['mo']
        d = smin(d, poly(P, s.mouth(.035 * L + mo * .35), [.012, .03 * L, .042 * L, .036 * L, .042 * L, .03 * L, .012]), .03); d = smin(d, poly(P, s.mouth(-.045 * L - mo * .75, .012, w=.23), [.012, .036 * L, .052 * L, .056 * L, .052 * L, .036 * L, .012]), .03)
        d = smax(d, -poly(P, s.mouth(0, -.035), [.008, .014, .016, .016, .016, .014, .008]), .02)
        if mo > .05: d = smax(d, -ell(P, (0, -.78, s.mz - mo * .2), (.17, .24, .05 + mo * .42)), .025)
        d = smax(d, -cap(P, (0, -.9, nz - .13), (0, -.88, s.mz + .1), .02), .04)
        # lids: shell round the eyeball with an opening
        for g in (-1, 1):
            q = P - A(g * EX, EY, EZ); r = np.linalg.norm(q, axis=-1); R = ER * c['eye']; el = np.degrees(np.arctan2(q[..., 2], -q[..., 1])); az = np.abs(np.degrees(np.arctan2(q[..., 0], -q[..., 1])))
            sq = np.clip(1 - (az / 62) ** 2, 0, 1) ** .6; op = np.minimum(e['up'] * sq - el, el - e['lo'] * sq); lid = np.maximum(r - (R + .026), op * R * .0175); d = smin(d, lid, .03); d = np.maximum(d, -(np.maximum(r - (R + .001), -10)))
            d = np.where((op > 0) & (r < R + .06) & (q[..., 1] < 0) & (az < 62), np.maximum(d, op * R * .0175 * .9), d)
        a = c['age']
        if a:
            for g in (-1, 1):
                d = smax(d, -poly(P, [(g * .15, -.86, nz - .0), (g * .25, -.77, -.42), (g * .31, -.67, -.58)], [.012 * a, .02 * a, .008]), .05); d = smax(d, -poly(P, [(g * .16, -.8, -.13), (g * .28, -.79, -.16), (g * .4, -.7, -.1)], [.006, .012 * a, .006]), .035)
                for z in (.0, .05): d = smax(d, -cap(P, (g * .5, -.6, z), (g * .6, -.5, z * 2.2 - .03), .005 * a), .02)
            for z in (.45, .55, .65): d = smax(d, -poly(P, [(-.3, -.62 + (z - .45) * .4, z), (0, -.72 + (z - .45) * .42, z + .02 + e['bi'] * .3), (.3, -.62 + (z - .45) * .4, z)], [.004, .009 * a, .004]), .035)
        if e['bi'] > .05 or e['bo'] > .05:
            for z in (.42, .5, .58): d = smax(d, -poly(P, [(-.26, -.64 + (z - .45) * .4, z), (0, -.73 + (z - .45) * .42, z + .03), (.26, -.64 + (z - .45) * .4, z)], [.004, .011, .004]), .03)
        # ears, neck
        for g in (-1, 1):
            E = ell(P, (g * .7 * w, .08, -.03), (.055, .13, .2)); E = smax(E, -ell(P, (g * .76 * w, .03, -.0), (.05, .075, .12)), .03); d = smin(d, E, .04)
        d = smin(d, cap(P, (0, .12, -.7), (0, .28, -1.9), c['neck'], c['neck'] * 1.12), .12)
        if c['neck'] > .4: d = smin(d, ell(P, (0, -.17, -1.12), (.05, .06, .08)), .08)
        return d

def march(fn, lo, hi, h, chunk=24):
    ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; V = np.empty([len(a) for a in ax], np.float32)
    for i in range(0, len(ax[0]), chunk): V[i:i + chunk] = fn(np.stack(np.meshgrid(ax[0][i:i + chunk], ax[1], ax[2], indexing='ij'), -1))
    v, f, _, _ = marching_cubes(V, 0); return v * h + A(*lo), f[:, ::-1]

def mesh(name, v, f, mat, col=None, sm=2):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(f))
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.column_stack([col, np.ones(len(col))]).ravel())
    me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = sm; s.factor = .5; return o

def skin_mat():
    n = N('skin'); at = n.new('VertexColor'); at.layer_name = 'Col'; g = n.noise(9, 5); f = n.noise(95, 3)
    n.set(Base_Color=n.new('Mix', {0: n.rng(g, 0, .22), 6: at.outputs[0], 7: (.32, .1, .06, 1)}, data_type='RGBA').outputs[2], Roughness=n.rng(f, .56, .4), Subsurface_Weight=.22, Subsurface_Scale=.09, Coat_Weight=.08, Coat_Roughness=.35); n.b.inputs['Subsurface Radius'].default_value = (1, .35, .18); n.bump(f, .14, .012); return n.m
def eye_mat(iris):
    n = N('eye'); s = n.new('SeparateXYZ', {0: n.co.outputs['Object']}); r = n.new('Math', {0: n.new('Math', {0: s.outputs[0], 1: 2}, operation='POWER').outputs[0], 1: n.new('Math', {0: s.outputs[2], 1: 2}, operation='POWER').outputs[0]}, operation='ADD').outputs[0]; r = n.new('Math', {0: r, 1: .5}, operation='POWER').outputs[0]; i = rgb(iris)
    n.set(Base_Color=n.ramp(r, [(.0, (.004, .004, .004, 1)), (.031, (.004, .004, .004, 1)), (.037, mix(i, (1, .9, .6, 1), .22)), (.078, i), (.088, (.01, .01, .01, 1)), (.096, (.55, .49, .43, 1)), (.16, (.5, .36, .3, 1))]), Roughness=.12, Coat_Weight=1.0, Coat_Roughness=.0); return n.m
def hair_mat(col, rough=.35):
    n = N('hair'); i = n.new('HairInfo'); rnd = i.outputs['Random'] if 'Random' in i.outputs else i.outputs[-1]; n.set(Base_Color=n.ramp(rnd, [(0, mix(rgb(col), (0, 0, 0, 1), .45)), (.6, rgb(col)), (1, mix(rgb(col), (1, .9, .75, 1), .2))]), Roughness=rough, Specular_IOR_Level=.35); return n.m
def strands(C, mat, r=.0055, name='hair', parent=None):
    C = np.asarray(C, np.float32); m, k = C.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([k] * m); h.attributes['position'].data.foreach_set('vector', C.ravel()); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(r * np.linspace(1, .35, k) ** .6, m).astype(np.float32)); h.materials.append(mat); o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o); return o

def grow(sdf, roots, d0, dirfn, L, k=14, off=.03, curl=0, clump=.0):
    """advance strands through a comb field, always pushed back out of the head"""
    P = roots.copy(); D = d0.copy(); out = [P.copy()]; L = np.broadcast_to(L, len(P)); ph = rng.uniform(0, 6.28, len(P)); idx = rng.integers(0, max(1, len(P) // 55), len(P)); st = L / (k - 1); offs = off * rng.uniform(.4, 1.6, len(P))
    for i in range(1, k):
        D = D * .55 + dirfn(P, i / k) * .45; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; P = P + D * st[:, None]; dd = sdf(P); e = 1e-2; gr = np.stack([sdf(P + A(e, 0, 0)) - dd, sdf(P + A(0, e, 0)) - dd, sdf(P + A(0, 0, e)) - dd], 1); gr /= np.linalg.norm(gr, axis=1)[:, None] + 1e-9; P = P + gr * np.clip(offs * min(1, i / 3) - dd, 0, None)[:, None]
        if clump: c = np.zeros((idx.max() + 1, 3)); n = np.bincount(idx, minlength=idx.max() + 1)[:, None] + 1e-9; [np.add.at(c[:, a], idx, P[:, a]) for a in range(3)]; P = P + (c / n)[idx] * clump - P * clump
        Q = P if not curl else P + curl * min(1, i / 4) * np.stack([np.cos(ph + i * 1.25), np.sin(ph * 1.7 + i * 1.1), np.sin(ph + i * 1.25)], 1); out.append(Q.copy())
    return np.stack(out, 1)
def roots_on(v, f, mask, n):
    c = v[f].mean(1); m = mask(c); F = f[m]; a = np.linalg.norm(np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]), axis=1); i = rng.choice(len(F), n, p=a / a.sum()); u = np.sort(rng.random((n, 2)), 1); P = v[F[i, 0]] * u[:, :1] + v[F[i, 1]] * (u[:, 1:] - u[:, :1]) + v[F[i, 2]] * (1 - u[:, 1:]); N_ = np.cross(v[F[i, 1]] - v[F[i, 0]], v[F[i, 2]] - v[F[i, 0]]); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-12; N_ *= np.sign((N_ * (P - A(0, .1, 0))).sum(1))[:, None]; return P, N_
def clumpmap(P, n=60): c = P[rng.choice(len(P), n)]; return np.argmin(((P[:, None] - c[None]) ** 2).sum(-1), 1)


def build(who, exp):
    reset(); world('#1d3a42', .35); c = {**BASE, **WHO[who]}; e = EXP[exp]; F = Face(WHO[who], e); v, f = march(F, (-1.0, -1.2, -1.75), (1.0, 1.1, 1.2), .0155); H = []
    # colour: lips, blush, lid shadow, stubble
    sk = A(*rgb(c['skin'])[:3]); lp = A(*rgb(c['lipc'])[:3]); col = np.tile(sk, (len(v), 1)); L = np.minimum(poly(v, F.mouth(.03 + e['mo'] * .35, w=.24), [.02, .035, .045, .035, .045, .035, .02]), poly(v, F.mouth(-.045 - e['mo'] * .75, w=.23), [.02, .04, .055, .06, .055, .04, .02])); k = np.clip(1 - L / .022, 0, 1)[:, None] * .75
    bl = sum(np.exp(-((v - A(g * .36, -.68, -.2)) ** 2).sum(1) / .035) for g in (-1, 1)) * .5 + np.exp(-((v - A(0, -.98, -.25)) ** 2).sum(1) / .012) * .45; col = col * (1 - .35 * bl[:, None]) + .35 * bl[:, None] * sk * A(1.25, .62, .55); es = sum(np.exp(-((v - A(g * EX, -.78, EZ + .02)) ** 2).sum(1) / .02) for g in (-1, 1)); col *= (1 - .3 * es)[:, None]; col = col * (1 - k) + lp * k
    if who in ('tarrow', 'beckwith'): q = np.clip((-.38 - v[:, 2]) / .2, 0, 1) * np.clip((v[:, 2] + 1.15) / .15, 0, 1) * np.clip(-v[:, 1] + .1, 0, 1); col *= (1 - .3 * q)[:, None]
    mouthin = (v[:, 1] > -.74) & (np.abs(v[:, 0]) < .17) & (np.abs(v[:, 2] - F.mz + e['mo'] * .2) < .1) & (e['mo'] > .05) & (v[:, 1] < -.3); col[mouthin] = A(.05, .012, .01); H.append(mesh('head', v, f, skin_mat(), col))
    for g in (-1, 1):
        G_ = G(); G_.sph(eye_mat(c['iris']), ER * c['eye'], n=40); o = G_.obj('eye', 0); o.matrix_world = Matrix(t(g * EX, EY, EZ, 0, 0, e['look']).tolist()); H.append(o)
    if e['mo'] > .05: g = G(); g.sheet(plain('#d9cfb8', .3), lambda u, w: (.15 * (2 * u - 1), -.7 + .09 * (2 * u - 1) ** 2, F.mz + .015 + e['mo'] * .18 - .06 * w), 16, 3); H.append(g.obj('teeth', 0))
    if exp != 'calm':
        g = G()
        for x, y, z, r in ((-.33, -.66, .5, .014), (.24, -.7, .56, .011), (.46, -.52, .36, .016), (-.5, -.5, .28, .012), (.05, -.735, .45, .01), (-.12, -.7, .62, .012)): g.sph(glass('#ffffff', 0, 1.33), r, t(x, y - .02, z), (1, .7, 1.4), 12)
        H.append(g.obj('sweat', 0))
    # brows
    bc = dict(maud='#8a8580', felix='#8a3c18', tarrow='#4a3a30', corvin='#17110e', beckwith='#6a4a30', odile='#8f8d8a')[who]; B = []
    for g in (-1, 1):
        P = np.array(spline(F.brow(g), 40)); i = rng.integers(0, len(P) - 1, int(900 * c['brow'])); r0 = P[i] + rng.normal(0, 1, (len(i), 3)) * A(.004, .0, .019 * c['brow']); r0[:, 1] += .1; dd = F(r0); 
        for _ in range(6): r0[:, 1] -= dd * .9; dd = F(r0)
        T = P[i + 1] - P[i]; T /= np.linalg.norm(T, axis=1)[:, None]; ln = .085 * rng.uniform(.6, 1.2, len(i)); s = np.linspace(0, 1, 5); B.append(r0[:, None] + (T + A(0, -.18, .12))[:, None] * (ln[:, None] * s)[..., None])
    H.append(strands(np.concatenate(B), hair_mat(bc), .0055)); 
    # lashes
    LS = []
    for g in (-1, 1):
        for q in np.linspace(-52, 52, 46):
            sq = max(0, 1 - (q / 62) ** 2) ** .6
            for ang, l, u in ((e['up'] * sq, .05 if who in ('corvin', 'maud', 'odile') else .032, 1),): a, b = math.radians(ang), math.radians(q); R = ER * c['eye'] + .02; d = A(math.sin(b) * math.cos(a), -math.cos(b) * math.cos(a), math.sin(a)); p = A(g * EX, EY, EZ) + d * R; LS.append([p + d * l * s + A(0, 0, .55 * l * s * s) for s in np.linspace(0, 1, 4)])
    H.append(strands(LS, hair_mat('#140d0a'), .005))
    skull = lambda c_: (c_[:, 2] > .52 - np.clip(c_[:, 1] + .35, 0, 9) * 1.15) & (c_[:, 2] > -.55) & ~((np.abs(c_[:, 0]) > .6) & (c_[:, 1] < .3) & (c_[:, 1] > -.1) & (c_[:, 2] < .2))
    tang = lambda d: (lambda P, u: np.tile(A(*d), (len(P), 1)))
    if who == 'maud':     # grey hair swept into a bun
        R, N_ = roots_on(v, f, skull, 24000); bun = A(0, .55, 1.02); H.append(strands(grow(F, R, N_ * .5 + A(0, .4, .5), lambda P, u: (bun - P) / (np.linalg.norm(bun - P, axis=1)[:, None] + .05), np.linalg.norm(R - bun, axis=1) * 1.12, 14, .035), hair_mat('#8f8a86'), .0042)); a, b = rng.uniform(0, 6.28, 5000), rng.uniform(-1, 1, 5000); s = np.linspace(0, 2.2, 12); q = a[:, None] + s; z = b[:, None] * .75 + .15 * np.sin(q * 2); rr = .3 * np.sqrt(np.clip(1 - z ** 2, .05, 1)) + rng.uniform(-.02, .02, (5000, 1)); H.append(strands(np.stack([rr * np.cos(q), .5 + rr * np.sin(q), 1.12 + z * .26], -1), hair_mat('#8f8a86'), .0042))
    if who == 'felix':
        R, N_ = roots_on(v, f, skull, 20000); lab = clumpmap(R, 170); off = rng.normal(0, 1, (170, 3)) * .8; ph = rng.uniform(0, 6.28, 170)[lab]; C = grow(F, R, N_, lambda P, u: N_ * (1 - u) + off[lab] * .8 + A(0, -.15, -.25 * u), .5 * rng.uniform(.75, 1.1, len(R)), 16, .06); s = np.arange(16); am = np.minimum(1, s / 4) * .062; C[..., 0] += am * np.cos(ph[:, None] + s * .95); C[..., 2] += am * np.sin(ph[:, None] + s * .95); C[..., 1] += am * .6 * np.cos(ph[:, None] * 2 + s * .8); H.append(strands(C, hair_mat('#8a3512'), .0048)); 
        g = G(); [g.sph(plain('#a4603c', .6), .011, t(x, y, z), (1, .3, 1), 8) for x, y, z in []]; 
    if who == 'corvin':   # black bob with fringe
        cap_ = lambda c_: (c_[:, 2] > .42 - np.clip(c_[:, 1] + .4, 0, 9) * 1.0) & (c_[:, 2] > -.1); R, N_ = roots_on(v, f, cap_, 26000); front = (R[:, 1] < -.25) & (np.abs(R[:, 0]) < .5)
        def fld(P, u): out = np.column_stack([np.sign(P[:, 0]) * .25 * (np.abs(R[:, 0]) > .06), np.zeros(len(P)), -np.ones(len(P))]); out[front, 1] = -.35; return out
        C = grow(F, R, N_ * .3 + fld(R, 0) * .7, fld, np.where(front, np.clip((R[:, 2] - .27) * 1.35, .1, 1), np.clip(R[:, 2] + 1.0, .2, 2.0)), 18, .06); lo = -.72; front = front | ((np.abs(C[:, -1, 0]) < .47) & (C[:, -1, 1] < -.2)); C[..., 2] = np.maximum(C[..., 2], np.where(front, .27, lo)[:, None] + rng.uniform(0, .03, (len(C), 1))); H.append(strands(C, hair_mat('#120d0c', .25), .0045))
    if who == 'odile':    # short silver crop
        R, N_ = roots_on(v, f, skull, 26000); H.append(strands(grow(F, R, N_, lambda P, u: N_ * .35 + A(.75, -.12, .1), .24 * rng.uniform(.7, 1.25, len(R)), 8, .04), hair_mat('#bdbbb6'), .0042))
    if who == 'beckwith': # bald, side hair, waxed moustache
        side = lambda c_: skull(c_) & (c_[:, 2] < .42) & (c_[:, 1] > -.28); R, N_ = roots_on(v, f, side, 7000); H.append(strands(grow(F, R, N_ * .4 + A(0, .7, -.2), tang((0, .8, -.4)), .22, 7, .025), hair_mat('#5a4030'), .0055))
        M = []
        for g in (-1, 1): P = np.array(spline([(g * .02, -.93, -.4), (g * .14, -.93, -.45), (g * .28, -.84, -.47), (g * .4, -.76, -.4), (g * .43, -.78, -.33)], 5)); w = np.interp(np.linspace(0, 1, len(P)), [0, .3, .8, 1], [.034, .055, .018, .003]); o = rng.normal(0, .55, (1700, 3)); M.append(P[None] + o[:, None] * w[None, :, None])
        H.append(strands(np.concatenate(M), hair_mat('#4a3222'), .0055))
    if who == 'tarrow':
        side = lambda c_: skull(c_) & (c_[:, 2] < .5); R, N_ = roots_on(v, f, side, 7000); H.append(strands(grow(F, R, N_ * .5 + A(0, .4, -.6), tang((0, .35, -.8)), .32, 8, .03), hair_mat('#5a4c44'), .006))
        def bm(c_): return (c_[:, 1] < .02) & (c_[:, 2] < -.2 - np.clip(.42 - np.abs(c_[:, 0]), 0, 1) * .55) & (c_[:, 2] > -1.1) & ~((np.abs(c_[:, 0]) < .27) & (c_[:, 2] > F.mz - .13 - e['mo'] * 1.2) & (c_[:, 2] < F.mz + .02))
        R, N_ = roots_on(v, f, bm, 24000); lab = clumpmap(R, 120); of = rng.normal(0, .35, (120, 3)); H.append(strands(grow(F, R, N_, lambda P, u: N_ * .4 + of[lab] + A(0, -.05, -.8), .42 * rng.uniform(.6, 1.15, len(R)), 10, .05, .012), hair_mat('#6b5c52'), .0045)); M = []
        for g in (-1, 1): P = np.array(spline([(g * .01, -.93, -.38), (g * .14, -.93, -.44), (g * .27, -.84, -.54), (g * .34, -.76, -.72)], 5)); o = rng.normal(0, .6, (1500, 3)); M.append(P[None] + o[:, None] * np.linspace(.05, .02, len(P))[None, :, None])
        H.append(strands(np.concatenate(M), hair_mat('#6b5c52'), .006)); k = cloth('#16262c'); g = G(); hd = lambda R: [(R * .82 * math.cos(a), .1 + R * 1.02 * math.sin(a)) for a in np.linspace(0, 6.283, 48, endpoint=False)]
        T = t(0, 0, 0, -9); g.pri(k, hd(.92), .26, T @ t(0, 0, .52)); g.sph(k, 1.02, T @ t(0, .1, .84), (.98, 1.15, .28), 40); g.tube(brass(), [(x * 1.01, y, .56) for x, y in hd(.92)[24:]], .018, T); g.pri(plain('#0c0c0c', .15, 1), spline([(-.68, -.5), (-.4, -.95), (0, -1.12), (.4, -.95), (.68, -.5), (0, -.62)], 6, True), .03, T @ t(0, -.02, .5, 14)); g.pri(brass(), star_(6, .1, .05), .03, T @ t(0, -.86, .72, 90)); H.append(g.obj('cap', .01))
    if who == 'corvin':
        g = G(); m = plain('#5a1d1a', .15, 1)
        for s in (-1, 1): g.tor(m, .2, .02, t(s * EX, -.9, EZ, 90)); g.tube(m, [(s * .48, -.89, EZ + .04), (s * .6, -.6, EZ + .05), (s * .64, -.3, EZ + .05)], .016)
        g.tube(m, [(-.09, -.91, EZ + .05), (0, -.93, EZ + .07), (.09, -.91, EZ + .05)], .018); H.append(g.obj('specs', 0))
    if who == 'odile': g = G(); g.tube(brass(), [(.77, .02, .0), (.8, .1, .12), (.74, .22, .05), (.75, .2, -.12)], .028); g.sph(brass(), .05, t(.78, .02, -.02)); H.append(g.obj('aid', 0))
    if who == 'maud': g = G(); [(g.sph(plain('#e8e0d0', .15, 1), .04, t(s * .74, .0, -.3))) for s in (-1, 1)]; H.append(g.obj('pearls', 0))
    # head pose
    piv = t(0, .2, -1.2) @ t(0, 0, 0, 0, e['tilt'], e['turn']) @ t(0, -.2, 1.2)
    for o in H: o.matrix_world = Matrix(piv.tolist()) @ o.matrix_world
    # clothes
    n0 = set(bpy.data.objects)
    S_ = c['sh']; tor = lambda P: smin(smin(np.minimum(cap(P, (0, .3, -1.95), (-.86 * S_, .34, -2.24), .36 * S_, .3 * S_), cap(P, (0, .3, -1.95), (.86 * S_, .34, -2.24), .36 * S_, .3 * S_)), ell(P, (0, .2, -2.75), (1.12 * S_, .62 * S_, .95)), .25), cap(P, (0, .22, -1.55), (0, .3, -1.95), c['neck'] + .1, .62 * S_), .22); wv = lambda P: .012 * np.sin(P[..., 0] * 9 + P[..., 2] * 13) + .01 * np.sin(P[..., 2] * 17 - P[..., 0] * 5 + P[..., 1] * 11)
    bv, bf = march(lambda P: tor(P) + wv(P), (-1.75, -.8, -3.1), (1.75, 1.2, -1.45), .035); cm = dict(maud=cloth('#33413f'), felix=cloth('#a59a80'), tarrow=cloth('#20333c'), corvin=cloth('#5a1c26'), beckwith=cloth('#3c3a40'), odile=leather('#8a5526'))[who]; mesh('body', bv, bf, cm, None, 3); g = G()
    def ring(z, r, y=.24, tl=-14, ry=.92): return [tuple((t(0, y, z, tl) @ np.array([r * math.cos(a), r * ry * math.sin(a), 0, 1]))[:3]) for a in np.linspace(0, 6.283, 40, endpoint=False)]
    def surf(x, z, o=.02):
        P = np.array([[x, -1.4, z]]); 
        for _ in range(40): P[0, 1] += float(tor(P)[0]) * .8
        return (x, P[0, 1] - o, z)
    def lapel(m, s, w=.2, z0=-1.62, z1=-2.9): 
        pts = [(s * (.36 - .3 * u), z0 + (z1 - z0) * u) for u in np.linspace(0, 1, 14)]; g.sheet(m, lambda u, q: surf(np.interp(q, np.linspace(0, 1, 14), [p[0] for p in pts]) + s * w * u * math.sin(math.pi * min(1, .25 + q * .8)), np.interp(q, np.linspace(0, 1, 14), [p[1] for p in pts]), .075), 6, 24, None, .02)
    def tri(m, w, z0=-1.6, z1=-2.6, o=.04): g.sheet(m, lambda u, q: surf((u - .5) * 2 * w * (1 - q * .9), z0 + (z1 - z0) * q, o), 14, 20)
    if who == 'maud': sh = cloth('#5b3a4a'); [g.tube(sh, [(x, y, z + .05 * math.sin(i)) for i, (x, y, z) in enumerate(ring(-1.72 - .12 * k, .56 + .2 * k, .2, -20))], .1, closed=True) for k in range(4)]; g.lathe(brass(), [(0, 0), (.1, 0), (.11, .03), (.06, .05), (0, .05)], t(0, -.62, -2.02, 75)); g.sph(plain('#1f6a62', .1, 1), .06, t(0, -.67, -2.01))
    if who == 'felix': tri(cloth('#6a2a20'), .28, -1.55, -1.95); [g.tube(cloth('#7a3022'), ring(-1.62 - .06 * k, .43 + .03 * k), .055, closed=True) for k in range(2)]; ap = leather('#4a2c18'); g.sheet(ap, lambda u, q: surf((u - .5) * 1.15, -2.2 - q * .85, .04), 16, 14, None, .02); [g.tube(ap, [surf(s * .5, -2.25, .05), surf(s * .52, -1.95, .06), (s * .5, .35, -1.68)], .045, flat=.5) for s in (-1, 1)]; [g.sph(brass(), .04, t(*surf(s * .5, -2.28, .07))) for s in (-1, 1)]
    if who == 'tarrow': k = plain('#c9bfa6', .95); [g.tube(cloth('#d0c6ae'), ring(-1.5 - .085 * i, .5 + .03 * i), .06, closed=True) for i in range(4)]; [lapel(cloth('#182930'), s, .3) for s in (-1, 1)]; [g.sph(brass(), .055, t(*surf(s * .33, z, .05)), (1, .5, 1)) for s in (-1, 1) for z in (-2.45, -2.75)]
    if who == 'corvin': tri(cloth('#ded5c2'), .27); [lapel(cloth('#48141d'), s, .2, -1.98) for s in (-1, 1)]; [g.tube(cloth('#ded5c2'), ring(-1.68 - .06 * k, .36 + .03 * k), .05, closed=True) for k in range(2)]; g.sph(brass(), .05, t(*surf(.5, -2.3, .06)), (1, .5, 1))
    if who == 'beckwith': tri(cloth('#e0d8c8'), .32); tri(cloth('#6a1f24'), .1, -1.68, -2.8, .07); [lapel(cloth('#2f2d33'), s, .26) for s in (-1, 1)]; [g.tube(plain('#e6dfd0', .8), [(s * .04, -.36, -1.72), (s * .3, -.24, -1.55), (s * .45, .1, -1.42)], .075, flat=.45) for s in (-1, 1)]; g.sph(plain('#d8b04a', .2, .6), .05, t(0, -.47, -1.95)); g.tube(brass(), [surf(.45, -2.62, .06), surf(.3, -2.75, .07), surf(.1, -2.7, .07)], .012)
    if who == 'odile': k = cloth('#24464a'); [g.tube(k, ring(-1.55 - .1 * i, .47 + .035 * i), .07, closed=True) for i in range(3)]; [lapel(leather('#6e421c'), s, .28, -1.9) for s in (-1, 1)]; q = surf(.5, -2.75, .07); g.box(paper('#d9b87a'), .24, .02, .36, t(q[0], q[1], q[2], 0, 0, 8)); g.tube(plain('#8a2420', .8), [surf(.5, -2.4, .06), surf(.42, -2.2, .06)], .012)
    g.obj('extra', .004)
    for o in set(bpy.data.objects) - n0: o.matrix_world = Matrix(t(0, 0, .36).tolist()) @ o.matrix_world
    b = plaster('#24474a', '#142a2e'); g = G(); g.box(b, 14, .1, 12, t(0, 3.2, -6)); g.obj('bg', 0)
    light('AREA', (-2.6, -3.2, 2.2), 210, '#ffc68a', 1.4, (0, -.3, -.3)); light('AREA', (3.2, -1.6, .6), 75, '#7fc0dc', 1.8, (0, 0, -.6)); light('AREA', (2.2, 2.2, 2.4), 230, '#8fd0e6', 1.0, (0, .2, -.2)); light('AREA', (-2.4, 2.4, 1.2), 120, '#ffab5c', .9, (0, .2, -.4)); light('SPOT', (-1.5, 0, 3), 260, '#e8a33d', .5, (.4, 3.2, -.3), 70); light('AREA', (0, -5, -1.2), 16, '#ffe6cc', 2, (0, 0, -.6))
    camera((0, -8.4, -.2), (0, 0, -.5), 74)
def star_(n, R, r): return [((R if i % 2 == 0 else r) * math.cos(math.radians(90 + 180 * i / n)), (R if i % 2 == 0 else r) * math.sin(math.radians(90 + 180 * i / n))) for i in range(2 * n)]

if __name__ == '__main__':
    who, exp, out = sys.argv[1:4]; w = int(sys.argv[4]) if len(sys.argv) > 4 else 560; build(who, exp); setup(w, w * 5 // 4, int(sys.argv[5]) if len(sys.argv) > 5 else 64, .35)
    if len(sys.argv) > 6: bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = int(sys.argv[6])
    render(out)
