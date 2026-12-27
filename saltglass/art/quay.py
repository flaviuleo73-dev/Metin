"""Quay at night: two photographs with five differences, plus the title picture.
quay.py photo_a|photo_umbrella|photo_scarf|photo_satchel|title out.png w h spp [threads]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import *; import scenes
from mathutils import Matrix, Vector
kind, out, w, h, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); reset(); scenes.R0 = random.Random(5); B = kind != 'photo_a'; title = kind == 'title'
world('#1d3b4a', .55); P = [wood(*GREY, .4), wood('#2b2824', '#5d554a', .4), wood('#3a342c', '#7a6d5a', .4)]
put(lambda g: g.sheet(plain('#12313c', .07, 1), lambda u, v: ((u - .5) * 40, v * 40 - 8, -.55 + .015 * math.sin(u * 160 + v * 50) + .012 * math.sin(v * 210 + 5 * math.sin(u * 30))), 160, 200), bevel=0)
put(planks(P, 34, 2.6, 9, .08), 0, .6); [put(lambda g: g.cyl(wood(*DARK, .5), .11, 1.1), x, -.75, -.9) for x in (() if title else (-4, -2.4, -.8, .8, 2.4, 4))]
put(lambda g: g.sheet(plain('#1b2a30', .9), lambda u, v: ((u - .5) * 60, 30, -1 + v * (2.2 + 1.6 * math.sin(u * 7) + .5 * math.sin(u * 23))), 80, 3)); put(lambda g: (g.lathe(plain('#5c6a68', .8), [(.5, 0), (.36, 4.2), (.5, 4.3), (.5, 4.5), (.3, 4.6), (.3, 5.2), (0, 5.8)], None, 20)), 6 if not title else 2.6, 26, .4)
if not title:
    bw = brick('#5d3428', '#3a2119', '#4f4840', 2.6, .6, 1); put(lambda g: (g.box(bw, 5.2, .3, 4.2), g.box(wood(*DARK), 5.5, .5, .12, t(0, 0, 4.2))), -1.4, 2.2, 0, bevel=0); put(planks([wood(*GREY), wood('#2b2824', '#5d554a')], 14, 2.7, 2.6), 2.6, 2.0, 1.35, 90)
    put(lambda g: g.pri(wood(*DARK), [(-1.5, 0), (1.5, 0), (0, .8)], .3, t(0, .15, 0, 90)), 2.6, 2.05, 2.7); put(lambda g: (g.box(wood('#1c2c2c', '#35504e'), .95, .06, 1.9), g.sph(brass(), .04, t(.36, -.05, .95))), 2.6, 1.96)
    for x, z, lit in ((-2.9, 2.5, 0), (-1.4, 2.5, not B), (.2, 2.5, 0), (-2.9, .9, 0), (.2, .9, 0)):
        put(lambda g: (g.box(glow('#ffc46a', 2.6) if lit else plain('#0c1c22', .1, 1), .8, .02, 1.05), [g.box(wood(*OAK), .04, .06, 1.05, t(a)) for a in (-.4, 0, .4)], [g.box(wood(*OAK), .84, .06, .04, t(0, 0, a)) for a in (0, .5, 1.03)]), x, 2.02, z)
        if lit: put(lambda g: (g.sph(ink('#1a0f08'), .1, t(0, 0, .55), (1, .3, 1.2)), g.pri(ink('#1a0f08'), spline([(-.22, 0), (-.2, .32), (0, .45), (.2, .32), (.22, 0)], 4), .02, t(0, .01, .0, 90))), x + .18, 1.985, z + .03); light('AREA', (x, 1.8, z + .5), 25, '#ffc46a', .8, (x, -1, .5))
    put(lambda g: g.box(paint('#1f4a4c', '#8a6a44'), 2.4, .05, .4), -1.4, 2.02, 1.98); put(lambda g: g.txt(plain('#e2c98a'), 'WRENLOW GLASS', .28, t(0, 0, 0, 90)), -1.4, 1.99, 2.18); put(lambda g: (g.box(wood('#2a1a10', '#5b3a22'), 1.0, .06, 1.75), g.box(iron(), 1.0, .08, .05, t(0, 0, .5))), -1.4, 2.0)
    put(crate(.8, .7, .6, PINE, False, 'WRENLOW'), -3.3, .9, 0, 0, 0, 12); put(crate(.7, .6, .5, PINE, False), -2.5, 1.2, 0, 0, 0, -8); 
    if not B: put(crate(.55, .5, .42, PINE, False), -3.2, .95, .61, 0, 0, -14)
    put(barrel(.3, .8), .9, 1.6); put(barrel(.3, .8), 1.45, 1.75); put(net(1.4, .8, 14, .15), 3.4, 1.8, 2.3, bevel=0)
    put(lambda g: (g.box(iron(), .04, .5, .04, t(0, -.2)), g.lathe(brass(), [(.1, -.42), (.12, -.4), (.12, -.38)], t(0, -.42)), g.lathe(glow('#ffb54a', 7) if B else plain('#2a3436', .2, .5), [(.08, -.38), (.09, -.2), (.06, -.12)], t(0, -.42)), g.lathe(brass(), [(.1, -.12), (.03, -.02), (0, 0)], t(0, -.42))), 1.75, 1.95, 2.3)
    if B:
        light('POINT', (1.75, 1.45, 1.95), 90, '#ffb54a', .1)
        def boat(g):
            m = paint('#8a3426', '#8a6a44'); f = lambda s: lambda u, v: ((u - .5) * 2.8 * (1 + .06 * v), s * .5 * math.sin(math.pi * (u * .92 + .04)) ** .55 * (.35 + .65 * v ** .6), .5 * v + .16 * (2 * u - 1) ** 4)
            for s in (-1, 1): g.sheet(m, f(s), 40, 10, None, .02); g.tube(wood(*PINE), [f(s)(u / 30, 1) for u in range(31)], .03)
            [g.box(wood(*PINE), .25, .9, .04, t(x, 0, .36)) for x in (-.6, .5)]
        put(boat, -.2, -1.6, -.62, 0, 0, 4)
        ex = kind[6:]; k = cloth('#141a1c'); k2 = cloth('#241c18')
        def figure(g):
            g.lathe(k, spline([(.27, .18), (.24, .5), (.2, .95), (.25, 1.3), (.2, 1.46), (.08, 1.52)], 5), t(s=(1, .75, 1))); g.sph(plain('#6b4a38'), .12, t(0, -.01, 1.64), (.9, 1, 1.15)); g.lathe(k2, [(.25, 1.68), (.25, 1.7), (.13, 1.71), (.13, 1.86), (0, 1.88)]); [g.tube(k, [(s * .22, 0, 1.38), (s * .32, -.02, 1.08), (s * .27, -.14, .85)], [.075, .065, .05]) for s in (-1, 1)]; [g.box(ink(), .11, .28, .2, t(s * .1, -.03)) for s in (-1, 1)]
            if ex == 'umbrella': g.tube(steel(), [(.3, -.16, .75), (.36, -.2, 1.5), (.42, -.22, 2.25)], .014); g.sph(plain('#0f1214', .35, .4), .62, t(.41, -.21, 1.9, 0, 4), (1, 1, .55), 16, 0); [g.sph(steel(), .015, t(.41, -.21, 2.26), n=8)]
            if ex == 'scarf': c = cloth('#b8a888'); [g.tor(c, .13, .05, t(0, -.01, 1.47 + i * .05)) for i in range(2)]; g.tube(c, spline([(.1, -.12, 1.48), (.25, -.24, 1.3), (.45, -.2, 1.2), (.62, -.24, 1.22)], 5), [.05, .07, .07], flat=.4); g.tube(c, [(-.04, -.16, 1.45), (-.08, -.24, 1.15), (-.06, -.26, .9)], [.05, .06, .06], flat=.4)
            if ex == 'satchel': c = plain('#a58a58', .9); g.box(c, .42, .16, .34, t(.3, -.14, .72, 0, 6)); g.box(plain('#8a6e40', .9), .44, .03, .2, t(.31, -.24, .87, 0, 6)); g.tube(c, [(.36, -.14, 1.05), (.1, -.24, 1.35), (-.17, -.08, 1.5), (-.1, .16, 1.4), (.3, .1, 1.05)], .024)
        put(figure, .62, .1, 0, 0, 0, -25)
    light('AREA', (-5, -7, 6), 420, '#7fb4cc', 4, (0, 1, 1)); light('AREA', (5, -4, 5), 160, '#9fc4d0', 3, (1, 1, .5)); camera((0, -9.2, 2.5), (-.2, 1, 1.25), 60)
    s = bpy.context.scene
    from bpy_extras.object_utils import world_to_camera_view as wcv
    setup(w, h, spp, 1.55); bpy.context.view_layer.update()
    if kind == 'photo_umbrella': print('REGIONS', json.dumps({k: [round(wcv(s, s.camera, Vector(p)).x, 3), round(1 - wcv(s, s.camera, Vector(p)).y, 3)] for k, p in dict(window=(-1.4, 2, 3), crate=(-3.2, .95, .85), lamp=(1.75, 1.5, 2.1), boat=(-.2, -1.6, -.3), figure=(.7, .1, 1.05)).items()}))
else:
    # title: the numbered float on the wet quay
    m = tint('#1f6e66', .34); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = 1; b.inputs['Emission Color'].default_value = rgb('#2f9080'); b.inputs['Emission Strength'].default_value = .12
    rp = plain('#8d7044', .95)
    def ball(g):
        g.sph(m, .62, n=64); g.sph(m, .1, t(0, 0, .62), (1, 1, .5)); g.txt(glow('#ffbe62', 7), '6', .62, t(0, .06, 0, 90), .05); 
        for a, bb in ((62, 20), (62, 80), (62, 140), (0, 0)):
            T = t(rx=a, rz=bb); g.tube(rp, [tuple((T @ np.array([.635 * math.cos(q), .635 * math.sin(q), 0, 1]))[:3]) for q in np.linspace(0, 6.283, 60, endpoint=False)], .021, closed=True, n=8)
    put(planks(P, 34, 2.6, 9, .08), 0, -1.99); put(ball, .0, -.05, .63, 0, 0, 8, 0); light('POINT', (0, -.05, .63), 9, '#ffb45a', .15); put(shards(26, .7), .1, -.1); put(shards(14, .6, '#c98a2c'), -.5, -.3)
    put(marker(1), .82, -.22, 0, 0, 0, -18); put(tape((-3, 1.4, 1.0), (3, 1.2, 1.15), .12, .12)); [put(lambda g: g.cyl(wood(*OAK), .12, .75), x, 1.35, 0) for x in (-1.35, 1.5)]
    put(lambda g: g.tube(rp, spline([(.75 + .28 * math.cos(i * .5) + .01 * i, .75 + .22 * math.sin(i * .5), .03 + .002 * i) for i in range(48)], 3), .032, n=8))
    pd = plain('#0c1a1e', .02, 1); put(lambda g: [g.pri(pd, spline([(x + R * 1.7 * math.cos(a) * (1 + .25 * math.sin(3 * a + x)), y + R * math.sin(a) * (1 + .2 * math.cos(2 * a))) for a in np.linspace(0, 6.283, 14, endpoint=False)], 4, True), .002, t(0, 0, .002)) for x, y, R in ((-.75, -.35, .22), (.7, .35, .3), (-.4, .75, .28), (.25, -.55, .13))], bevel=0)
    light('AREA', (-3, -2.4, 3.4), 190, '#ffc68a', 1.2, (0, 0, .5)); light('AREA', (3.4, 2, 3), 330, '#7fc0dc', 1.8, (0, 0, .4)); light('AREA', (0, 6, 5), 500, '#6fa8bc', 5, (0, 12, 0)); camera((0, -3.9, 1.75), (0, .3, 1.22), 34); setup(w, h, spp, .8)
if len(sys.argv) > 6: bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = int(sys.argv[6])
render(out)
