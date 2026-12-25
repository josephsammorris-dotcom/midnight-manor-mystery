"""The manor from outside, and the drawing-room corners where each suspect is questioned."""
from scenes import *
import cast

def exterior():
    st = stone((.075, .072, .078), wet=.25); rf = M('slate'); u = rf.obj(); b = rf.n('ShaderNodeTexBrick', Vector=rf.map(u, (1, 1, 1), (0, 0, 0)), Color1=(.6, .6, .6, 1), Color2=(.3, .3, .3, 1), Mortar=(0, 0, 0, 1), Scale=2.2, Mortar_Size=.03, Brick_Width=.5, Row_Height=.35); rf.p(Base_Color=rf.mix(b.outputs[0], (.006, .007, .010), (.045, .050, .062)), Roughness=.32, Normal=rf.bump(b.outputs[1], -.5, .03)); tr = flat((.11, .105, .10), .6); an = {}; r = random.Random(11); Y = 34; Z = 3.2
    lit = [emit(f'lit{i}', c, s) for i, (c, s) in enumerate([((1, .52, .18), 9), ((1, .60, .26), 6), ((1, .42, .12), 4)])]; dark = M('dk'); dark.p(Base_Color=(.004, .006, .012), Roughness=.05, Coat_Weight=1)
    def win(x, y, z, w=.95, h=2.0, on=None, arch=False):
        m = r.choice(lit) if (on if on is not None else r.random() < .30) else dark; o = box((w, .04, h), (x, y - .02, z), m, bev=0); 
        if m is not dark: o.lightgroup = 'key'
        for s in (-1, 1): box((.13, .22, h + .3), (x + s * (w / 2 + .06), y - .08, z), tr, bev=.01); box((w + .5, .28, .14), (x, y - .10, z + s * (h / 2 + .09)), tr, bev=.015)
        for i in (1, 2): box((.05, .08, h), (x - w / 2 + w * i / 3, y - .06, z), tr, bev=0)
        for i in (1, 2, 3): box((w, .08, .05), (x, y - .06, z - h / 2 + h * i / 4), tr, bev=0)
    def gable(x, w, h, y, d, zr): 
        P = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + zr), (-w / 2, h)]; extrude(P, d, st, (x, y + d / 2, Z), bev=0)
        for s in (-1, 1): L = math.hypot(w / 2, zr); a = math.atan2(zr, w / 2); box((L + .5, d + .6, .16), (x + s * (w / 4 + .06), y + d / 2 - .1, Z + h + zr / 2 + .06), rf, (0, s * a, 0), .01); box((L + .4, .22, .26), (x + s * w / 4, y - .12, Z + h + zr / 2 + .10), tr, (0, s * a, 0), .02)
        lathe([(0, 0), (.12, 0), (.16, .15), (.05, .3), (.10, .45), (0, .9)], (x, y - .1, Z + h + zr), tr, 12); box((w + .1, .16, .22), (x, y - .06, Z + 3.6), tr, bev=.02)
    box((21, 9, 7.4), (0, Y + 5.2, Z + 3.7), st, bev=0); extrude([(-11, 0), (11, 0), (8.8, 3.6), (-8.8, 3.6)], 9.8, rf, (0, Y + 5.2, Z + 7.4), bev=0); box((21.4, .4, .4), (0, Y + .6, Z + 7.4), tr, bev=.04)
    gable(-7.4, 5.0, 7.8, Y - .8, 5, 3.6); gable(7.2, 5.0, 7.8, Y - .8, 5, 3.6); gable(0, 4.0, 7.4, Y - 1.5, 5, 3.2)
    for gx, gy in ((-7.4, Y - .8), (7.2, Y - .8)):
        for q in (-1.25, 0, 1.25): win(gx + q, gy, Z + 1.95, .95, 2.3, on=(q == 0 or gx > 0)); win(gx + q, gy, Z + 5.5, .85, 1.9, on=(gx < 0 and q > 0) or None)
        win(gx, gy, Z + 8.9, .7, 1.2, on=gx > 0)
    for x in (-3.7, 3.3, 4.4, -2.7): win(x, Y + .68, Z + 1.95, .85, 2.2); win(x, Y + .68, Z + 5.5, .8, 1.8)
    for q in (-.75, .75): win(q, Y - 1.5, Z + 5.2, .9, 2.1, on=q > 0)
    win(0, Y - 1.5, Z + 8.4, .8, 1.3, on=True)
    # porch
    for s in (-1, 1): lathe([(.32, 0), (.32, .2), (.24, .28), (.21, 1.6), (.19, 2.9), (.28, 3.0), (.30, 3.2), (0, 3.2)], (s * 1.5, Y - 3.0, Z), tr, 24); lathe([(.32, 0), (.32, .2), (.24, .28), (.21, 1.6), (.19, 2.9), (.28, 3.0), (.30, 3.2), (0, 3.2)], (s * 1.5, Y - 1.8, Z), tr, 24)
    box((3.9, 2.0, .4), (0, Y - 2.4, Z + 3.35), tr, bev=.04); box((1.3, .1, 2.7), (0, Y - 1.54, Z + 1.35), wood((.09, .03, .012)), bev=.02); o = box((1.3, .06, .5), (0, Y - 1.54, Z + 2.95), lit[0], bev=0); o.lightgroup = 'key'; light('POINT', (0, Y - 2.6, Z + 2.7), 420, WARM, .15)
    for i in range(6): box((4.2 + i * .5, .5, .2), (0, Y - 3.4 - i * .45, Z - .1 - i * .19), tr, bev=.02)
    # tower
    tx = 10.8; lathe([(2.0, 0), (2.0, 11.2), (2.25, 11.4), (2.25, 11.9), (0, 11.9)], (tx, Y + 1.2, Z), st, 32, smooth=False); lathe([(2.55, 0), (1.5, 2.2), (.5, 5), (0, 6.6)], (tx, Y + 1.2, Z + 11.8), rf, 32); lathe([(.05, 0), (.03, 2)], (tx, Y + 1.2, Z + 18), iron(), 8)
    for z, on in ((2.2, False), (6.0, False), (9.6, True)): win(tx - .25, Y - .80, Z + z, .75, 1.7, on=on)
    for x, h in ((-9.5, 4.2), (-4.9, 5.2), (4.8, 5.2), (8.6, 4.0)): 
        box((1.5, 1.0, h), (x, Y + 5, Z + 8.6 + h / 2), st, bev=.03); box((1.75, 1.2, .3), (x, Y + 5, Z + 8.6 + h), tr, bev=.03)
        for k in (-.4, 0, .4): lathe([(.17, 0), (.13, .7), (.18, .8), (.12, .8)], (x + k, Y + 5, Z + 8.7 + h), flat((.09, .04, .03), .9), 12)
    # the hill and the wet drive
    n, m_ = 90, 110; V = []; from mathutils import noise as N
    def gz(x, y): h = Z * smooth(9, 28, y); rough = N.noise((x * .25, y * .25, 3)) * .5 * min(1, max(0, abs(x - dr(y)) - 1.7) / 3); return h + rough - .05 + .05 * N.noise((x * 1.7, y * 1.7, 1))
    dr = lambda y: 1.9 * math.sin((y + 1) * .13) * smooth(2, 9, y) * (1 - smooth(22, 31, y))
    for j in range(m_):
        for i in range(n): x = (i / (n - 1) - .5) * 46 * (.25 + .75 * j / m_) ; y = -7 + 62 * (j / (m_ - 1)) ** 1.35; V.append((x, y, gz(x, y)))
    gm = M('ground'); gw = gm.attr('drive'); n1, n2 = gm.noise(1.1, 7, .62), gm.noise(16, 6, .7); pud = gm.ramp(n1, (.46, 0), (.53, 1)); pd = gm.math('MULTIPLY', pud, gw)
    gm.p(Base_Color=gm.mix(gw, gm.mix(n2, (.004, .008, .004), (.022, .032, .014)), gm.mix(n2, (.018, .016, .015), (.07, .062, .055))), Roughness=gm.mix(pd, gm.mix(gw, .85, .5), .02), Normal=gm.bump(gm.math('MULTIPLY', n2, gm.math('SUBTRACT', 1, pd)), .7, .05), Specular_IOR_Level=.6)
    mesh('ground', V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n - 1)], gm, None, True, {'drive': [1 - smooth(1.4, 2.3, abs(v[0] - dr(v[1]))) for v in V]})
    # grass: a haze of blades either side of the drive
    G, F = [], []
    for k in range(26000):
        y = -2.5 + 24 * r.random() ** 1.7; x = r.uniform(-1, 1) * (5 + y * .8)
        if abs(x - dr(y)) < 1.75 + r.random() * .5: continue
        z = gz(x, y); h = r.uniform(.12, .42); a = r.uniform(0, 6.28); l = r.uniform(.02, .2); w = .008 + .0006 * y; c, s = math.cos(a) * w, math.sin(a) * w; q = len(G); G += [(x - c, y - s, z - .03), (x + c, y + s, z - .03), (x + l * .4 + c * .7, y + s * .7, z + h * .6), (x + l * .4 - c * .7, y - s * .7, z + h * .6), (x + l, y, z + h)]; F += [(q, q + 1, q + 2, q + 3), (q + 3, q + 2, q + 4)]
    mesh('grass', G, F, flat((.022, .032, .014), .55))
    # gateposts, lamps and an iron gate standing open
    ir = iron(.38); s2 = stone((.10, .095, .09), wet=.4)
    for s in (-1, 1):
        x = s * 2.75; y = 3.4; box((.72, .72, 3.1), (x, y, 1.5), s2, bev=.03); box((.95, .95, .18), (x, y, 3.1), tr, bev=.04); box((.86, .86, .3), (x, y, .15), tr, bev=.04); lathe([(0, 0), (.20, 0), (.12, .08), (.10, .16), (0, .16)], (x, y, 3.19), ir, 24)
        for a in range(4): t = a * math.pi / 2 + .785; tube([(x + .13 * math.cos(t), y + .13 * math.sin(t), 3.33), (x + .20 * math.cos(t), y + .20 * math.sin(t), 3.78)], .012, ir)
        lathe([(.24, 0), (.17, .09), (.05, .2), (.05, .25), (0, .33)], (x, y, 3.78), ir, 4, (0, 0, .785), smooth=False); o = lathe([(0, 0), (.05, .02), (.07, .12), (.045, .24), (0, .30)], (x, y, 3.38), emit('gl', (1, .56, .22), 24), 20); o.lightgroup = 'key'; light('POINT', (x, y - .0, 3.6), 260, WARM, .06); an[f'lamp{s}'] = (x, y, 3.55)
        def leaf_():
            for i in range(11): t = i / 10; hh = 2.15 + .75 * math.sin(t * math.pi / 2); cyl(.014, hh, (-s * t * 2.1 - s * .05, 0, hh / 2 + .1), ir, seg=8); lathe([(.03, 0), (.012, .05), (.028, .08), (0, .20)], (-s * t * 2.1 - s * .05, 0, hh + .1), ir, 8)
            for z in (.25, 1.15, 2.0): box((2.15, .035, .05), (-s * 1.1, 0, z), ir, bev=0)
            for i in range(5): c = -s * (.25 + i * .42); tube([(c + .16 * math.cos(q) * (1 - q / 14), 0, 1.58 + .16 * math.sin(q) * (1 - q / 14)) for q in np.linspace(0, 9, 34)], .010, ir)
            tube([(-s * t * 2.1 - s * .05, 0, 2.25 + .75 * math.sin(t * math.pi / 2) - .1) for t in np.linspace(0, 1, 16)], .022, ir)
        group('gate', (x - s * .36, y, 0), s * 1.12, leaf_)
        for k in range(1, 9): box((1.35, .45, 1.25), (x + s * (.35 + k * 1.35 - .65), y + .1, .6), s2, bev=.04); box((1.35, .55, .10), (x + s * (.35 + k * 1.35 - .65), y + .1, 1.27), tr, bev=.02)
    for i, (x, y, h) in enumerate([(-5.4, 6, 11), (5.9, 7.5, 12), (-8.5, 12, 13), (9.5, 14, 13), (-11.5, 20, 12), (13.5, 22, 13), (-14, 30, 14), (17, 32, 13), (-3.9, 1.0, 9), (4.9, .8, 8)]): treeline((x, y, gz(x, y) - .1), h, 50 + i)
    sm = M('sky'); n = sm.noise(.045, 9, .60, .9); n3 = sm.noise(.018, 5, .5, .4); g = sm.n('ShaderNodeVectorMath', {'operation': 'DISTANCE'}); sm.t.links.new(sm.obj(), g.inputs[0]); g.inputs[1].default_value = (-20, 90, 48); gl = sm.ramp(sm.math('DIVIDE', g.outputs['Value'], 60), (0, 1), (.09, .55), (.45, .16), (1, .035)); k = sm.ramp(sm.math('ADD', sm.math('MULTIPLY', n, .7), sm.math('MULTIPLY', n3, .3)), (.36, .10), (.66, 1))
    sm.p(Base_Color=0, Emission_Color=sm.mix(sm.math('MULTIPLY', k, gl), (.006, .010, .024), (.62, .78, 1.15)), Emission_Strength=1.5); o = ball(102, (0, 0, 0), sm, seg=64); o.lightgroup = 'storm'; mn = M('moon'); mn.p(Base_Color=0, Emission_Color=mn.mix(mn.ramp(mn.noise(.55, 7, .6, .5), (.40, 0), (.62, 1)), (.38, .46, .60), (.95, .98, 1)), Emission_Strength=5.5); o = ball(1.75, (-19.0, 86, 46.0), mn, seg=48); o.lightgroup = 'storm'
    light('SUN', (0, 0, 10), 1.5, MOON, .01, group='storm').rotation_euler = (math.radians(58), 0, math.radians(190)); light('SUN', (0, 0, 10), .55, MOON, .1, group='storm').rotation_euler = (math.radians(48), 0, math.radians(-35)); light('SPOT', (-16, 2, 17), 26000, MOON, .6, (0, Y, 7), 'storm', spot=62)
    camera((.55, -5.2, 1.15), (.4, 20, 5.25), 30, shift=(0, .02)); an['moon'] = (-19, 86, 46); return an

EYE = 1.42
def corner(kind):
    """The backdrop behind a suspect (who sits at x = +.42, facing the camera)."""
    wd = wood((.080, .028, .012)); H_ = 3.4; Y = 2.3; pap = dict(vivienne=((.012, .030, .028), (.05, .085, .065)), marsh=((.040, .026, .012), (.12, .078, .035)), clara=((.035, .008, .012), (.11, .032, .030)), crane=((.018, .020, .024), (.07, .068, .06)), vane=((.010, .018, .034), (.045, .062, .095)), iris=((.016, .012, .028), (.06, .045, .09)))[kind]
    floor(9, 8, parquet(), -3); an = {}; hole = dict(vivienne=[(5.45, 6.85, .75, 3.0)], vane=[(5.45, 6.85, .75, 3.0)], clara=[(5.03, 6.27, 0, .92)]).get(kind, ()); wall((4.5, Y), (-4.5, Y), H_, wallpaper(*pap), wd, holes=hole)
    if kind in ('vivienne', 'vane'): window(-1.65, Y, 1.4, .75, 3.0, 0, velvet((.012, .060, .038) if kind == 'vivienne' else (.012, .020, .07)), 500)
    if kind == 'vivienne': an['lamp'] = lampstand(-.62, Y - .55, 1.42, 26); frame(1.72, 2.05, .8, 1.0, Y - .02, 'pic2'); armchair((.42, .12, EYE - 1.44), 0, velvet((.05, .012, .030)))
    if kind == 'marsh': door(-1.35, Y, 0, .35); mesh('v', [(-3, Y + 1.5, 0), (0, Y + 1.5, 0), (0, Y + 1.5, 3), (-3, Y + 1.5, 3)], [(0, 1, 2, 3)], wallpaper(*pap)); light('AREA', (-1.2, Y + 1.1, 2), 60, WARM, .6, (-1.2, 0, .5)); frame(-.15, 2.0, .62, .48, Y - .02, 'pic3'); an['lamp'] = lampstand(1.55, Y - .5, 1.35, 26); frame(1.62, 2.35, .72, .9, Y - .02, 'pic1')
    if kind == 'clara':
        an.update(fireplace(-1.15, Y, 170)); candelabra((-1.70, Y - .17, 1.215), 2); an['c1'] = (-1.70, Y - .17, 1.785); an['c0'] = (-1.85, Y - .17, 1.685); an['c2'] = (-1.55, Y - .17, 1.685); lathe([(0, 0), (.05, 0), (.03, .02), (.07, .12), (.075, .18), (.04, .25), (.05, .28), (0, .24)], (-.65, Y - .18, 1.215), marble((.05, .12, .22), (.6, .55, .5), 8), 36); q = random.Random(3); rose = velvet((.34, .008, .018))
        for i in range(15): a, d = q.uniform(0, 6.28), q.uniform(.02, .13); p = Vector((-.65 + math.cos(a) * d, Y - .18 + math.sin(a) * d, 1.60 + q.uniform(0, .13))); tube([(-.65, Y - .18, 1.46), p], .003, leaf()); roseball(p, .038, rose, i)
        frame(-1.15, 2.25, .95, 1.1, Y - .02, 'pic0'); bookcase(1.6, Y - .2, 1.5, 2.8, rows=7, seed=5)
    if kind == 'crane':
        box((1.8, .45, .90), (-1.1, Y - .28, .45), wd, bev=.015); box((1.9, .52, .04), (-1.1, Y - .28, .92), marble((.05, .05, .052), (.4, .36, .3), 3), bev=.01); fl = candelabra((-1.45, Y - .30, .94), 9, 3, .52)
        for i, p in enumerate(fl): an[f'c{i}'] = tuple(p)
        sv = metal_silver(); lathe([(0, 0), (.24, .005), (.25, .015), (.23, .012), (0, .008)], (-.72, Y - .30, .94), sv, 48); bottle((-.80, Y - .28, .952)); snifter((-.63, Y - .34, .952)); frame(-1.1, 2.12, 1.15, .82, Y - .02, 'pic4'); door(1.65, Y, 0)
        light('SPOT', (-1.1, Y - 1.1, 3.2), 34, WARM, .05, (-1.1, Y, 2.0), 'key', spot=50)
    if kind == 'vane': armchair((.42, .12, EYE - 1.44), 0, leather((.075, .028, .014))); globe((-.45, Y - .75, 0)); an['lamp'] = lampstand(1.62, Y - .5, 1.38, 26); frame(1.62, 2.4, .8, .6, Y - .02, 'pic1')
    if kind == 'iris':
        for i, x in enumerate((-2.45, -.78, .89, 2.56)): bookcase(x, Y - .2, 1.62, 3.3, rows=8, seed=60 + i)
        table((-1.05, 1.15, 0), 1.5, .7, .96); banker_lamp((-1.18, 1.15, .96), 22, rot=.2); books_flat((-.72, 1.22, .96), 5, 2, .3); an['desk'] = (-1.18, 1.15, 1.2)
        light('AREA', (-1.0, .9, 3.2), 70, WARM, 1.0, (-1.0, Y, 1.7), 'key')
    return an

def metal_silver(): return brass(.14, (.80, .79, .76))
def lampstand(x, y, h, power):
    lathe([(0, 0), (.16, 0), (.16, .02), (.03, .05), (.018, .10), (.018, h - .3), (.03, h - .28), (.012, h - .24), (0, h - .2)], (x, y, 0), brass(), 32); return tuple(table_lamp((x, y, h - .46), power, h=.46, r=.22, strength=3.6, base=brass()))
def globe(loc):
    x, y, z = loc; m = M('globe'); n = m.noise(3.4, 8, .6); m.p(Base_Color=m.mix(m.ramp(n, (.50, 0), (.53, 1)), (.07, .085, .07), (.30, .20, .09)), Roughness=.25, Coat_Weight=.6); ball(.27, (x, y, z + 1.02), m, seg=48); wd = wood(); lathe([(.29, 0), (.36, 0), (.36, .025), (.29, .025)], (x, y, z + 1.0), wd, 48)
    for i in range(4): a = i * math.pi / 2 + .6; tube([(x + .32 * math.cos(a), y + .32 * math.sin(a), z + 1.0), (x + .22 * math.cos(a), y + .22 * math.sin(a), z + .5), (x + .30 * math.cos(a), y + .30 * math.sin(a), z)], .02, wd, spline='BEZIER')

def interview(who, blink=0):
    """A suspect in the chair: three-point light, split over the live groups."""
    an = corner(who); ref = []
    def build(): ref.append(cast.CAST[who](blink=blink))
    X = .42; e = group(who, (X, 0, 0), 0, build); P = ref[0]; e.location.z = EYE - P.ze
    F = (X, 0, EYE - .03); key = -1 if who in ('vivienne', 'crane', 'iris') else 1
    if who == 'clara': key = 1
    light('AREA', (X + key * .95, -1.05, EYE + .55), 8.5, (1, .80, .58), .42, F, 'key'); light('AREA', (X + key * .2, -1.9, EYE - .1), .45, (1, .82, .65), .8, F, 'key'); light('AREA', (X + .75, .95, EYE + .7), 9, WARM, .3, F, 'key', spread=70)
    light('AREA', (X - .95, .85, EYE + .5), 20, MOON, .35, F, 'storm', spread=80); light('AREA', (X - 1.1, -.9, EYE + .4), 5, MOON, .4, F, 'storm')
    light('AREA', (X - 1.0, -.55, EYE - .75), 14, FIRE, .5, F, 'fire'); light('AREA', (-2.2, .2, .5), 40, FIRE, .8, (-1.0, 2.3, 1.2), 'fire')
    if who == 'crane': an['tall'] = (0, 0, 0)
    an['eyeL'] = tuple(P.body.matrix_world @ Vector(P.eL)) ; mw = Vector((X, 0, EYE - P.ze)); an['eyeL'] = tuple(Vector(P.eL) + mw); an['eyeR'] = tuple(Vector(P.eR) + mw); an['face'] = (X, -.08, EYE - .02); an['chest'] = (X, -.05, EYE - .42)
    camera((.16, -1.62, EYE + .02), (.16, 1.0, EYE - .13), 55, 2.8, (X, -.09, EYE)); return an

def portrait():
    """Sir Edmund, painted for the study wall."""
    P = cast.edmund(); z = P.ze; light('AREA', (.6, -.9, z + .5), 11, (1, .82, .6), .35, (0, 0, z)); light('AREA', (-.7, .5, z + .3), 4, (1, .7, .4), .3, (0, 0, z)); w = M('bg'); w.p(Base_Color=w.mix(w.noise(1.4, 6, .6), (.010, .008, .006), (.070, .045, .022)), Roughness=.9); box((4, .1, 4), (0, .8, z), w); light('AREA', (.5, .2, z + .6), 5, (1, .7, .4), .5, (.1, .8, z)); camera((.02, -1.5, z - .02), (0, 0, z - .12), 62); return {}
