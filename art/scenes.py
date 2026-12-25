"""The locations. Each builder returns anchors {name: world position} the game uses to place live effects."""
from rooms import *

def study(portrait='edmund'):
    pap = wallpaper((.030, .012, .010), (.10, .042, .020)); wd = wood((.075, .026, .011)); H_ = 3.5; W = 6.4; D = 5.6
    f = floor(W, D + 3, parquet(), -3); ceiling(W, D + 3, H_, -3, beams=6); rug((.35, 3.35, 0), 3.3, 2.5, 'rug', math.pi / 2)
    wall((W / 2, D), (-W / 2, D), H_, pap, wd, holes=[(W / 2 - 1.37, W / 2 - .13, 0, .92)]); wall((-W / 2, D), (-W / 2, -3), H_, pap, wd, holes=[(.60, 2.0, .75, 3.0)]); wall((W / 2, -3), (W / 2, D), H_, pap, wd)
    an = fireplace(.75, D, 190); box((2.3, .10, 2.2), (.75, D - .03, 2.35), wd, bev=.01); frame(.75, 2.24, .92, 1.16, D - .09, portrait)
    light('SPOT', (.75, D - 1.15, 3.3), 60, WARM, .05, (.75, D - .2, 2.1), 'key', spot=48)
    window(-W / 2, D - 1.30, 1.4, .75, 3.0, math.pi / 2, velvet((.10, .008, .010)), 1100)
    bookcase(-1.55, D - .2, 1.75, 2.85, rows=7, seed=3); bookcase(2.62, D - .2, 1.05, 2.85, rows=7, seed=9)
    desk((-1.95, 3.05, 0), .35); banker_lamp((-2.25, 3.25, .795), 12, rot=.35); sheets((-1.80, 2.95, .796), 5, 2); books_flat((-1.42, 3.38, .795), 3, 4); 
    an['smoke'] = (.75, D - .1, .5); candelabra((.05, D - .17, 1.215), 2.6); an['c1'] = (.05, D - .17, 1.215 + .42 + .15); an['c0'] = (-.10, D - .17, 1.215 + .47); an['c2'] = (.20, D - .17, 1.215 + .47)
    lathe([(0, 0), (.06, 0), (.03, .02), (.05, .09), (.09, .2), (.05, .26), (.065, .29), (.06, .29), (0, .2)], (1.45, D - .17, 1.215), marble((.05, .11, .16), (.4, .35, .2), 6), 40); ball(.05, (1.30, D - .18, 1.265), brass())
    armchair((2.28, 3.95, 0), -1.05); shrouded((.55, 3.92, .012), 1.32, linen((.66, .63, .57)))
    # the smashed mantel clock on the rug
    def clock():
        w = wood((.07, .022, .010)); extrude([(-.17, 0), (.17, 0), (.17, .05), (.15, .06), (.15, .20), (.10, .27), (0, .30), (-.10, .27), (-.15, .20), (-.15, .06), (-.17, .05)], .14, w, bev=.008); m = pic('clock', .4); lathe([(.105, -.005), (.118, 0), (.112, .012), (.10, .008)], (0, -.07, .155), brass(.15), 48, (math.pi / 2, 0, 0))
        mesh('dial', [(-.105, -.0725, .05), (.105, -.0725, .05), (.105, -.0725, .26), (-.105, -.0725, .26)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
    group('clock', (-.38, 2.72, .115), (-1.02, .22, .30), clock); r = random.Random(4); g = pane(.25)
    for k in range(34): a, q = r.uniform(0, 6.28), r.uniform(.10, .55); o = mesh('shard', [(0, 0, 0), (r.uniform(.01, .045), r.uniform(-.01, .01), .002), (r.uniform(0, .03), r.uniform(.01, .04), .004)], [(0, 1, 2)], glass()); o.location = (-.38 + math.cos(a) * q, 2.68 + math.sin(a) * q * .7, .022); mod(o, 'SOLIDIFY', thickness=.002)
    light('AREA', (.6, .8, 3.2), 95, WARM, 1.6, (.4, 3.6, 0), 'key'); light('SPOT', (-1.55, D - 1.5, 3.3), 40, WARM, .05, (-1.55, D - .3, 1.6), 'key', spot=62); light('SPOT', (2.6, D - 1.5, 3.3), 30, WARM, .05, (2.6, D - .3, 1.6), 'key', spot=62); an['window'] = (-W / 2, D - 1.30, 1.9)
    camera((.10, -.95, 1.42), (.02, 3.8, 1.13), 27, 4, (.4, 4, .5)); return an

def library():
    wd = wood((.080, .030, .012)); W, D, H_ = 7.2, 7.6, 4.4; floor(W, D + 3, parquet(), -3); ceiling(W, D + 3, H_, -3, beams=7); rug((.2, 3.5, 0), 3.2, 4.6)
    wall((W / 2, D), (-W / 2, D), H_, wallpaper((.012, .028, .022), (.05, .075, .04)), wd, holes=[(1.45, 2.40, 0, 2.18)]); wall((-W / 2, D), (-W / 2, -3), H_, None, wd); wall((W / 2, -3), (W / 2, D), H_, None, wd)
    for i in range(4): bookcase(-W / 2 + .2, D - 1.0 - i * 1.85, 1.75, 3.7, rows=9, rot=math.pi / 2, seed=20 + i, wd=wd); bookcase(W / 2 - .2, D - 1.0 - i * 1.85, 1.75, 3.7, rows=9, rot=-math.pi / 2, seed=30 + i, wd=wd)
    bookcase(-2.45, D - .2, 1.6, 3.7, rows=9, seed=41, wd=wd); bookcase(.42, D - .2, 1.55, 3.7, rows=9, seed=43, wd=wd); bookcase(3.05, D - .2, 1.0, 3.7, rows=9, seed=44, wd=wd)
    # the connecting door, ajar, with the study's firelight behind it
    door(1.675, D, 0, .62, wd=wood((.06, .02, .009))); mesh('void', [(.6, D + 1.6, 0), (3, D + 1.6, 0), (3, D + 1.6, 3), (.6, D + 1.6, 3)], [(0, 1, 2, 3)], wallpaper((.03, .012, .010), (.10, .042, .020))); floor(3, 1.8, parquet(), D).location.x = 1.7
    light('AREA', (2.3, D + 1.3, 1.2), 260, FIRE, .7, (1.4, D - 1.4, .3), 'fire')
    table((-.15, 3.05, 0), 2.5, 1.05, .78, .10); typewriter((-.05, 2.98, .78), .30); banker_lamp((-.92, 3.18, .78), 20, rot=.3); banker_lamp((.90, 3.38, .78), 14, rot=-.1)
    for k in range(3): 
        for q in range(14): sheets((-.55 + k * .0 + .02, 2.76, .781 + q * .0016), 1, q, 'paper', .19, .006)
    sheets((.45, 2.82, .782), 6, 8, 'paper', .18, .09); books_flat((.62, 3.24, .78), 5, 3, .5); books_flat((-.62, 3.34, .78), 3, 6)
    # the owls stand on a side cabinet by the study door
    box((.95, .40, .95), (.62, D - .62, .475), wd, bev=.012); box((1.05, .48, .04), (.62, D - .62, .97), wd, bev=.012); owl((.30, D - .66, .99), 1.45, .15, True); owl((.96, D - .66, .99), 1.45, -.15, False)
    for i in range(9): c = random.Random(i).choice([(.10, .012, .012), (.015, .04, .025), (.09, .045, .018), (.015, .02, .05)]); box((.042, .20, .29), (.44 + i * .046, D - .62, 1.135), leather(c, .5), bev=.004)
    light('SPOT', (.55, D - 2.0, 2.9), 34, WARM, .05, (.60, D - .6, 1.05), 'key', spot=38)
    # rolling ladder
    for s in (-1, 1): box((.05, .07, 3.6), (-W / 2 + .78, 4.6 + s * .22, 1.75), wd, (0, -.20, 0), bev=.008)
    for i in range(10): t = (i + .7) / 10.5; cyl(.017, .44, (-W / 2 + .78 + .36 - t * .72, 4.6, t * 3.5), wd, (math.pi / 2, 0, 0))
    armchair((1.95, 2.35, 0), -.75, leather((.03, .055, .03))); chandelier(0, 4.2, 3.15, .62, 8, 330, 1.2)
    an = {f'c{i}': tuple((.0 + .62 * math.cos(2 * math.pi * i / 8 + .2), 4.2 + .62 * math.sin(2 * math.pi * i / 8 + .2), 3.15 + .175)) for i in range(8)}
    light('AREA', (-3.0, -.5, 3.6), 420, MOON, 1.4, (.5, 5, .6), 'storm', spread=80); an['door'] = (1.675, D, 1.1)
    camera((.42, -.85, 1.46), (.10, 5.0, 1.36), 27, 4.5, (.0, 3.0, .95)); return an

def sapphire(loc, r=.05):
    x, y, z = loc; n = 16; V = [(0, 0, -.62)]; rings = [(.62, -.30, 0), (1, 0, .5), (.985, .05, 0), (.76, .24, .5), (.52, .32, 0)]
    for q, h, o in rings: V += [(q * 1.22 * math.cos((i + o) * 2 * math.pi / n), q * math.sin((i + o) * 2 * math.pi / n), h) for i in range(n)]
    F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for k in range(len(rings) - 1):
        a, b = 1 + k * n, 1 + (k + 1) * n; o0, o1 = rings[k][2], rings[k + 1][2]
        for i in range(n):
            if o1 > o0: F += [(a + i, a + (i + 1) % n, b + i), (a + (i + 1) % n, b + (i + 1) % n, b + i)]
            elif o1 < o0: F += [(a + i, b + (i + 1) % n, b + i), (a + i, a + (i + 1) % n, b + (i + 1) % n)]
            else: F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i)]
    F.append(tuple(1 + 4 * n + i for i in range(n))); m = M('sapphire'); m.p(Base_Color=(.03, .10, .92), Transmission_Weight=1, IOR=1.77, Roughness=0, Emission_Color=(.01, .06, .9), Emission_Strength=.06)
    o = mesh('sapphire', [(a * r, b * r, c * r) for a, b, c in V], F, m); o.location = loc; o.rotation_euler = (.95, 0, .12); return o

def cabinet(loc, rot, kind=0, seed=0, w=1.15, power=7):
    r = random.Random(seed); wd = wood((.06, .022, .010))
    def build():
        box((w, .62, .80), (0, 0, .40), wd, bev=.014); box((w + .08, .70, .07), (0, 0, .035), wd, bev=.015); box((w + .06, .68, .05), (0, 0, .82), wd, bev=.012); box((w - .06, .54, .03), (0, 0, .86), velvet((.05, .008, .02) if seed % 2 else (.01, .02, .05)), bev=.01)
        for s in (-1, 1): box((w * .40, .02, .56), (s * w * .235, -.315, .42), wd, bev=.012)
        for sx in (-1, 1):
            for sy in (-1, 1): box((.022, .022, .72), (sx * w / 2, sy * .31, 1.20), brass(), bev=.004)
        for sy in (-1, 1): box((w + .03, .022, .022), (0, sy * .31, 1.57), brass(), bev=.004)
        for sx in (-1, 1): box((.022, .64, .022), (sx * w / 2, 0, 1.57), brass(), bev=.004)
        g = pane(.07); 
        for s in (-1, 1): mesh('g', [(-w / 2, s * .31, .85), (w / 2, s * .31, .85), (w / 2, s * .31, 1.57), (-w / 2, s * .31, 1.57)], [(0, 1, 2, 3)], g); mesh('g', [(s * w / 2, -.31, .85), (s * w / 2, .31, .85), (s * w / 2, .31, 1.57), (s * w / 2, -.31, 1.57)], [(0, 1, 2, 3)], g)
        if kind == 0:
            for i in range(3): x = (i - 1) * w * .30; jade = M('jade'); jade.p(Base_Color=r.choice([(.05, .30, .14), (.20, .36, .22), (.42, .40, .30)]), Subsurface_Weight=.7, Subsurface_Scale=.03, Roughness=.12, Coat_Weight=1); k = r.random(); lathe([(0, 0), (.06, 0), (.05, .02), (.03, .03), (.04 + .05 * k, .10), (.075, .18), (.05 + .02 * k, .25), (.025, .29), (.04, .33), (.036, .33), (0, .27)], (x, .02, .875), jade, 40, scale=r.uniform(.8, 1.15))
        elif kind == 1:
            for i in range(7):
                for j in range(4):
                    if (i, j) != (4, 1): lathe([(0, 0), (.021, 0), (.022, .002), (.021, .0045), (.018, .0035), (0, .005)], ((i - 3) * w * .125, -.18 + j * .12, .88 + j * .02), brass(.28, r.choice([(.75, .50, .18), (.55, .54, .52), (.42, .26, .14)])), 28, (.35, 0, 0))
        else:
            for i in range(4): x = (i - 1.5) * w * .22; lathe([(0, -.03), (.016, -.012), (.024, 0), (.016, .012), (0, .012)], (x, 0, .925), (lambda c: (lambda m: m.p(Base_Color=c, Transmission_Weight=1, IOR=1.7, Roughness=0))(M('g')))(r.choice([(.8, .02, .05), (.02, .55, .15), (.9, .55, .05), (.5, .1, .8)])), 10, (.7, 0, 0), smooth=False); ball(.03, (x, .03, .885), velvet((.02, .02, .025)), (1, 1, .6))
        o = light('AREA', (0, 0, 1.555), power, (1, .80, .55), w * .8, (0, 0, 0), 'key', size_y=.06)
    return group('cabinet', loc, rot, build)

def gallery():
    W, D, H_ = 5.6, 13, 4.5; wd = wood((.055, .020, .009)); pap = wallpaper((.010, .016, .036), (.045, .060, .095)); mb = marble((.030, .030, .034), (.30, .24, .14), 1.4, .08)
    fl = M('checks'); v = fl.map(fl.obj(), (1.25, 1.25, 1), (0, 0, math.pi / 4)); ch = fl.n('ShaderNodeTexChecker', Vector=v, Scale=1, Color1=(.36, .33, .28, 1), Color2=(.018, .018, .020, 1)); vn = fl.noise(3, 9, .65, 2.2); k = fl.ramp(fl.math('ABSOLUTE', fl.math('SUBTRACT', vn, .5)), (0, 1), (.06, 0)); fl.p(Base_Color=fl.mix(fl.math('MULTIPLY', k, .4), ch.outputs[0], (.22, .18, .13)), Roughness=fl.math('ADD', .05, fl.math('MULTIPLY', fl.noise(4, 5), .14)))
    floor(W, D + 3, fl, -3); wall((-W / 2, D), (-W / 2, -3), H_, pap, wd); wall((W / 2, -3), (W / 2, D), H_, pap, wd); wall((W / 2, D), (-W / 2, D), H_, pap, wd, holes=[(W / 2 - .85, W / 2 + .85, .7, 3.5)]); an = {}
    window(0, D, 1.7, .7, 3.5, 0, velvet((.014, .022, .075)), 900, 4, 6)
    # barrel vault with ribs
    n = 24; pr = [(W / 2 * math.cos(math.pi * i / n), H_ - .95 + 1.25 * math.sin(math.pi * i / n)) for i in range(n + 1)]; mesh('vault', [(x, -3, z) for x, z in pr] + [(x, D, z) for x, z in pr], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], plaster((.20, .17, .13)), None, True)
    for j in range(7):
        y = -.6 + j * 2.1; tube([(x * .985, y, z - .02) for x, z in pr], .085, wd)
        for s in (-1, 1): box((.16, .30, H_ - .95), (s * (W / 2 - .06), y, (H_ - .95) / 2), wd, bev=.02); box((.24, .40, .14), (s * (W / 2 - .08), y, H_ - .95), wd, bev=.03); box((.24, .40, .24), (s * (W / 2 - .08), y, .12), wd, bev=.03)
        if j and j < 6: 
            for s in (-1, 1): an[f's{j}{s}'] = tuple(sconce(s * (W / 2 - .15), y, 2.15, -s * math.pi / 2, 13))
    for j in range(1, 6):
        for s in (-1, 1): cabinet((s * 2.05, -.6 + (j + .5) * 2.1 - 1.1, 0), -s * math.pi / 2, j % 3, j * 2 + (s > 0), 1.25, 9); frame(s * (W / 2 - .03), 2.55, .95, .72, -.6 + (j + .5) * 2.1 - 1.1, f'pic{(j + (s > 0) * 2) % 5}', rot=(0, 0, s * -math.pi / 2)) if True else 0
    rug((0, 6.6, 0), 1.35, 12, 'runner')
    # the Midnight Sapphire
    X, Y = .30, 3.0; lathe([(0, 0), (.40, 0), (.40, .06), (.34, .10), (.30, .12), (.26, .20), (.23, .75), (.27, .86), (.33, .90), (.35, .95), (.35, .98), (0, .98)], (X, Y, 0), mb, 8, smooth=False); lathe([(0, 0), (.24, 0), (.20, .04), (.10, .10), (.055, .115), (0, .105)], (X, Y, .98), velvet((.006, .006, .010)), 64); sapphire((X, Y - .01, 1.165), .072)
    lathe([(.29, 0), (.29, .32), (.27, .42), (.20, .50), (.10, .545), (0, .56)], (X, Y, .985), pane(.045), 64); lathe([(.28, 0), (.302, .002), (.302, .022), (.28, .024)], (X, Y, .98), brass(.16), 64); ball(.018, (X, Y, 1.56), brass(.16)); box((.20, .012, .07), (X, Y - .325, .80), brass(.2), (-.05, 0, 0), .004)
    light('SPOT', (X - .2, Y - .7, 3.7), 120, (1, .88, .70), .03, (X, Y, 1.1), 'key', spot=17, blend=.5); light('SPOT', (X + .9, Y + 1.0, 2.7), 34, (.55, .72, 1), .02, (X, Y, 1.15), 'key', spot=22); an['gem'] = (X, Y, 1.165)
    for y in (2.2, 6.4, 10.6): light('AREA', (0, y, 4.1), 90, WARM, 1.4, (0, y + .3, 0), 'key')
    light('AREA', (-1.0, 1.0, 2.6), 26, (1, .9, .8), .5, (X, Y, .7), 'key', spread=50)
    for s in (-1, 1):
        for q in (-1, 1): lathe([(0, 0), (.13, 0), (.12, .02), (.03, .05), (.02, .10), (.02, .85), (.035, .88), (.02, .92), (.035, .96), (0, .99)], (X + s * .85, Y + q * .85, 0), brass(.14), 32)
        P = [(X + s * .85, Y - .85 + 1.7 * t, .90 - .28 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)]; tube(P, .019, velvet((.16, .008, .015)))
    tube([(X - .85 + 1.7 * t, Y - .85, .90 - .28 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)], .019, velvet((.16, .008, .015)))
    camera((-.28, .05, 1.52), (.02, 4.6, 1.42), 30, 3.2, (X, Y, 1.16)); return an

def conservatory():
    W, D = 7.0, 8.5; ir = M('wht'); ir.p(Base_Color=(.045, .065, .055), Roughness=.4, Metallic=.3, Normal=ir.bump(ir.noise(50, 4), .2, .002)); floor(W + 1, D + 4, flags((.17, .15, .12), .6), -3); g = pane(.10, (.88, .96, .95)); an = {}
    zs, zr = 2.9, 5.2
    # iron ribs, glazed walls and pitched glass roof
    for j in range(12):
        y = -2.6 + j * 1.0
        for s in (-1, 1): box((.06, .06, zs), (s * W / 2, y, zs / 2), ir, bev=.008); P = [(s * W / 2 * math.cos(t * math.pi / 2), y, zs + (zr - zs) * math.sin(t * math.pi / 2)) for t in np.linspace(0, 1, 18)]; tube(P, .028, ir)
    for t in np.linspace(0, 1, 7):
        for s in (-1, 1): a = t * math.pi / 2; box((.03, 12, .03), (s * W / 2 * math.cos(a), 3, zs + (zr - zs) * math.sin(a)), ir, bev=.005)
    for s in (-1, 1):
        for z in (.75, 1.8, zs): box((.05, 12, .05), (s * W / 2, 3, z), ir, bev=.006)
        box((.16, 12, .72), (s * W / 2, 3, .36), stone((.12, .11, .10)), bev=.02); mesh('gl', [(s * W / 2, -3, .7), (s * W / 2, D, .7), (s * W / 2, D, zs), (s * W / 2, -3, zs)], [(0, 1, 2, 3)], g)
    pr = [(W / 2 * math.cos(math.pi * i / 24), zs + (zr - zs) * math.sin(math.pi * i / 24)) for i in range(25)]; mesh('roof', [(x, -3, z) for x, z in pr] + [(x, D, z) for x, z in pr], [(i, i + 1, i + 26, i + 25) for i in range(24)], g, None, True)
    for i in range(-3, 4): box((.05, .05, 5 if abs(i) < 2 else 3.9), (i * W / 7, D, 2.5 if abs(i) < 2 else 1.95), ir, bev=.006)
    for z in (.75, 1.8, 2.9): box((W, .05, .05), (0, D, z), ir, bev=.006)
    tube([(x, D, z) for x, z in pr], .035, ir); box((W, .16, .72), (0, D, .36), stone((.12, .11, .10)), bev=.02)
    for i in range(9): a = math.pi * (i + .5) / 9; tube([(0, D, zs), (W / 2 * math.cos(a), D, zs + (zr - zs) * math.sin(a))], .016, ir)
    sm = M('sky'); n = sm.noise(.16, 8, .62, .8); z_ = sm.n('ShaderNodeSeparateXYZ', Vector=sm.obj()).outputs; sm.p(Base_Color=0, Emission_Color=sm.mix(sm.ramp(n, (.38, 0), (.68, 1)), (.012, .022, .05), (.20, .30, .50)), Emission_Strength=.75); o = ball(30, (0, 5, 0), sm); o.lightgroup = 'storm'
    for i in range(30): a = rnd.uniform(-.2, 3.3); R_ = rnd.uniform(9, 16); treeline((R_ * math.cos(a), 5 + R_ * math.sin(a), -1), rnd.uniform(4, 8), i)
    light('SUN', (0, 0, 10), 2.0, MOON, .03, group='storm').rotation_euler = (-.62, .42, 0); light('SPOT', (.4, 1.6, 2.9), 60, WARM, .08, (.4, 3.4, .5), 'key', spot=70); light('AREA', (-3, 9.5, 6.5), 900, MOON, 2.5, (0, 3.5, 0), 'storm')
    for i, (x, y, h, s) in enumerate([(-2.6, 6.8, 2.6, 1), (2.75, 7.2, 2.9, 2), (-2.75, 4.2, 2.2, 3), (2.75, 4.7, 2.4, 4), (-2.7, 1.7, 1.9, 5), (.4, 7.7, 2.3, 6), (2.7, 1.8, 2.2, 7), (-1.2, 7.9, 1.8, 8)]): palm((x, y, 0), h, 14, s)
    for i, (x, y) in enumerate([(-2.1, 5.6), (2.1, 6.1), (-2.0, 3.2), (2.35, 3.2), (-1.6, 7.0), (1.4, 7.2), (-2.35, .9)]): lathe([(0, 0), (.15, 0), (.20, .26), (.22, .30), (0, .28)], (x, y, 0), flat((.22, .085, .045), .8), 32); broadleaf((x, y, .28), 18, .55, i, [(.016, .07, .02), (.05, .075, .02), (.015, .05, .035)][i % 3])
    for i in range(5): orchid((-2.3 + i * .02, 2.45 + i * .3, .74), i) if False else None
    wk = M('wicker'); w1 = wk.n('ShaderNodeTexWave', {'bands_direction': 'Z'}, Vector=wk.obj(), Scale=42, Distortion=.4).outputs[1]; w2 = wk.n('ShaderNodeTexWave', {'bands_direction': 'X'}, Vector=wk.obj(), Scale=30, Distortion=.4).outputs[1]; hh = wk.math('MULTIPLY', w1, w2); wk.p(Base_Color=wk.mix(hh, (.05, .028, .014), (.36, .23, .12)), Roughness=.6, Normal=wk.bump(hh, .8, .006))
    def wicker(loc, rot, shawl=False):
        def build():
            nu, nv = 40, 22; V = []
            for j in range(nv):
                t = j / (nv - 1)
                for i in range(nu): a = -2.2 + 4.4 * i / (nu - 1); top = .72 + .42 * math.cos(a / 2.2 * math.pi / 2) ** 1.4 ; r = .34 + .07 * t; V.append((r * math.sin(a), r * math.cos(a) * .92, .36 + (top - .36) * t))
            o = mesh('w', V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], wk, None, True); mod(o, 'SOLIDIFY', thickness=.022); tube([V[(nv - 1) * nu + i] for i in range(nu)], .026, wk); lathe([(0, .0), (.30, 0), (.36, .34), (.355, .38), (0, .38)], (0, 0, 0), wk, 40); o = ball(.30, (0, -.02, .42), linen((.50, .44, .34)), (1, 1, .28)); mod(o, 'SUBSURF', levels=1)
            if shawl:                                                            # Lady Vivienne's shawl over the back
                sk = M('silk'); em = sk.voro(16); sk.p(Base_Color=sk.mix(sk.ramp(em, (.12, 1), (.2, 0)), (.24, .02, .05), (.75, .52, .24)), Roughness=.33, Sheen_Weight=.6); n1, n2 = 34, 46; V = []
                for j in range(n2):
                    t = j / (n2 - 1)
                    for i in range(n1): a = .35 + 1.0 * i / (n1 - 1); top = .74 + .42 * math.cos(a / 2.2 * math.pi / 2) ** 1.4; s = t * 1.05 - .42; r = .41 + (.03 if s > 0 else -.075) + .012 * math.sin(i * 1.3 + t * 3) * (1 + abs(s)); z = top + .035 - abs(s) * .98 if abs(s) > .03 else top + .035; V.append((r * math.sin(a), r * math.cos(a) * .92, max(.05, z + .012 * math.sin(i * .9))))
                o = mesh('shawl', V, [(j * n1 + i, j * n1 + i + 1, (j + 1) * n1 + i + 1, (j + 1) * n1 + i) for j in range(n2 - 1) for i in range(n1 - 1)], sk, None, True); mod(o, 'SMOOTH', iterations=4); mod(o, 'SOLIDIFY', thickness=.003); mod(o, 'SUBSURF', levels=1)
        return group('wicker', loc, rot, build)
    wicker((-.62, 3.55, 0), .75 + math.pi * 0 + .1, True); wicker((1.42, 3.75, 0), -.85); rug((.38, 3.4, 0), 2.6, 1.9, 'rug', .1)
    lathe([(0, 0), (.20, 0), (.20, .015), (.03, .04), (.022, .1), (.022, .56), (.05, .585), (.30, .59), (.31, .60), (.30, .612), (0, .612)], (.36, 3.05, 0), ir, 48); snifter((.24, 2.98, .612)); snifter((.47, 3.08, .612)); bottle((.36, 3.22, .612), None, s=.9)
    lathe([(0, 0), (.055, 0), (.075, .015), (.07, .018), (.05, .006), (0, .006)], (.50, 2.92, .612), glass((.9, .95, 1)), 40); cyl(.008, .10, (.535, 2.91, .632), flat((.09, .045, .02), .8), (0, 1.45, .4))
    p = table_lamp((-.02, 3.12, .0), 0.01) if False else None
    an['c0'] = tuple(candle((.36, 2.93, .612), .13, .014, 9)); lantern((-1.45, 2.5, 0), 16, an, 'c1'); lantern((2.05, 5.2, 0), 16, an, 'c2'); lantern((-1.2, 6.2, 0), 13, an, 'c3')
    camera((.28, -1.0, 1.50), (.22, 4.0, 1.42), 25, 4, (.4, 3.1, .7)); return an

def lantern(loc, power, an=None, key=None, h=.34):
    x, y, z = loc; ir = iron(.4); box((.20, .20, .03), (x, y, z + .02), ir); box((.20, .20, .02), (x, y, z + h), ir); lathe([(.12, 0), (.03, .09), (.03, .11), (0, .11)], (x, y, z + h + .01), ir, 4, (0, 0, math.pi / 4), smooth=False); tube([(x + .05 * math.cos(t), y, z + h + .15 + .05 * math.sin(t)) for t in np.linspace(0, 6.1, 20)], .005, ir)
    for a in (-1, 1):
        for b in (-1, 1): box((.014, .014, h), (x + a * .09, y + b * .09, z + h / 2 + .01), ir)
    p = candle((x, y, z + .035), .13, .02, power, holder=False)
    if an is not None: an[key] = tuple(p)

def treeline(loc, h, seed):
    """A bare winter tree."""
    r = random.Random(seed); m = flat((.012, .012, .014), .9); segs = []
    def grow(p, d, L, w, k):
        pts = [p]; q = p
        for i in range(5): d = (d + Vector((r.uniform(-.22, .22), r.uniform(-.22, .22), r.uniform(-.05, .14)))).normalized(); q = q + d * L / 5; pts.append(q)
        segs.append((pts, w))
        if k: 
            for i in range(r.randint(2, 3) + (k > 3)): s = pts[r.randint(2, 5)]; grow(s, (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.1, .7))) * .85).normalized(), L * r.uniform(.55, .8), w * .55, k - 1)
    grow(Vector(loc), Vector((r.uniform(-.1, .1), r.uniform(-.1, .1), 1)), h * .42, h * .018, 4)
    cu = bpy.data.curves.new('tree', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 1
    for pts, w in segs:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1); sp.points[i].radius = w * (1 - .09 * i)
    cu.materials.append(m.mat); return link(bpy.data.objects.new('tree', cu))

def cellar():
    st = stone((.20, .165, .13), wet=.35); W, D = 5.2, 9.5; floor(W + 2, D + 4, flags((.12, .105, .088), .65), -3); an = {}; n = 20
    pr = [(W / 2 * math.cos(math.pi * i / n), 1.15 + 1.75 * math.sin(math.pi * i / n)) for i in range(n + 1)]; pr = [(W / 2, 0)] + pr + [(-W / 2, 0)]; mesh('vault', [(x, -3, z) for x, z in pr] + [(x, D, z) for x, z in pr], [(i, i + 1, i + 1 + len(pr), i + len(pr)) for i in range(len(pr) - 1)], st, None, False)
    for j in range(5):                                                           # stone arches
        y = .8 + j * 2.0; V, F = [], []; k = len(pr)
        for (x, z) in pr: q = .90 if z > .01 else .90; V += [(x, y - .2, z), (x * q, y - .2, z * (.93 if z > 0 else 1)), (x * q, y + .2, z * (.93 if z > 0 else 1)), (x, y + .2, z)]
        for i in range(k - 1): F += [(i * 4, i * 4 + 1, i * 4 + 5, i * 4 + 4), (i * 4 + 1, i * 4 + 2, i * 4 + 6, i * 4 + 5), (i * 4 + 2, i * 4 + 3, i * 4 + 7, i * 4 + 6)]
        o = mesh('arch', V, F, st); bevel(o, .02)
    mesh('end', [(-W / 2, D, 0), (W / 2, D, 0), (W / 2, D, 3.2), (-W / 2, D, 3.2)], [(0, 1, 2, 3)], st)
    for i in range(9): box((1.5, .32, .19), (-.95, D - .25 - i * .30 + 0, 0 + 1.65 - i * .19 + .0), stone((.18, .155, .125), wet=.4), bev=.02) if i < 9 else 0
    box((1.6, .1, 2), (-.95, D - .05, 2.6), wood((.05, .02, .01)), bev=.01); light('AREA', (-.95, D - .5, 3.0), 24, WARM, .8, (-.95, D - 2.6, 0), 'key')
    wd = wood((.10, .052, .026), .7, 1, 'X', 0)
    def rack(x, y, rot, seed, empty=.12, w=1.7, h=2.0):
        r = random.Random(seed)
        def build():
            nx, nz = 9, 10; cx, cz = w / nx, h / nz
            for i in range(nx + 1): box((.022, .30, h), (-w / 2 + i * cx, 0, h / 2), wd, bev=.003)
            for j in range(nz + 1): box((w, .30, .022), (0, 0, j * cz + .011), wd, bev=.003)
            for i in range(nx):
                for j in range(nz):
                    if r.random() > empty: bottle((-w / 2 + (i + .5) * cx, .14 + r.uniform(0, .02), (j + .5) * cz - .018), None, (math.pi / 2, 0, 0), 1, r.choice([(.12, .008, .01), (.03, .02, .015), (.16, .09, .02), (.02, .03, .02)]))
        return group('rack', (x, y, .04), rot, build)
    rack(-1.98, 3.0, math.pi / 2 + .0, 1, .15); rack(-1.98, 5.0, math.pi / 2, 2, .3); rack(2.0, 4.6, -math.pi / 2, 3, .82); rack(2.0, 6.6, -math.pi / 2, 4, .75); rack(1.15, D - .3, 0, 5, .2)
    def barrel(loc, rot, s=1):
        def build():
            pr_ = [(0, -.46), (.24, -.46), (.24, -.44), (.27, -.45), (.275, -.46), (.33, -.2), (.345, 0), (.33, .2), (.275, .46), (.27, .45), (.24, .44), (.24, .46), (0, .46)]; o = lathe(pr_, (0, 0, 0), wood((.13, .065, .030), .55, 1, 'Z', .05), 40); 
            for z in (-.40, -.24, .24, .40): lathe([(.345 - .32 * z * z * 1.2 - .0, z - .025), (.352 - .32 * z * z * 1.2, z), (.345 - .32 * z * z * 1.2, z + .025)], (0, 0, 0), iron(.45), 40)
        o = group('barrel', loc, rot, build); o.scale = (s, s, s)
    barrel((1.62, 2.55, .36), (math.pi / 2, 0, .12)); barrel((1.70, 3.30, .36), (math.pi / 2, 0, -.05)); barrel((1.66, 2.95, .95), (math.pi / 2, 0, .06)); barrel((.98, 3.4, .47), (0, 0, .4))
    # crate of claret bound for Bristol
    cw = wood((.22, .13, .07), .75, 1.4, 'X', 0)
    def crate():
        for z in (.05, .16, .27):
            for s in (-1, 1): box((.72, .018, .095), (0, s * .24, z), cw, bev=.003); box((.018, .48, .095), (s * .36, 0, z), cw, bev=.003)
        box((.72, .48, .02), (0, 0, .01), cw)
        for i in range(5):
            for j in range(3): bottle((-.26 + i * .13, -.14 + j * .14, .02), None, (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), 0))
    group('crate', (-.72, 2.55, 0), .35, crate); lantern((.30, 2.55, 0), 30, an, 'c0'); lantern((.98, 3.4, .935), 26, an, 'c1'); bottle((-.02, 2.28, .036), None, (math.pi / 2, 0, 1.9)); bottle((1.12, 3.22, .935)); snifter((.84, 3.24, .935), False)
    # servants' bell board
    box((1.5, .05, .42), (.95, D - .06 - .42, 2.28), wood((.06, .025, .012)), bev=.01)
    for i in range(6): x = .95 - .60 + i * .24; tube([(x, D - .52, 2.40), (x, D - .60, 2.44), (x + .02, D - .62, 2.36), (x, D - .60, 2.30)], .005, brass(), spline='BEZIER'); lathe([(.045, 0), (.036, .02), (.022, .05), (.01, .06), (0, .062)], (x, D - .60, 2.22), brass(.15), 28)
    for y in (3.8, 7.8): lamp = lathe([(.02, 0), (.05, .03), (.06, .10), (.045, .16), (0, .17)], (0, y, 2.35), emit('bulb', (1, .55, .22), 14), 24); lamp.lightgroup = 'key'; tube([(0, y, 2.5), (0, y, 2.9)], .006, iron()); light('POINT', (0, y, 2.30), 46, WARM, .06); an[f'l{int(y)}'] = (0, y, 2.43)
    light('AREA', (-1.7, .6, 2.4), 34, MOON, .5, (.2, 4.2, 0), 'storm', spread=70)
    for i in range(26): a, q = rnd.uniform(0, 6.28), rnd.uniform(.0, .10); tube([(rnd.uniform(-1.9, 1.9), rnd.uniform(2.4, 8), 2.72), ] * 1 + [(0, 0, 0)], .0001) if False else None
    camera((.10, -.55, 1.38), (.12, 5.0, 1.18), 26, 4, (.4, 3.0, .6)); return an

def bedrooms():
    W, D, H_ = 2.9, 15, 3.1; wd = wood((.070, .025, .011)); pap = wallpaper((.040, .010, .016), (.105, .034, .030), 1.9); floor(W, D + 3, parquet(.55, .14), -3); ceiling(W, D + 3, H_, -3, plaster((.16, .13, .10))); rug((0, 6.2, 0), 1.35, 13.4, 'runner'); an = {}
    wall((W / 2, D), (-W / 2, D), H_, pap, wd, holes=[(W / 2 - .675, W / 2 + .675, .7, 2.75)]); doors = [1.6, 4.5, 7.4, 10.3]
    for s in (-1, 1):
        ho = [(D - y - .46, D - y + .46, 0, 2.15) for y in doors] if s < 0 else [(y + 3 - .46, y + 3 + .46, 0, 2.15) for y in doors]
        wall(*(((-W / 2, D), (-W / 2, -3)) if s < 0 else ((W / 2, -3), (W / 2, D))), H_, pap, wd, holes=ho)
        for i, y in enumerate(doors):
            op = {(-1, 1): 1.0, (1, 2): .5}.get((s, i), 0); door(s * W / 2, y, -s * math.pi / 2, op, side=-s)
            if op: mesh('room', [(s * (W / 2 + 1.9), y - 2, 0), (s * (W / 2 + 1.9), y + 2, 0), (s * (W / 2 + 1.9), y + 2, 3), (s * (W / 2 + 1.9), y - 2, 3)], [(0, 1, 2, 3)], wallpaper((.03, .035, .04), (.08, .08, .07))); light('AREA', (s * (W / 2 + 1.3), y + .25, 1.9), 90, WARM, .6, (0, y - .5, .2), 'key')
        for y in (3.05, 5.95, 8.85, 11.8): an[f's{int(y)}{s}'] = tuple(sconce(s * (W / 2 - .02), y, 1.95, -s * math.pi / 2, 15)); 
        for y in (.2, 13.2): frame(s * (W / 2 - .01), 1.8, .55, .72, y, f'pic{int(y) % 5}', rot=(0, 0, -s * math.pi / 2))
    window(0, D, 1.35, .7, 2.75, 0, velvet((.09, .008, .016)), 620, 3, 5)
    def console():
        box((.34, .95, .035), (0, 0, .80), marble((.04, .10, .08), (.4, .38, .28), 5), bev=.008); box((.30, .86, .11), (0, 0, .73), wd, bev=.008)
        for a in (-1, 1):
            for b in (-1, 1): lathe([(.012, 0), (.02, .04), (.012, .09), (.03, .5), (.026, .68)], (a * .11, b * .38, 0), wd, 20)
    group('con', (W / 2 - .20, 3.05, 0), 0, console); an['lampA'] = tuple(table_lamp((W / 2 - .20, 3.18, .82), 20, h=.44, r=.15)); lathe([(0, 0), (.05, 0), (.03, .02), (.07, .12), (.075, .18), (.04, .25), (.05, .28), (0, .24)], (W / 2 - .20, 2.80, .82), marble((.05, .12, .22), (.6, .55, .5), 8), 36)
    r = random.Random(8); rose = velvet((.30, .008, .018))
    for i in range(12): a, q = r.uniform(0, 6.28), r.uniform(.02, .10); p = Vector((W / 2 - .20 + math.cos(a) * q, 2.80 + math.sin(a) * q, 1.18 + r.uniform(0, .10))); tube([(W / 2 - .20, 2.80, 1.06), p], .003, leaf()); roseball(p, .032, rose, i)
    light('AREA', (0, 2.0, 2.95), 40, WARM, .9, (0, 2.6, 0), 'key'); light('AREA', (0, 7.5, 2.95), 60, WARM, .9, (0, 7.6, 0), 'key')
    camera((-.32, -1.0, 1.50), (.10, 6, 1.32), 28, 5, (.2, 4.5, 1.2)); return an

def roseball(p, r, mat, seed=0):
    q = random.Random(seed); ball(r * .55, p, mat, seg=14)
    for k in range(11):
        a = k * 2.4; t = k / 10; R_ = r * (.35 + .65 * t); V = []; nu, nv = 7, 5
        for j in range(nv):
            for i in range(nu): u = (i / (nu - 1) - .5) * 1.7; h = j / (nv - 1); rr = R_ * (.55 + .45 * h + .18 * h ** 3); V.append((p[0] + rr * math.cos(a + u), p[1] + rr * math.sin(a + u), p[2] - r * .5 + r * (1.35 - .55 * t) * h * (1 - .35 * abs(u))))
        o = mesh('petal', V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], mat, None, True); mod(o, 'SOLIDIFY', thickness=.0008); mod(o, 'SUBSURF', levels=1, render_levels=1)

SCENES = dict(study=study, library=library, gallery=gallery, conservatory=conservatory, cellar=cellar, bedrooms=bedrooms)
