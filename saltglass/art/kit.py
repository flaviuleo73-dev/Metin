"""Modelling kit: compact mesh builder + procedural materials (everything original, no downloaded assets)."""
import bpy, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_fonts, _mats = {}, {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _fonts.clear(); _mats.clear()


# ---------------------------------------------------------------- transforms
def t(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    M = np.eye(4)
    M[:3, :3] = Z @ Y @ X @ np.diag(s if isinstance(s, (tuple, list)) else (s, s, s))
    M[:3, 3] = (x, y, z)
    return M


def spline(pts, k=6, closed=False):
    """Catmull-Rom through points (2D or 3D)."""
    P = np.array(pts, float); n = len(P); out = []
    for i in range(n if closed else n - 1):
        if closed:
            p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        else:
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        for j in range(k):
            u = j / k
            out.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    if not closed: out.append(P[-1])
    return [tuple(p) for p in out]


def circle(r, n=24, cx=0, cy=0, a0=0, a1=360):
    full = abs(a1 - a0) >= 360
    m = n if full else n + 1
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(m)]


# ---------------------------------------------------------------- mesh builder
class G:
    def __init__(self):
        self.V, self.F, self.MI, self.mats = [], [], [], []; self.n = 0

    def add(self, m, v, f, T=None):
        v = np.asarray(v, float).reshape(-1, 3)
        if T is not None:
            v = v @ T[:3, :3].T + T[:3, 3]
            if np.linalg.det(T[:3, :3]) < 0: f = [tuple(reversed(q)) for q in f]
        if m not in self.mats: self.mats.append(m)
        mi = self.mats.index(m)
        self.V.append(v); self.F += [tuple(i + self.n for i in q) for q in f]
        self.MI += [mi] * len(f); self.n += len(v)
        return self

    def box(self, m, sx, sy, sz, T=None):
        x, y = sx / 2, sy / 2
        return self.add(m, [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz)],
                        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], T)

    def lathe(self, m, prof, T=None, n=32):
        v, f, rows = [], [], []
        for r, z in prof:
            if r <= 1e-6: rows.append([len(v)]); v.append((0, 0, z))
            else:
                rows.append(list(range(len(v), len(v) + n)))
                v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1 and len(b) == 1: break
                if len(a) == 1: f.append((a[0], b[j], b[i]))
                elif len(b) == 1: f.append((a[i], a[j], b[0]))
                else: f.append((a[i], a[j], b[j], b[i]))
        if len(rows[0]) > 1 and prof[0] != prof[-1]: f.append(tuple(reversed(rows[0])))
        if len(rows[-1]) > 1 and prof[0] != prof[-1]: f.append(tuple(rows[-1]))
        return self.add(m, v, f, T)

    def cyl(self, m, r, h, T=None, r2=None, n=32):
        return self.lathe(m, [(r, 0), (r if r2 is None else r2, h)], T, n)

    def sph(self, m, r, T=None, s=(1, 1, 1), n=24, a0=-90, a1=90):
        k = n // 2
        prof = [(max(0, r * math.cos(math.radians(a0 + (a1 - a0) * i / k))), r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
        prof = [(0 if q < 1e-5 else q, z) for q, z in prof]
        S = np.diag([*s, 1.0])
        return self.lathe(m, prof, S if T is None else T @ S, n)

    def tube(self, m, pts, r, T=None, closed=False, n=10, flat=1):
        P = np.array([(p[0], p[1], p[2] if len(p) > 2 else 0) for p in pts], float); k = len(P)
        R = [r] * k if np.isscalar(r) else list(r)
        if len(R) != k: R = list(np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(R)), R))
        tan = np.array([(P[(i + 1) % k] - P[i - 1]) if closed else (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]) for i in range(k)])
        tan /= np.linalg.norm(tan, axis=1)[:, None] + 1e-12
        up = np.array([0, 0, 1.0]) if abs(tan[0][2]) < .9 else np.array([1.0, 0, 0])
        v, f = [], []
        N = up - tan[0] * (up @ tan[0]); N /= np.linalg.norm(N)
        for i in range(k):
            N = N - tan[i] * (N @ tan[i]); N /= np.linalg.norm(N) + 1e-12
            B = np.cross(tan[i], N)
            for j in range(n):
                a = 2 * math.pi * j / n
                v.append(P[i] + R[i] * (math.cos(a) * N * flat + math.sin(a) * B))
        for i in range(k if closed else k - 1):
            q = (i + 1) % k
            for j in range(n):
                l = (j + 1) % n
                f.append((i * n + j, i * n + l, q * n + l, q * n + j))
        if not closed:
            f.append(tuple(reversed(range(n)))); f.append(tuple(range((k - 1) * n, k * n)))
        return self.add(m, v, f, T)

    def tor(self, m, R, r, T=None, a0=0, a1=360, n=36):
        full = abs(a1 - a0) >= 360
        return self.tube(m, [(x, y, 0) for x, y in circle(R, n, 0, 0, a0, a1)], r, T, closed=full)

    def pri(self, m, poly, h, T=None):
        n = len(poly)
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area < 0: poly = list(reversed(poly))
        v = [(x, y, 0) for x, y in poly] + [(x, y, h) for x, y in poly]
        f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        return self.add(m, v, f, T)

    def txt(self, m, s, size, T=None, depth=.004, font='Federo'):
        if font not in _fonts: _fonts[font] = bpy.data.fonts.load(os.path.join(HERE, 'fonts', font + '.ttf'))
        c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.font = _fonts[font]
        c.align_x, c.align_y = 'CENTER', 'CENTER'; c.extrude = depth / 2; c.resolution_u = 3
        o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o)
        dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh()
        v = np.array([q.co[:] for q in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]
        bpy.data.objects.remove(o)
        if len(v): v[:, 2] += depth / 2; self.add(m, v, f, T)
        return self

    def sheet(self, m, fn, nu=16, nv=16, T=None, thick=0):
        """Parametric surface fn(u,v)->xyz with u,v in 0..1"""
        v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        if thick:
            k = len(v); v = v + [(x, y, z - thick) for x, y, z in v]; f = f + [tuple(reversed([q + k for q in p])) for p in f]
            rim = [i for i in range(nu + 1)] + [j * (nu + 1) + nu for j in range(1, nv + 1)] + [nv * (nu + 1) + i for i in range(nu - 1, -1, -1)] + [j * (nu + 1) for j in range(nv - 1, 0, -1)]
            f += [(rim[i], rim[i] + k, rim[(i + 1) % len(rim)] + k, rim[(i + 1) % len(rim)]) for i in range(len(rim))]
        return self.add(m, v, f, T)

    def verts(self): return np.concatenate(self.V)

    def warp(self, fn):
        self.V = [np.array([fn(*p) for p in np.concatenate(self.V)])]; return self

    def normalise(self, size):
        v = self.verts(); lo, hi = v.min(0), v.max(0)
        c = (lo + hi) / 2; c[2] = lo[2]
        self.V = [(v - c) * size / (hi - lo).max()]; return self

    def obj(self, name, bevel=.004, coll=None, seg=2):
        me = bpy.data.meshes.new(name); me.from_pydata(self.verts().tolist(), [], self.F)
        for m in self.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', self.MI)
        me.polygons.foreach_set('use_smooth', [True] * len(self.F))
        me.validate(); me.update(); me.set_sharp_from_angle(angle=math.radians(38))
        o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
        if bevel:
            b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(38); b.use_clamp_overlap = True
        return o


# ---------------------------------------------------------------- materials
TONE = [None, 0.0]   # hidden objects are pulled towards the scene's own tone so they sit in it


def rgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    if TONE[0]:
        q = [int(TONE[0][i:i + 2], 16) / 255 for i in (1, 3, 5)]; g = sum(c) / 3; f = TONE[1]
        c = [(x * .72 + g * .28) * (1 - f) + y * f for x, y in zip(c, q)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def mix(a, b, f): return tuple(x * (1 - f) + y * f for x, y in zip(a, b))


class N:
    """tiny node helper"""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        try: self.m.use_nodes = True
        except Exception: pass
        self.nt = self.m.node_tree
        self.b = next(n for n in self.nt.nodes if n.type == 'BSDF_PRINCIPLED')
        self.co = self.nt.nodes.new('ShaderNodeTexCoord')

    def new(self, typ, inp=None, **kw):
        n = self.nt.nodes.new('ShaderNode' + typ)
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in (inp or {}).items():
            if isinstance(v, bpy.types.NodeSocket): self.nt.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n

    def set(self, **kw):
        for k, v in kw.items():
            s = self.b.inputs[k.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket): self.nt.links.new(v, s)
            else: s.default_value = v

    def coord(self, scale=(1, 1, 1)):
        return self.new('Mapping', {'Vector': self.co.outputs['Object'], 'Scale': scale}).outputs[0]

    def noise(self, scale, detail=4, stretch=(1, 1, 1), rough=.6, dist=0):
        return self.new('TexNoise', {'Vector': self.coord(stretch), 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]

    def ramp(self, fac, stops):
        n = self.new('ValToRGB', {'Fac': fac}); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = c if len(c) == 4 else (*c, 1)
        return n.outputs[0]

    def rng(self, v, a, b, lo=.3, hi=.7): return self.new('MapRange', {0: v, 1: lo, 2: hi, 3: a, 4: b}).outputs[0]

    def bump(self, h, strength=.2, dist=.01):
        self.set(Normal=self.new('Bump', {'Height': h, 'Strength': strength, 'Distance': dist}).outputs['Normal'])


def _cached(fn):
    def w(*a):
        k = (fn.__name__, *TONE) + a
        if k not in _mats: _mats[k] = fn(*a)
        return _mats[k]
    return w


@_cached
def wood(dark='#3a2114', light='#8a5a34', gloss=.45, scale=1):
    n = N('wood'); g = n.noise(9 * scale, 6, (6, 1, 6), .62, 1.2); f = n.noise(60 * scale, 3, (8, .6, 8))
    c = n.ramp(g, [(.32, rgb(dark)), (.52, mix(rgb(dark), rgb(light), .6)), (.7, rgb(light))])
    c2 = n.new('Mix', {0: n.rng(f, .0, .45), 6: c, 7: rgb(dark)}, data_type='RGBA').outputs[2]
    n.set(Base_Color=c2, Roughness=n.rng(g, gloss + .12, gloss - .08)); n.bump(f, .18, .004); return n.m


@_cached
def metal(col='#b88a3e', rough=.28, tarnish='#3c2d18', amt=.35):
    n = N('metal'); g = n.noise(7, 6, (1, 1, 1), .65); s = n.noise(90, 2, (1, 7, 1))
    c = n.ramp(g, [(.38, mix(rgb(col), rgb(tarnish), amt)), (.62, rgb(col))])
    n.set(Base_Color=c, Metallic=1.0, Roughness=n.rng(g, rough + .22, rough - .04)); n.bump(s, .05, .002); return n.m


def brass(): return metal('#c0903a', .24, '#4b3417', .55)
def steel(): return metal('#b4b8ba', .26, '#5a5f60', .5)
def iron(): return metal('#4a4a4a', .45, '#231d19', .7)
def copper(): return metal('#b8683f', .27, '#3f5a4c', .45)
def silver(): return metal('#d4d2cb', .18, '#6b675f', .4)
def rust(): return metal('#7a4526', .65, '#2e1a11', .8)


@_cached
def paint(col, chip='#5b4a3a', amt=.42, rough=.4):
    n = N('paint'); g = n.noise(11, 8, (1, 1, 1), .72); h = n.noise(3, 3)
    c = n.ramp(g, [(amt - .03, rgb(chip)), (amt, rgb(col))])
    c = n.new('Mix', {0: n.rng(h, .0, .35), 6: c, 7: mix(rgb(col), (0.02, .015, .01, 1), .6)}, data_type='RGBA').outputs[2]
    n.set(Base_Color=c, Roughness=n.rng(g, .75, rough)); n.bump(n.ramp(g, [(amt - .03, (0, 0, 0)), (amt, (1, 1, 1))]), .35, .004); return n.m


@_cached
def plain(col, rough=.45, coat=0.0):
    n = N('plain'); g = n.noise(14, 4)
    n.set(Base_Color=n.ramp(g, [(.3, mix(rgb(col), (0.01, .01, .01, 1), .28)), (.65, rgb(col))]), Roughness=n.rng(g, rough + .12, rough - .05), Coat_Weight=coat, Coat_Roughness=.1); return n.m


def ceramic(col): return plain(col, .25, .8)
def rubber(col='#1d1d1d'): return plain(col, .7)


@_cached
def cloth(col, sc=140):
    n = N('cloth'); w = n.new('TexWave', {'Vector': n.coord(), 'Scale': sc / 6, 'Distortion': 2.0, 'Detail': 2}).outputs[1]; g = n.noise(6, 5)
    n.set(Base_Color=n.ramp(g, [(.3, mix(rgb(col), (0.01, .01, .01, 1), .4)), (.7, rgb(col))]), Roughness=.92, Sheen_Weight=.35, Sheen_Roughness=.5); n.bump(w, .35, .004); return n.m


@_cached
def leather(col):
    n = N('leather'); v = n.new('TexVoronoi', {'Vector': n.coord(), 'Scale': 70}).outputs[0]; g = n.noise(5, 6)
    n.set(Base_Color=n.ramp(g, [(.3, mix(rgb(col), (0.01, .008, .005, 1), .55)), (.7, rgb(col))]), Roughness=n.rng(g, .6, .38)); n.bump(v, .2, .003); return n.m


@_cached
def paper(col='#e6d9b8'):
    n = N('paper'); g = n.noise(4, 6, (1, 1, 1), .7)
    n.set(Base_Color=n.ramp(g, [(.3, mix(rgb(col), rgb('#8a6a3c'), .5)), (.55, rgb(col))]), Roughness=.85); n.bump(g, .15, .004); return n.m


@_cached
def glass(col='#dfeee9', rough=.03, ior=1.45):
    n = N('glass'); n.set(Base_Color=rgb(col), Roughness=rough, Transmission_Weight=1.0, IOR=ior)
    g = n.noise(5, 2); n.bump(g, .08, .01); return n.m


@_cached
def tint(col, alpha=.25):
    """thin window/dial glass: cheap, no caustic darkness"""
    n = N('tint'); n.set(Base_Color=rgb(col), Roughness=.05, Alpha=alpha); return n.m


@_cached
def glow(col, power=5.0):
    n = N('glow'); n.set(Base_Color=rgb(col), Emission_Color=rgb(col), Emission_Strength=power); return n.m


@_cached
def ink(col='#16130f'):
    n = N('ink'); n.set(Base_Color=rgb(col), Roughness=.6); return n.m


@_cached
def stone(a='#4a4a48', b='#7d776c', sc=5, bump=.5):
    n = N('stone'); g = n.noise(sc, 9, (1, 1, 1), .7); f = n.noise(sc * 9, 5)
    n.set(Base_Color=n.ramp(g, [(.3, rgb(a)), (.68, rgb(b))]), Roughness=n.rng(g, .95, .6)); n.bump(f, bump, .012); return n.m


@_cached
def brick(a='#6a3627', b='#3d2019', mortar='#5b5247', sc=3.2, wet=.75, xz=1):
    n = N('brick'); co = n.new('Mapping', {'Vector': n.co.outputs['Object'], 'Rotation': (math.radians(90), 0, 0) if xz == 1 else (math.radians(90), 0, math.radians(90)) if xz == 2 else (0, 0, 0)}).outputs[0]
    if xz == 2:
        s = n.new('SeparateXYZ', {0: n.co.outputs['Object']}); co = n.new('CombineXYZ', {0: s.outputs[1], 1: s.outputs[2], 2: s.outputs[0]}).outputs[0]
    if xz == 1:
        s = n.new('SeparateXYZ', {0: n.co.outputs['Object']}); co = n.new('CombineXYZ', {0: s.outputs[0], 1: s.outputs[2], 2: s.outputs[1]}).outputs[0]
    k = n.new('TexBrick', {'Vector': co, 'Color1': rgb(a), 'Color2': rgb(b), 'Mortar': rgb(mortar), 'Scale': sc, 'Mortar Size': .018, 'Mortar Smooth': .3, 'Bias': -.1})
    g = n.noise(3, 8, (1, 1, 1), .7); f = n.noise(40, 4)
    c = n.new('Mix', {0: n.rng(g, .7, .0), 6: k.outputs[0], 7: (0.02, .017, .014, 1)}, data_type='RGBA').outputs[2]
    n.set(Base_Color=c, Roughness=n.rng(g, .95, wet))
    h = n.new('Math', {0: k.outputs[1], 1: -1.0}, operation='MULTIPLY').outputs[0]
    h2 = n.new('Math', {0: h, 1: n.rng(f, 0, .35)}, operation='ADD').outputs[0]; n.bump(h2, .6, .015); return n.m


@_cached
def plaster(a='#2c4a4a', b='#1c3437', rough=.7):
    n = N('plaster'); g = n.noise(1.6, 9, (1, 1, 1), .72); f = n.noise(24, 5)
    n.set(Base_Color=n.ramp(g, [(.3, rgb(b)), (.6, rgb(a)), (.78, mix(rgb(a), rgb('#a99b7c'), .35))]), Roughness=n.rng(g, .9, rough)); n.bump(f, .25, .008); return n.m


# ---------------------------------------------------------------- render set-up
def setup(w, h, spp=96, exposure=0.45, look='AgX - Medium High Contrast', transparent=False):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 7; c.transparent_max_bounces = 10
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.film_transparent = transparent; s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except Exception: pass
    s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = False
    s.render.threads_mode = 'AUTO'
    return s


def world(col, power):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = rgb(col); b.inputs[1].default_value = power


def light(kind, loc, power, col, size=.5, target=None, spot=60):
    from mathutils import Vector
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = rgb(col)[:3]
    if kind == 'AREA': d.size = size
    elif kind != 'SUN': d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = .6
    o = bpy.data.objects.new('l', d); o.location = loc
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o); return o


def camera(loc, target, lens=35, sensor=36):
    from mathutils import Vector
    d = bpy.data.cameras.new('c'); d.lens = lens; d.sensor_width = sensor; d.sensor_fit = 'VERTICAL'; d.sensor_height = sensor
    o = bpy.data.objects.new('c', d); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o


def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
