"""Place hidden objects, verify them on the ID mask, render.
  build_scene.py place  <scene> <arr>        -> build/<scene>_<arr>.json + .mask.npy (iterates until objects pass)
  build_scene.py render <scene> <arr|clean> [w spp threads]  -> build/<scene>_<arr>.png"""
import sys, os, json, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import items, scenes
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view as wcv
from shapely.geometry import MultiPoint, box
from PIL import Image, ImageDraw
B = os.path.join(HERE, 'build'); os.makedirs(B, exist_ok=True)
W, H = 1536, 2048; MW, MH = W // 2, H // 2
TARGET = 52; MIN_VIS = .42
MAX_CSS_W = 1800                      # width of the scene in css px at maximum zoom (src/stage.ts uses the same value)
MIN_THIN = 24.8 * MW / MAX_CSS_W      # short side of the visible part, oriented, in mask px -> at least 24 css px

WALLROT = {'b': 0, 'l': 90, 'r': -90}
def build_room(n): reset(); R = scenes.SCENES[n][0](); bpy.context.view_layer.update(); return R

def build_item(n, id, seed):
    TONE[:] = [scenes.SCENES[n][3], .24]
    try: return items.build(id, random.Random(seed), scale=scenes.SCENES[n][2])
    finally: TONE[:] = [None, 0.0]

def hull(v, M): p = v @ M[:3, :3].T + M[:3, 3]; return p

class Placer:
    def __init__(s, name, arr, salt=''):
        s.name, s.arr = name, arr; s.rnd = random.Random(f'{name}{arr}{salt}'); s.R = build_room(name); s.fac = scenes.SCENES[name][2]
        setup(MW, MH, 1); s.objs, s.meta, s.foot = {}, {}, {}; s.nmask = len([o for o in bpy.data.objects])
        for d in s.R.surf: d['blk'] = [box(a, c, b, e) for a, b, c, e in d['blocks']] + d.get('polys', [])
    def verts(s, o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)
    def make(s, id, seed): o = build_item(s.name, id, seed); s.objs[id] = o; s.meta[id] = dict(seed=seed); return o
    def project(s, p): c = bpy.context.scene.camera; q = wcv(bpy.context.scene, c, Vector(p)); return q.x, 1 - q.y
    def try_place(s, id, tries=260):
        o = s.objs[id]; r = s.rnd; d = items.LIB.get(id) or items.EV[id]; v = s.verts(o); vs = v[:: max(1, len(v) // 400)]; best = None; modes = d['modes']
        opts = [q for q in s.R.surf if (q['k'] == 'flat' and modes != 'l') or (q['k'] == 'wall' and 'w' in modes) or (q['k'] == 'lean' and 'l' in modes)]
        if id in items.EV: opts = [q for q in opts if q['k'] == 'flat']
        if not opts: return False
        got = 0
        for _ in range(tries):
            q = r.choices(opts, [x['w'] * (2.2 if x['k'] == 'lean' and modes == 'l' else 1) for x in opts])[0]; u = r.uniform(q['x0'], q['x1'])
            if q['k'] == 'flat':
                w = r.uniform(q['y0'], q['y1']); a = r.uniform(-48, 48) if 'f' in modes else r.uniform(0, 360); M = t(u, w, q['z'], 0, 0, a); p = hull(vs, M)
                if p[:, 2].max() > q['z'] + q['h']: continue
                f = MultiPoint(p[:, :2]).convex_hull; bnd = box(q['x0'] - .05, q['y0'] - .05, q['x1'] + .05, q['y1'] + .05)
            elif q['k'] == 'wall':
                w = r.uniform(q['y0'], q['y1']); loc = {'b': (u, q['c'], w), 'l': (q['c'], u, w), 'r': (q['c'], u, w)}[q['side']]; M = t(*loc, 90, 0, WALLROT[q['side']]) @ t(rz=r.uniform(-35, 35)); p = hull(vs, M)
                f = MultiPoint(p[:, [0, 2]] if q['side'] == 'b' else p[:, [1, 2]]).convex_hull; bnd = box(q['x0'], q['y0'], q['x1'], q['y1'])
            else:
                tl = r.uniform(7, 14); loc = {'b': (u, q['c'], q['z']), 'l': (q['c'], u, q['z']), 'r': (q['c'], u, q['z'])}[q['side']]; M = t(*loc, 0, 0, WALLROT[q['side']]) @ t(rx=90 - tl) @ t(rz=r.uniform(-5, 5)); p = hull(vs, M)
                sh = t(0, 0, q['z'] - p[:, 2].min()); M = sh @ M; p = hull(vs, M); ax = 1 if q['side'] == 'b' else 0; lim = q['c']; e = (p[:, ax].max() - lim) if q['side'] in 'br' else (p[:, ax].min() - lim); mv = [0, 0, 0]; mv[ax] = -e; M = t(*mv) @ M; p = hull(vs, M)
                f = MultiPoint(p[:, [0, 2]] if q['side'] == 'b' else p[:, [1, 2]]).convex_hull; bnd = None
            if bnd is not None and f.difference(bnd).area > .02 * f.area + 1e-6: continue
            if any(f.intersects(b) for b in q.get('blk', [])): continue
            if any(f.intersection(g).area > .015 * min(f.area, g.area) for k, (g, qq) in s.foot.items() if qq is q and k != id): continue
            P = [s.project(x) for x in p[:: max(1, len(p) // 24)]]; xs, ys = [a for a, b in P], [b for a, b in P]
            if min(xs) < .025 or max(xs) > .975 or min(ys) < .03 or max(ys) > .965: continue
            c = (sum(xs) / len(xs), sum(ys) / len(ys)); near = min([math.hypot((c[0] - m['c'][0]) * .75, c[1] - m['c'][1]) for k, m in s.meta.items() if k != id and 'c' in m] or [1])
            if best is None or near > best[0]: best = (near, M, f, q, c)
            got += 1
            if got >= 7: break
        if not best: return False
        _, M, f, q, c = best; o.matrix_world = Matrix(M.tolist()); s.foot[id] = (f, q); s.meta[id].update(M=M.tolist(), c=c, surf=s.R.surf.index(q)); return True
    def mask(s):
        ov = {}; ids = list(s.objs); sc = bpy.context.scene; bpy.context.view_layer.update()
        def em(i):
            m = bpy.data.materials.new('id'); 
            try: m.use_nodes = True
            except Exception: pass
            nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (i / 255, 0, 0, 1); out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], out.inputs[0]); return m
        blk = em(0); saved = []
        for o in bpy.data.objects:
            if o.type == 'LIGHT' or o.get('nomask'): saved.append((o, None, o.hide_render)); o.hide_render = True
            elif o.type == 'MESH' and 'mask0' not in o: 
                saved.append((o, list(o.data.materials), o.hide_render)); m = em(ids.index(o.name) + 1) if o.name in ids else blk; tr = o.name not in ids
                for i in range(len(o.data.materials)):
                    if tr and o.data.materials[i] and o.data.materials[i].name.startswith('tint'): o.data.materials[i] = s.clear(); continue
                    o.data.materials[i] = m
        c = sc.cycles; keep = (c.samples, c.use_denoising, c.max_bounces, c.pixel_filter_type, c.filter_width, sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure)
        c.samples = 1; c.use_denoising = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.transparent_max_bounces = 16
        sc.view_settings.look = 'None'; sc.view_settings.view_transform = 'Raw'; sc.view_settings.exposure = 0; sc.render.dither_intensity = 0; sc.render.image_settings.file_format = 'PNG'; w = sc.world; sc.world = None
        f = os.path.join(B, f'{s.name}_{s.arr}_id.png'); render(f); im = np.array(Image.open(f).convert('RGB'))[:, :, 0]; os.remove(f)
        c.samples, c.use_denoising, c.max_bounces, c.pixel_filter_type, c.filter_width = keep[:5]; sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = keep[5:]; sc.world = w
        for o, ms, h in saved:
            o.hide_render = h
            if ms:
                for i, m in enumerate(ms): o.data.materials[i] = m
        return im, ids
    def clear(s):
        if not hasattr(s, '_clr'): m = bpy.data.materials.new('clr'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeBsdfTransparent'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); s._clr = m
        return s._clr
    def solo(s, id):
        o = s.objs[id]; v = s.verts(o); M = np.array(o.matrix_world); p = v @ M[:3, :3].T + M[:3, 3]; cam = bpy.context.scene.camera; C = np.array(cam.matrix_world.inverted()); q = p @ C[:3, :3].T + C[:3, 3]
        fy = cam.data.lens / cam.data.sensor_height * MH; X = MW / 2 + q[:, 0] / -q[:, 2] * fy; Y = MH / 2 - q[:, 1] / -q[:, 2] * fy; im = Image.new('1', (MW, MH)); d = ImageDraw.Draw(im)
        for f in o.data.polygons: d.polygon([(X[i], Y[i]) for i in f.vertices], fill=1)
        return np.array(im)
    def check(s, im, ids):
        res = {}
        for i, id in enumerate(ids):
            m = im == i + 1; a = int(m.sum()); full = int(s.solo(id).sum())
            if a < 30: res[id] = dict(vis=0, px=0, area=a); continue
            ys, xs = np.nonzero(m); pts = np.stack([xs, ys], 1).astype(float); pts -= pts.mean(0); w, V = np.linalg.eigh(np.cov(pts.T)); e = pts @ V; ext = np.percentile(e, 99, axis=0) - np.percentile(e, 1, axis=0); bb = min(xs.max() - xs.min(), ys.max() - ys.min()) + 1
            res[id] = dict(vis=round(min(1, a / max(full, 1)), 3), px=int(bb), thin=round(float(min(ext)), 1), area=a, bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
        return res
    def ok(s, r): return r['vis'] >= MIN_VIS and r.get('thin', 0) >= MIN_THIN and r['area'] >= 260
    def run(s):
        ev = scenes.SCENES[s.name][1]; pxm = s.fac * (200 if s.name in ('hotshop', 'office', 'boathouse') else 325); mx = scenes.SCENES[s.name][4]
        lib = [i for i in items.LIB if items.LIB[i]['size'] <= mx and items.short_side(i) * pxm >= MIN_THIN * 1.12]; print('eligible', len(lib), 'too small/big here:', [i for i in items.LIB if i not in lib]); s.rnd.shuffle(lib); s.make(ev, 1); assert s.try_place(ev, 4000), 'evidence has no place'
        order = sorted(lib[:TARGET + 6], key=lambda k: -items.LIB[k]['size']); rest = lib[TARGET + 6:]
        for id in order:
            s.make(id, s.rnd.randrange(10 ** 6))
            if not s.try_place(id): s.drop(id)
        best = {}
        for it in range(18):
            im, ids = s.mask(); res = s.check(im, ids); bad = [i for i in ids if not s.ok(res[i])]; print('iter', it, len(ids), 'placed; failing', len(bad), bad, flush=True)
            if it < 4:      # fully exposed objects: look for a spot where something covers part of them
                easy = [i for i in ids if i not in bad and res[i]['vis'] > .93 and i != ev]; s.rnd.shuffle(easy); bad += easy[:int(len(easy) * .55)]
            if not bad and len(ids) >= TARGET: break
            if it >= 8 and ev not in bad: break
            for id in bad:
                s.foot.pop(id, None); s.meta[id].pop('c', None)
                if not s.try_place(id): s.drop(id)
            while len(s.objs) < TARGET + 2 and rest:
                id = rest.pop(); s.make(id, s.rnd.randrange(10 ** 6))
                if not s.try_place(id): s.drop(id)
        for id in [i for i in ids if not s.ok(res[i])]: assert id != ev, 'evidence hidden'; s.drop(id)
        im, ids = s.mask(); res = s.check(im, ids); assert all(s.ok(res[i]) for i in ids), [i for i in ids if not s.ok(res[i])]; assert all('M' in s.meta[i] for i in ids), 'unplaced object'
        for id in ids: s.meta[id].update(res[id])
        np.save(os.path.join(B, f'{s.name}_{s.arr}.mask.npy'), im); json.dump(dict(scene=s.name, arr=s.arr, evidence=ev, ids=ids, items=s.meta), open(os.path.join(B, f'{s.name}_{s.arr}.json'), 'w'), indent=0)
        print('FINAL', s.name, s.arr, len(ids), 'mean vis', round(sum(r['vis'] for r in res.values()) / len(res), 2), 'partly covered', sum(r['vis'] < .9 for r in res.values()), 'min vis', min(r['vis'] for r in res.values()), 'min short side css px', round(min(r['thin'] for r in res.values()) * MAX_CSS_W / MW, 1))
    def drop(s, id): assert id not in items.EV, 'evidence has no place'; o = s.objs.pop(id); s.meta.pop(id); s.foot.pop(id, None); bpy.data.objects.remove(o)

if __name__ == '__main__':
    cmd, name, arr = sys.argv[1:4]
    if cmd == 'place':
        for salt in ('', 'x', 'y', 'z', 'q', 'r', 's', 'u', 'v'):
            try: Placer(name, arr, salt).run(); break
            except AssertionError as e: print('retry', e, flush=True)
        else: sys.exit('no valid arrangement')
    else:
        w = int(sys.argv[4]) if len(sys.argv) > 4 else W; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 96; build_room(name); setup(w, w * 4 // 3, spp)
        if arr != 'clean':
            J = json.load(open(os.path.join(B, f'{name}_{arr}.json')))
            for id in J['ids']: m = J['items'][id]; o = build_item(name, id, m['seed']); o.matrix_world = Matrix(m['M'])
        if len(sys.argv) > 6: bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = int(sys.argv[6])
        render(os.path.join(B, f'{name}_{arr}{"" if w == W else "_lo"}.png'))
