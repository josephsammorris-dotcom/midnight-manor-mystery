"""Midnight Manor itself: materials, furniture and the seven locations.

Every room lights itself in named light groups that the game later mixes live:
  key    lamps, candles and chandeliers        fire   the hearth (flickers)        storm   moonlight and lightning
Each builder sets the camera and returns {anchor name: world position} for the live effects (flames, glass, dust).
"""
from kit import *
import random, functools
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
WARM, FIRE, MOON = (1, .66, .34), (1, .36, .10), (.42, .60, 1)
rnd = random.Random(5)
_c = {}
def once(f):
    @functools.wraps(f)
    def g(*a, **kw):
        k = (f.__name__, a, tuple(sorted(kw.items())))
        if k not in _c or _c[k][0] is not bpy.context.scene.world: _c[k] = (bpy.context.scene.world, f(*a, **kw))
        return _c[k][1]
    return g

# ------------------------------------------------------------------ materials
@once
def wood(tone=(.10, .035, .014), rough=.28, scale=1., axis='Z', gloss=.5):
    m = M('wood'); sc = {'Z': (9, 9, .7), 'X': (.7, 9, 9), 'Y': (9, .7, 9)}[axis]; v = m.map(m.obj(), [s * scale for s in sc])
    rnd_ = m.n('ShaderNodeObjectInfo').outputs['Random']; v = m.n('ShaderNodeVectorMath', {'operation': 'ADD'}).outputs[0].node; m.t.links.new(m.map(m.obj(), [s * scale for s in sc]), v.inputs[0]); m.t.links.new(m.math('MULTIPLY', rnd_, 31), v.inputs[1]); v = v.outputs[0]
    g = m.noise(3.5, 7, .62, 1.6, v); f = m.noise(28, 3, .6, .3, v); k = m.math('ADD', m.math('MULTIPLY', g, .8), m.math('MULTIPLY', f, .25))
    c = m.ramp(k, (.3, [t * .28 for t in tone]), (.55, tone), (.78, [min(1, t * 1.9) for t in tone]))
    m.p(Base_Color=c, Roughness=m.math('ADD', rough, m.math('MULTIPLY', m.noise(6, 4), .18)), Coat_Weight=gloss, Coat_Roughness=.12, Normal=m.bump(k, .12, .004)); return m

@once
def parquet(s=.55, rough=.2):
    m = M('parquet'); v = m.map(m.obj(), (s, s, s)); c = m.img(f'{TEX}/parquet.png', v); h = m.img(f'{TEX}/parquet_h.png', v, True)
    m.p(Base_Color=m.mix(.35, c, (.35, .24, .16), 'MULTIPLY'), Roughness=m.math('ADD', rough, m.math('MULTIPLY', m.noise(3, 6, .65), .25)), Coat_Weight=.35, Coat_Roughness=.15, Normal=m.bump(h, .25, .004)); return m

@once
def wallpaper(a=(.018, .040, .032), b=(.055, .085, .055), s=1.55, axis='XZ'):
    m = M('wallpaper'); sep = m.n('ShaderNodeSeparateXYZ', Vector=m.n('ShaderNodeNewGeometry').outputs['Position']).outputs
    v = m.n('ShaderNodeCombineXYZ', X=m.math('MULTIPLY', m.math('ADD', sep[0], sep[1]), s), Y=m.math('MULTIPLY', sep[2], s)).outputs[0]
    k = m.img(f'{TEX}/damask.png', v, True); d = m.noise(2.2, 6, .6)
    m.p(Base_Color=m.mix(m.ramp(d, (.3, .3), (.7, 0)), m.mix(k, a, b), [q * .4 for q in a]), Roughness=m.mix(k, .78, .38), Sheen_Weight=.2, Metallic=m.math('MULTIPLY', k, .35), Normal=m.bump(k, .35, .003)); return m

@once
def brass(rough=.24, col=(.80, .52, .20)):
    m = M('brass'); d = m.noise(9, 6, .65); m.p(Base_Color=m.mix(m.ramp(d, (.4, 0), (.75, .8)), col, (col[0] * .35, col[1] * .3, col[2] * .3)), Metallic=1, Roughness=m.math('ADD', rough - .08, m.math('MULTIPLY', d, .3)), Normal=m.bump(m.noise(40, 4), .06, .003)); return m
@once
def iron(rough=.5): m = M('iron'); m.p(Base_Color=(.018, .018, .02), Metallic=.8, Roughness=rough, Normal=m.bump(m.noise(60, 5, .7), .3, .003)); return m
@once
def marble(base=(.62, .58, .52), vein=(.12, .10, .09), s=2.4, rough=.16):
    m = M('marble'); w = m.noise(s, 10, .62, 2.6); k = m.ramp(m.math('ABSOLUTE', m.math('SUBTRACT', w, .5)), (0, 1), (.045, .12), (.16, 0)); m.p(Base_Color=m.mix(k, m.mix(m.noise(s * .6, 4), base, [b * .75 for b in base]), vein), Roughness=rough, Subsurface_Weight=.05, Coat_Weight=.3); return m
@once
def leather(col=(.16, .030, .018), rough=.36):
    m = M('leather'); v = m.voro(150, feature='DISTANCE_TO_EDGE'); w = m.noise(5, 6, .6); m.p(Base_Color=m.mix(m.ramp(w, (.3, 0), (.7, 1)), [c * .45 for c in col], [c * 1.25 for c in col]), Roughness=m.math('ADD', rough - .08, m.math('MULTIPLY', w, .22)), Normal=m.bump(m.math('ADD', m.ramp(v, (0, 0), (.09, 1)), m.math('MULTIPLY', w, 2)), .3, .002), Coat_Weight=.12); return m
@once
def velvet(col=(.13, .006, .012)):
    m = M('velvet'); m.p(Base_Color=m.mix(m.noise(7, 4), [c * .6 for c in col], col), Roughness=.9, Sheen_Weight=1, Sheen_Roughness=.35, Sheen_Tint=[min(1, c * 4 + .05) for c in col], Normal=m.bump(m.noise(500, 2), .2, .001)); return m
@once
def linen(col=(.62, .59, .53)): m = M('linen'); m.p(Base_Color=m.mix(m.noise(6, 5), [c * .8 for c in col], col), Roughness=.9, Sheen_Weight=.25, Normal=m.bump(m.noise(700, 2), .25, .001)); return m
@once
def plaster(col=(.30, .27, .22)): m = M('plaster'); d = m.noise(1.8, 8, .65); m.p(Base_Color=m.mix(m.ramp(d, (.35, 0), (.75, 1)), col, [c * .55 for c in col]), Roughness=.9, Normal=m.bump(m.noise(30, 6, .7), .15, .006)); return m
@once
def stone(col=(.17, .155, .135), sx=1.9, sz=3.6, wet=.0):
    m = M('stone'); g = m.n('ShaderNodeSeparateXYZ', Vector=m.n('ShaderNodeNewGeometry').outputs['Position']).outputs; wob = m.math('MULTIPLY', m.math('SUBTRACT', m.noise(5, 4), .5), .10)
    v = m.n('ShaderNodeCombineXYZ', X=m.math('ADD', m.math('ADD', g[0], g[1]), wob), Y=m.math('ADD', g[2], wob)).outputs[0]
    b = m.n('ShaderNodeTexBrick', Vector=v, Color1=(.75, .75, .75, 1), Color2=(.35, .35, .35, 1), Mortar=(0, 0, 0, 1), Scale=1.6, Mortar_Size=.022, Mortar_Smooth=.4, Brick_Width=.62, Row_Height=.30)
    n1, n2 = m.noise(9, 8, .68), m.noise(1.1, 5, .6); k = m.math('ADD', m.math('MULTIPLY', b.outputs[0], .7), m.math('MULTIPLY', n1, .6))
    c = m.mix(k, [q * .22 for q in col], [min(1, q * 1.5) for q in col]); c = m.mix(m.ramp(n2, (.45, 0), (.7, .8)), c, (col[0] * .35, col[1] * .42, col[2] * .32))
    m.p(Base_Color=c, Roughness=m.ramp(n2, (.4, .85), (.62, .85 - wet)), Normal=m.bump(m.math('ADD', m.math('MULTIPLY', b.outputs[1], -1.4), m.math('MULTIPLY', n1, .7)), .8, .025)); return m
@once
def flags(col=(.13, .12, .105), wet=.55):
    m = M('flags'); v = m.obj(); b = m.n('ShaderNodeTexBrick', Vector=v, Color1=(.8, .8, .8, 1), Color2=(.4, .4, .4, 1), Mortar=(0, 0, 0, 1), Scale=1, Mortar_Size=.014, Mortar_Smooth=.3, Brick_Width=.9, Row_Height=.62)
    n1, n2 = m.noise(7, 8, .65), m.noise(1.3, 5, .6); m.p(Base_Color=m.mix(m.math('ADD', m.math('MULTIPLY', b.outputs[0], .6), m.math('MULTIPLY', n1, .5)), [c * .25 for c in col], [c * 1.5 for c in col]), Roughness=m.ramp(n2, (.42, .75), (.56, .75 - wet)), Normal=m.bump(m.math('ADD', m.math('MULTIPLY', b.outputs[1], -1), m.math('MULTIPLY', n1, .4)), .6, .015)); return m
@once
def glass(tint=(1, 1, 1), rough=0): m = M('glass'); m.p(Base_Color=tint, Transmission_Weight=1, Roughness=rough, IOR=1.48); return m
@once
def pane(fac=.10, tint=(1, 1, 1)):
    """Window and cabinet glass: a cheap reflective film that lets light straight through."""
    m = M('pane'); g = m.n('ShaderNodeBsdfGlossy', Roughness=.02, Normal=m.bump(m.noise(3, 2), .05, .01)); t = m.n('ShaderNodeBsdfTransparent', Color=tint); f = m.n('ShaderNodeFresnel', IOR=1.5)
    x = m.n('ShaderNodeMixShader', Fac=m.math('ADD', f.outputs[0], fac - .04)); m.t.links.new(t.outputs[0], x.inputs[1]); m.t.links.new(g.outputs[0], x.inputs[2]); m.t.links.new(x.outputs[0], m.out.inputs[0]); return m
@once
def pic(name, rough=.35, bump=True): m = M(name); c = m.img(f'{TEX}/{name}.png', m.uv()); m.p(Base_Color=c, Roughness=rough, Normal=m.bump(m.noise(90, 5, .7), .12, .002), Coat_Weight=.4 if rough < .5 else 0, Coat_Roughness=.2); return m
@once
def flat(col, rough=.6, metal_=0.): m = M('flat'); m.p(Base_Color=m.mix(m.noise(8, 5), [c * .7 for c in col], col), Roughness=rough, Metallic=metal_); return m
@once
def leaf(col=(.022, .075, .018)): m = M('leaf'); m.p(Base_Color=m.mix(m.n('ShaderNodeObjectInfo').outputs['Random'], [c * .5 for c in col], [c * 1.4 for c in col]), Roughness=.35, Subsurface_Weight=.15, Subsurface_Radius=(.3, 1, .2), Subsurface_Scale=.01, Coat_Weight=.3); return m
@once
def book_mat():
    m = M('books'); g = m.attr('rnd'); u = m.n('ShaderNodeSeparateXYZ', Vector=m.uv()).outputs
    c = m.ramp(g, (0, (.09, .012, .010)), (.18, (.018, .035, .022)), (.36, (.10, .045, .018)), (.52, (.012, .018, .045)), (.68, (.16, .09, .035)), (.84, (.045, .012, .02)), (1, (.02, .016, .014)))
    z = u[1]; bands = [m.math('LESS_THAN', m.math('ABSOLUTE', m.math('SUBTRACT', z, p)), w) for p, w in ((.10, .010), (.88, .010), (.80, .005), (.30, .006), (.18, .004))]; k = functools.reduce(lambda a, b: m.math('MAXIMUM', a, b), bands)
    lab = m.math('MULTIPLY', m.math('LESS_THAN', m.math('ABSOLUTE', m.math('SUBTRACT', z, .66)), .075), m.math('GREATER_THAN', m.math('FRACT', m.math('MULTIPLY', g, 7.3)), .45)); txt = m.math('MULTIPLY', lab, m.ramp(m.noise(60, 2, vec=m.uv()), (.5, 0), (.56, 1))); k = m.math('MAXIMUM', k, txt)
    wear = m.noise(14, 6, .7); c = m.mix(m.ramp(wear, (.45, 0), (.8, .55)), c, (.17, .11, .07))
    m.p(Base_Color=m.mix(k, c, (.75, .50, .20)), Metallic=k, Roughness=m.mix(k, .58, .3), Normal=m.bump(m.math('ADD', wear, m.math('MULTIPLY', k, .4)), .3, .002)); return m

# ------------------------------------------------------------------ architecture
def floor(w, d, mat, y0=0, z=0): return mesh('floor', [(-w / 2, y0, z), (w / 2, y0, z), (w / 2, y0 + d, z), (-w / 2, y0 + d, z)], [(0, 1, 2, 3)], mat)

CORNICE = [(0, 0), (.02, 0), (.03, .03), (.06, .05), (.07, .10), (.12, .13), (.13, .17), (.19, .20), (.20, .25), (0, .25)]
SKIRT = [(0, 0), (.035, 0), (.035, .15), (.028, .17), (.03, .19), (.012, .21), (0, .22)]
DADO = [(0, 0), (.02, .005), (.035, .02), (.05, .035), (.05, .05), (0, .055)]
def wall(a, b, h=3.4, paper=None, wd=None, dado=1.05, panel=.62, cornice=True, holes=()):
    """A panelled wall from a to b (2-D); the room is on the left-hand side walking a -> b. holes: [(start, end, bottom, top)]."""
    wd = wd or wood(); paper = paper or wallpaper(); A, B = Vector((*a, 0)), Vector((*b, 0)); L = (B - A).length; d = (B - A) / L; inn = Vector((-d.y, d.x, 0)); ang = math.atan2(d.y, d.x)
    def put(s, z, off): return A + d * s + inn * off + Vector((0, 0, z))
    xs = sorted({0, L, *[q for ho in holes for q in ho[:2]]}); 
    for s0, s1 in zip(xs, xs[1:]):
        ho = [q for q in holes if q[0] <= s0 + 1e-6 and q[1] >= s1 - 1e-6]; spans = [(0, h)] if not ho else [(0, ho[0][2]), (ho[0][3], h)]
        for z0, z1 in spans:
            for za, zb, m in ((z0, min(z1, dado), wd), (max(z0, dado), z1, paper)):
                if zb - za > .001: mesh('wall', [put(s0, za, 0), put(s1, za, 0), put(s1, zb, 0), put(s0, zb, 0)], [(0, 1, 2, 3)], m)
        if not ho or ho[0][2] > dado * .8:
            if dado > .5:
                n = max(1, round((s1 - s0) / panel)); w = (s1 - s0) / n
                for i in range(n):
                    c = s0 + w * (i + .5); zc = .22 + (dado - .22) / 2
                    for sz, loc, off in (((w - .16, .018, dado - .40), c, .006),): box(sz, put(loc, zc, off), wd, (0, 0, ang), .012, 3)
                    for q in (-1, 1): box((.022, .022, dado - .34), put(c + q * (w / 2 - .065), zc, .008), wd, (0, 0, ang), .008); box((w - .11, .022, .022), put(c, zc + q * (dado / 2 - .175), .008), wd, (0, 0, ang), .008)
                profile_run([(-x, z) for x, z in DADO], put(s0, dado, 0), put(s1, dado, 0), wd)
            profile_run([(-x, z) for x, z in SKIRT], put(s0, 0, 0), put(s1, 0, 0), wd)
    if cornice: profile_run([(-x, z) for x, z in CORNICE], put(0, h - .25, 0), put(L, h - .25, 0), plaster()); profile_run([(-x * .4, z * .5) for x, z in DADO], put(0, h - .55, 0), put(L, h - .55, 0), wd)

def curtain(x, y, z0, z1, w, mat, rot=0, folds=7, tied=True, seed=0):
    nu, nv = folds * 12, 40; V = []; r = random.Random(seed); ph = [r.random() * 6 for _ in range(4)]
    for j in range(nv):
        t = j / (nv - 1); z = z1 + (z0 - z1) * t; pinch = 1 - (.52 * math.exp(-((t - .62) / .16) ** 2) + .22 * smooth(.62, 1, t) if tied else 0)
        for i in range(nu):
            u = i / (nu - 1); X = (u if rot >= 0 else u) * w * pinch; a = u * folds * 2 * math.pi; dy = (.045 + .025 * t) * math.sin(a + .5 * math.sin(t * 3 + ph[0])) * pinch ** -.4 + .015 * math.sin(a * .5 + ph[1] + t * 2); V.append((X, dy, z))
    o = mesh('curtain', V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], mat, None, True); o.location = (x, y, 0); o.rotation_euler = (0, 0, rot); mod(o, 'SOLIDIFY', thickness=.008); return o
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def window(x, y, w=1.3, z0=.75, z1=3.0, rot=0, cm=None, power=260, cols=3, rows=5, drape=True, sky=1.):
    """A tall sash window in a wall whose room side is -y (before rotation). Storm light pours through it."""
    e = bpy.data.objects.new('win', None); link(e); wd = wood((.05, .02, .01)); k = []
    k.append(mesh('pane', [(-w / 2, .05, z0), (w / 2, .05, z0), (w / 2, .05, z1), (-w / 2, .05, z1)], [(0, 1, 2, 3)], pane(.08)))
    for s in (-1, 1): k.append(box((.09, .16, z1 - z0 + .18), (s * (w / 2 + .03), 0, (z0 + z1) / 2), wd, bev=.012)); k.append(box((w + .3, .16, .10), (0, 0, z1 + .04 if s > 0 else z0 - .04), wd, bev=.012))
    k.append(box((w + .36, .30, .05), (0, -.08, z0 - .09), wd, bev=.012))
    for i in range(1, cols): k.append(box((.028, .05, z1 - z0), (-w / 2 + w * i / cols, .04, (z0 + z1) / 2), wd, bev=.006))
    for i in range(1, rows): k.append(box((w, .05, .028 if i != rows // 2 else .06), (0, .04, z0 + (z1 - z0) * i / rows), wd, bev=.006))
    sm = M('sky'); n = sm.noise(1.1, 7, .6, .6); g = sm.n('ShaderNodeSeparateXYZ', Vector=sm.obj()).outputs; sm.p(Base_Color=0, Emission_Color=sm.mix(sm.ramp(n, (.35, 0), (.7, 1)), (.012, .02, .05), (.16, .24, .42)), Emission_Strength=.55 * sky)
    b = mesh('skyplane', [(-3.2, 1.6, z0 - 2), (3.2, 1.6, z0 - 2), (3.2, 1.6, z1 + 2.5), (-3.2, 1.6, z1 + 2.5)], [(0, 1, 2, 3)], sm); b.lightgroup = 'storm'; k.append(b)
    if power: k.append(light('AREA', (.5, 1.35, z1 + .5), power, MOON, 1.2, (0, -1.6, .4), 'storm', size_y=1.6, spread=70))
    if drape:
        cm = cm or velvet(); k += [curtain(-w / 2 - .42, -.17, .03, z1 + .22, .62, cm, seed=1), curtain(w / 2 - .2, -.17, .03, z1 + .22, .62, cm, seed=2)]
        k[-1].scale.x = -1; k[-1].location.x = w / 2 + .42; k.append(cyl(.022, w + 1.2, (0, -.17, z1 + .24), brass(), (0, math.pi / 2, 0)))
        for s in (-1, 1): k.append(ball(.045, (s * (w / 2 + .62), -.17, z1 + .24), brass()))
        k.append(box((w + 1.15, .22, .34), (0, -.13, z1 + .36), cm, bev=.03))
    for o in k: o.parent = e
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rot); return e

def frame(x, z, w, h, y, image=None, mat=None, rot=(0, 0, 0), fw=.07, rim=None):
    """A gilt picture frame hung on a wall facing -y."""
    e = bpy.data.objects.new('frame', None); link(e); g = rim or brass(.34, (.62, .40, .15)); ks = []; pr = [(0, 0), (0, .035), (.012, .045), (.022, .032), (.045, .038), (.06, .022), (fw, .02), (fw, 0)]
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; V, F = [], []; n = len(pr)
    for (cx, cz) in c:
        for a, b in pr: V.append((cx - math.copysign(a - .0, cx) + math.copysign(fw, cx), -b, cz - math.copysign(a, cz) + math.copysign(fw, cz)))
    for i in range(4): F += [(i * n + j, i * n + j + 1, ((i + 1) % 4) * n + j + 1, ((i + 1) % 4) * n + j) for j in range(n - 1)]
    ks.append(mesh('rim', V, F, g)); ks.append(mesh('canvas', [(-w / 2, -.012, -h / 2), (w / 2, -.012, -h / 2), (w / 2, -.012, h / 2), (-w / 2, -.012, h / 2)], [(0, 1, 2, 3)], mat or pic(image), [(0, 0), (1, 0), (1, 1), (0, 1)]))
    for o in ks: o.parent = e
    e.location = (x, y, z); e.rotation_euler = rot; return e

# ------------------------------------------------------------------ furniture
def bookcase(x, y, w=1.6, h=2.9, d=.34, rows=7, rot=0, wd=None, gaps=.10, seed=0, bottom=.12):
    """Shelves facing -y, filled with individually sized, leaning books (one mesh)."""
    r = random.Random(seed); wd = wd or wood(); e = bpy.data.objects.new('case', None); link(e); ks = []
    for s in (-1, 1): ks.append(box((.05, d, h), (s * w / 2, 0, h / 2), wd)); ks.append(box((.075, .03, h - .1), (s * w / 2, -d / 2 - .005, h / 2), wd, bev=.01))
    ks += [box((w, .02, h), (0, d / 2, h / 2), wd), box((w + .12, d + .06, .07), (0, 0, h), wd, bev=.018), box((w + .18, d + .1, .035), (0, 0, h + .05), wd, bev=.012), box((w + .06, d + .03, bottom), (0, 0, bottom / 2), wd, bev=.01)]
    V, F, U, A = [], [], [], []; sh = (h - bottom - .06) / rows
    for j in range(rows):
        z = bottom + j * sh; ks.append(box((w, d - .02, .028), (0, 0, z + .014), wd, bev=.006)); X = -w / 2 + .035
        while X < w / 2 - .06:
            if r.random() < gaps * .35: X += r.uniform(.05, .22); continue
            run = r.randint(3, 11); hh = sh * r.uniform(.62, .84); g = r.random(); tw = r.uniform(.022, .05)
            for _ in range(run):
                t = tw * r.uniform(.9, 1.1) if r.random() < .6 else r.uniform(.018, .055)
                if X + t > w / 2 - .035: break
                bh = min(sh - .05, hh * (1 if r.random() < .6 else r.uniform(.85, 1.1))); bd = r.uniform(.16, .22); y0 = -d / 2 + .035 + r.uniform(0, .02); lean = r.uniform(-.012, .012) if r.random() < .12 else 0; col = min(1, max(0, g + r.uniform(-.03, .03))) if r.random() < .75 else r.random(); n = len(V); zz = z + .029
                cs = [(X, y0 + .006), (X + t * .18, y0), (X + t * .82, y0), (X + t, y0 + .006), (X + t, y0 + bd), (X, y0 + bd)]
                for q in cs: V.append((*q, zz))
                for q in cs: V.append((q[0] + lean * bh * 6, q[1], zz + bh))
                for i in range(6): F.append((n + i, n + (i + 1) % 6, n + 6 + (i + 1) % 6, n + 6 + i)); U += [(i / 6 + g * 9, 0), (i / 6 + .16 + g * 9, 0), (i / 6 + .16 + g * 9, 1), (i / 6 + g * 9, 1)]
                F.append(tuple(n + 6 + i for i in range(6))); U += [(0, .5)] * 6; A += [col] * 12; X += t + .0015
    ks.append(mesh('books', V, F, book_mat(), U, attrs={'rnd': A}))
    for o in ks: o.parent = e
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rot); return e

def group(name, loc, rot, build):
    """Builds objects around the origin, then moves them together."""
    before = set(bpy.data.objects); r = build(); e = bpy.data.objects.new(name, None); link(e)
    for o in set(bpy.data.objects) - before - {e}:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, rot) if not hasattr(rot, '__len__') else rot; return e

def armchair(loc, rot=0, mat=None):
    """A buttoned wing chair."""
    mt = mat or leather(); wd = wood()
    def cushion(size, l, r=(0, 0, 0), b=.06): o = box(size, l, mt, r, bev=b, seg=6); mod(o, 'SUBSURF', levels=1, render_levels=2); return o
    def build():
        cushion((.62, .66, .20), (0, -.02, .42)); cushion((.72, .74, .20), (0, 0, .28), b=.03)
        nx, nz = 33, 41; V = []                                                   # deep-buttoned back
        for j in range(nz):
            for i in range(nx):
                u, v = i / (nx - 1) * 2 - 1, j / (nz - 1); x = u * (.33 + .02 * v); z = .46 + v * .78 + .03 * math.cos(u * 1.6); y = .26 + .12 * v - .02; e = min(1, (1 - abs(u)) * 7, (1 - v) * 8, v * 9 + .3); cu, cv = u * 2.5, v * 5
                btn = max(math.exp(-(((cu + .5 * (k % 2) + 50.5) % 1 - .5) ** 2 + (cv - k) ** 2) * 26) for k in range(1, 5)); dg = abs(((cu + cv * .5) % 1) - .5) * 2, abs(((cu - cv * .5) % 1) - .5) * 2; V.append((x, y - .075 * math.sqrt(max(0, e)) + .05 * btn * e + .012 * (max(dg) ** 14) * e, z))
        o = mesh('back', V, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)], mt, None, True); mod(o, 'SUBSURF', levels=1, render_levels=1)
        for k in range(1, 5):
            for b in range(-3, 4):
                u = (b + .5 * (k % 2 == 0)) / 2.5 + .0; 
                if abs(u) < .85: ball(.011, (u * .34, .27 + .12 * k / 5 - .038, .46 + k / 5 * .78), brass(), (1, .5, 1), 12)
        cushion((.74, .14, .86), (0, .38, .88), (-.15, 0, 0), .05)
        for s in (-1, 1):
            cushion((.13, .66, .32), (s * .38, -.02, .50)); o = cyl(.082, .70, (s * .39, -.03, .68), mt, (math.pi / 2, 0, 0)); cushion((.10, .30, .56), (s * .37, .22, .96), (-.15, s * .06, 0), .045)
            for q in (-.30, .32): lathe([(.014, 0), (.018, .02), (.03, .07), (.02, .12), (.034, .16), (.034, .20)], (s * .32, q, 0), wd, 20)
    return group('chair', loc, rot, build)

def table(loc, w, d, h, rot=0, wd=None, axis='X', leg=.045):
    wd = wd or wood()
    def build():
        box((w, d, .045), (0, 0, h - .022), wd, bev=.014, seg=4); box((w - .12, d - .12, .10), (0, 0, h - .095), wd, bev=.006)
        for sx in (-1, 1):
            for sy in (-1, 1): lathe([(.018, 0), (.026, .03), (.016, .06), (.022, .12), (.034, .30), (.040, .44), (.024, .50), (.038, .53), (.038, h - .05)], (sx * (w / 2 - .09), sy * (d / 2 - .09), 0), wd, 24)
    return group('table', loc, rot, build)

def desk(loc, rot=0):
    wd = wood((.085, .028, .011))
    def build():
        box((1.75, .88, .05), (0, 0, .765), wd, bev=.016, seg=4); box((1.56, .70, .004), (0, 0, .7925), leather((.012, .06, .032), .42), bev=0)
        for s in (-1, 1):
            box((.46, .76, .66), (s * .60, 0, .40), wd, bev=.008)
            for i in range(3):
                for f in (-1, 1): box((.39, .02, .19), (s * .60, f * .385, .20 + i * .215), wd, bev=.008); lathe([(0, 0), (.018, 0), (.010, .012), (.014, .022), (0, .028)], (s * .60, f * .395, .20 + i * .215), brass(), 16, (-f * math.pi / 2, 0, 0))
            box((.50, .80, .08), (s * .60, 0, .04), wd, bev=.012)
        box((.74, .72, .11), (0, 0, .69), wd, bev=.006)
    return group('desk', loc, rot, build)

def banker_lamp(loc, power=9, col=(.02, .20, .09), rot=0):
    x, y, z = loc; b = brass()
    lathe([(0, 0), (.085, 0), (.085, .012), (.05, .022), (.016, .035), (.012, .09), (.018, .11), (.010, .14), (.010, .30), (0, .31)], loc, b, 40)
    V, F = [], []; n, m_ = 17, 21
    for i in range(m_):
        t = i / (m_ - 1) * 2 - 1
        for j in range(n): a = math.pi * j / (n - 1); r = .068 * (1 - .18 * t ** 4); V.append((t * .14, r * math.cos(a), .052 * math.sin(a) * (1 - .1 * t ** 4)))
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m_ - 1) for j in range(n - 1)]
    g = M('shade'); g.p(Base_Color=col, Transmission_Weight=.35, Roughness=.12, Subsurface_Weight=.4, Subsurface_Scale=.02, Coat_Weight=1, Emission_Color=col, Emission_Strength=1.6); o = mesh('shade', V, F, g, None, True); mod(o, 'SOLIDIFY', thickness=.004); o.location = (x, y, z + .29); o.rotation_euler = (.25, 0, rot); o.lightgroup = 'key'
    light('AREA', (x, y - .0, z + .30), power, WARM, .20, (x, y - .02, z), 'key', size_y=.08); light('POINT', (x, y, z + .27), power * .12, WARM, .03)

def table_lamp(loc, power=30, shade=(1, .56, .25), h=.46, r=.19, strength=3.2, base=None):
    x, y, z = loc; lathe([(0, 0), (.075, 0), (.08, .015), (.04, .03), (.025, .06), (.06, .14), (.068, .19), (.045, .25), (.015, .29), (.012, h - .06)], loc, base or brass(), 40)
    m = M('lampshade'); g = m.n('ShaderNodeSeparateXYZ', Vector=m.gen()).outputs[2]; pl = m.n('ShaderNodeTexWave', {'bands_direction': 'X'}, Vector=m.gen(), Scale=1).outputs[1]
    m.p(Base_Color=(.65, .45, .28), Roughness=.9, Emission_Color=shade, Emission_Strength=m.math('MULTIPLY', m.ramp(g, (0, 1), (.4, .8), (1, .35)), strength)); s = lathe([(r, 0), (r * .96, .03), (r * .60, .24)], (x, y, z + h - .08), m, 48); s.lightgroup = 'key'
    light('POINT', (x, y, z + h + .22), power * .5, WARM, .05); light('POINT', (x, y, z + h - .09), power * .5, WARM, .05); return Vector((x, y, z + h))

def candle(loc, h=.16, r=.012, power=3, lit=True, holder=True):
    x, y, z = loc; wx = M('wax'); wx.p(Base_Color=(.82, .73, .55), Subsurface_Weight=.8, Subsurface_Radius=(1, .5, .2), Subsurface_Scale=.012, Roughness=.4)
    if holder: lathe([(0, 0), (.045, 0), (.048, .006), (.012, .016), (.010, .04), (.018, .045), (.018, .06), (0, .06)], loc, brass(), 32); z += .055
    lathe([(0, 0), (r, 0), (r, h - .008), (r * .82, h), (r * .4, h - .004), (0, h - .004)], (x, y, z), wx, 24); tube([(x, y, z + h - .004), (x + .001, y, z + h + .009)], .0011, flat((.01, .01, .01)))
    if lit: light('POINT', (x, y - .0, z + h + .035), power, (1, .55, .22), .012, group='key')
    return Vector((x, y, z + h + .026))

def candelabra(loc, power=3, arms=2, h=.42):
    x, y, z = loc; b = brass(); lathe([(0, 0), (.09, 0), (.09, .012), (.05, .03), (.015, .05), (.012, .12), (.028, .15), (.012, .19), (.010, h - .06), (.022, h - .04), (.022, h - .02), (0, h - .02)], loc, b, 40); out = [candle((x, y, z + h - .03), .15, power=power, holder=False)]
    for s in (-1, 1):
        for k in range(1, arms):
            tube([(x, y, z + h * .52), (x + s * .07 * k, y, z + h * .42), (x + s * .15 * k, y, z + h * .55), (x + s * .15 * k, y, z + h - .11)], .006, b, spline='BEZIER'); lathe([(0, 0), (.03, .01), (.032, .016), (.016, .02), (.018, .04), (0, .04)], (x + s * .15 * k, y, z + h - .115), b, 28); out.append(candle((x + s * .15 * k, y, z + h - .08), .13, power=power, holder=False))
    return out

def sconce(x, y, z, rot=0, power=14):
    e = []; c, s = math.cos(rot), math.sin(rot); f = lambda a, b, h: (x + a * c - b * s, y + a * s + b * c, z + h); lathe([(0, 0), (.05, 0), (.055, .01), (.03, .02), (0, .024)], f(0, 0, 0), brass(), 32, (math.pi / 2, 0, rot)).scale = (1, 1.8, 1)
    m = M('sc'); m.p(Base_Color=(.8, .6, .4), Emission_Color=(1, .58, .26), Emission_Strength=5, Roughness=.5)
    for k in (-1, 1): tube([f(0, -.01, -.02), f(k * .05, -.06, -.06), f(k * .09, -.08, .0), f(k * .09, -.08, .03)], .005, brass(), spline='BEZIER'); o = lathe([(.018, 0), (.045, .035), (.05, .07), (.038, .10)], f(k * .09, -.08, .035), m, 32); o.lightgroup = 'key'; e.append(light('POINT', f(k * .09, -.10, .15), power / 2, WARM, .04))
    return Vector(f(0, -.08, .1))

def fireplace(x, y, power=95, over=True):
    """A carved marble chimneypiece on a wall facing -y, with a lit grate."""
    mb = marble((.10, .10, .095), (.45, .42, .36), 2.2); dk = M('soot'); dk.p(Base_Color=(.012, .010, .009), Roughness=.95, Normal=dk.bump(dk.noise(20, 5), .6, .02)); ir = iron()
    for s in (-1, 1): box((.24, .22, 1.12), (x + s * .74, y - .11, .56), mb, bev=.012); box((.17, .02, .80), (x + s * .74, y - .225, .58), mb, bev=.01); box((.28, .26, .12), (x + s * .74, y - .13, .06), mb, bev=.012); box((.28, .26, .07), (x + s * .74, y - .13, 1.09), mb, bev=.015); lathe([(0, 0), (.05, 0), (.055, .012), (.03, .02), (.02, .03), (0, .03)], (x + s * .74, y - .235, .90), mb, 32, (math.pi / 2, 0, 0))
    box((1.72, .22, .26), (x, y - .11, 1.02), mb, bev=.012); box((.60, .02, .15), (x, y - .23, 1.02), mb, bev=.012); box((1.95, .36, .06), (x, y - .16, 1.185), mb, bev=.018, seg=4)
    V = [(-.62, 0, 0), (.62, 0, 0), (.62, 0, .90), (-.62, 0, .90), (-.40, .42, 0), (.40, .42, 0), (.40, .36, .90), (-.40, .36, .90)]; o = mesh('firebox', V, [(4, 5, 6, 7), (0, 4, 7, 3), (5, 1, 2, 6), (0, 1, 5, 4), (3, 7, 6, 2)], dk); o.location = (x, y - .02, 0)
    box((1.9, .55, .05), (x, y - .30, .025), mb, bev=.008)
    for i in range(9): cyl(.007, .34, (x - .32 + i * .08, y + .02, .25), ir, (0, 0, 0), 12)
    for z in (.12, .40): box((.74, .014, .014), (x, y + .02, z), ir)
    for s in (-1, 1): lathe([(.02, 0), (.028, .02), (.012, .05), (.012, .42), (.03, .46), (.018, .50), (0, .52)], (x + s * .40, y - .01, .04), brass(), 24)
    em = M('ember'); k = em.ramp(em.noise(16, 5, .7), (.42, 0), (.62, 1)); em.p(Base_Color=(.015, .01, .008), Roughness=.95, Emission_Color=em.mix(k, (.9, .08, .005), (1, .42, .08)), Emission_Strength=em.math('MULTIPLY', k, 4), Normal=em.bump(em.noise(30, 5), .8, .01))
    for i, (a, b, c, r, t) in enumerate([(-.10, .14, .21, .055, .1), (.12, .16, .20, .05, -.2), (.0, .20, .29, .05, .35), (.02, .10, .28, .042, -.15)]): o = cyl(r, .56, (x + a * .6, y + b, c), em, (0, math.pi / 2, t), 14); o.lightgroup = 'fire'
    for i in range(46): o = ball(rnd.uniform(.012, .03), (x + rnd.uniform(-.3, .3), y + rnd.uniform(.05, .28), .13 + rnd.uniform(0, .04)), em, (1, 1, .7), 8); o.lightgroup = 'fire'
    light('AREA', (x, y - .06, .42), power, FIRE, .60, (x, y - 2.5, .5), 'fire', size_y=.40); light('POINT', (x, y + .10, .46), power * .16, FIRE, .12, group='fire')
    box((1.42, .035, .09), (x, y - .66, .14), brass(.16), bev=.012)                # the fender
    for s in (-1, 1): box((.035, .42, .09), (x + s * .70, y - .46, .14), brass(.16), bev=.012); lathe([(0, 0), (.03, 0), (.02, .02), (.02, .10), (.035, .13), (.02, .165), (0, .17)], (x + s * .70, y - .66, .05), brass(.16), 24)
    return {'fire': (x, y + .08, .22)}

def books_flat(loc, n=3, seed=0, rot=.2):
    r = random.Random(seed); z = loc[2]
    for i in range(n):
        t = r.uniform(.025, .05); w, d = r.uniform(.15, .19), r.uniform(.21, .26); a = rot + r.uniform(-.25, .25); c = r.choice([(.10, .012, .012), (.015, .04, .025), (.09, .045, .018), (.015, .02, .05)])
        box((w, d, t), (loc[0], loc[1], z + t / 2), leather(c, .5), (0, 0, a), .004); box((w * .97, d * .96, t * .74), (loc[0] + .006 * math.cos(a), loc[1] + .006 * math.sin(a), z + t / 2), linen((.6, .52, .38)), (0, 0, a), 0); z += t

def sheets(loc, n=3, seed=0, img='paper', w=.17, spread=.05):
    r = random.Random(seed)
    for i in range(n): h = w * 1.33; o = mesh('page', [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, .0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], pic(img, .85), [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = (loc[0] + r.uniform(-1, 1) * spread, loc[1] + r.uniform(-1, 1) * spread, loc[2] + .0015 * (i + 1)); o.rotation_euler = (0, 0, r.uniform(-.7, .7))

def rug(loc, w, d, img='rug', rot=0):
    m = M(img); u = m.uv(); m.p(Base_Color=m.img(f'{TEX}/{img}.png', u), Roughness=.95, Sheen_Weight=.35, Normal=m.bump(m.noise(260, 3), .5, .004)); o = mesh('rug', [(-w / 2, -d / 2, .008), (w / 2, -d / 2, .008), (w / 2, d / 2, .008), (-w / 2, d / 2, .008)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; o.rotation_euler = (0, 0, rot); mod(o, 'SOLIDIFY', thickness=.008); return o

def door(x, y, rot=0, open_=0, w=.92, h=2.15, wd=None, side=1):
    """A six-panel door in a frame on a wall facing -y; open_ swings it into the room."""
    wd = wd or wood((.075, .026, .011))
    def build():
        for s in (-1, 1): box((.13, .12, h + .12), (s * (w / 2 + .065), -.02, h / 2 + .05), wd, bev=.012); box((.05, .14, h + .1), (s * (w / 2 + .11), -.03, h / 2 + .05), wd, bev=.012)
        box((w + .40, .15, .16), (0, -.03, h + .10), wd, bev=.018); box((w + .5, .19, .04), (0, -.04, h + .20), wd, bev=.012)
        def leaf_():
            box((w, .045, h), (side * w / 2, 0, h / 2), wd, bev=.004)
            for r, (zc, ph) in enumerate([(.38, .52), (1.08, .62), (1.80, .50)]):
                for s in (-1, 1): 
                    for f in (-1, 1): box((w * .33, .014, ph), (side * w / 2 + s * w * .215, f * .024, zc), wd, bev=.013, seg=3)
            for f in (-1, 1): lathe([(0, 0), (.026, 0), (.026, .006), (.010, .012), (.010, .04), (.028, .05), (.032, .068), (.020, .085), (0, .088)], (side * (w - .08), f * .024, 1.0), brass(), 28, (-f * math.pi / 2, 0, 0)); box((.045, .004, .17), (side * (w - .08), f * .026, .98), brass(), bev=.004)
        group('leaf', (-side * w / 2, 0, 0), -side * open_, leaf_)
    return group('door', (x, y, 0), rot, build)

def chandelier(x, y, z, r=.55, n=8, power=150, chain=1.):
    b = brass(); lathe([(0, -.34), (.02, -.32), (.05, -.27), (.02, -.22), (.05, -.14), (.09, -.08), (.05, 0), (.02, .06), (.035, .14), (.012, .2), (.012, chain)], (x, y, z), b, 32); out = []; g = glass((1, .97, .92))
    for i in range(n):
        a = 2 * math.pi * i / n + .2; c, s = math.cos(a), math.sin(a); P = lambda q, h: (x + c * q, y + s * q, z + h); tube([P(.05, -.08), P(r * .45, -.24), P(r * .9, -.16), P(r, .0)], .008, b, spline='BEZIER'); lathe([(0, 0), (.045, .012), (.047, .02), (.016, .024), (.016, .05), (0, .05)], P(r, -.01), b, 24); out.append(candle(P(r, .035), .11, .011, holder=False, lit=False))
        for k in range(3): lathe([(0, -.03), (.009, -.008), (.0, .012)], P(r - .02 + .02 * k, -.05 - .035 * k), g, 6, smooth=False)
        for t in np.linspace(.1, .9, 9): ball(.0085, P(r * t, .12 * (1 - t) - .16 * math.sin(t * math.pi) + .02), g, seg=8)
    light('POINT', (x, y, z + .20), power, WARM, r * .7, group='key'); return out

def bottle(loc, mat=None, rot=(0, 0, 0), s=1, wax=(.10, .008, .01)):
    mt = mat or glass_bottle(); lathe([(0, .012), (.034, 0), (.038, .01), (.038, .185), (.030, .215), (.0145, .24), (.0145, .30), (.017, .302), (.017, .312), (0, .312)], loc, mt, 24, rot, s); lathe([(.0155, .262), (.0162, .29), (.0185, .30), (.0185, .316), (0, .318)], loc, flat(wax, .35), 20, rot, s)
@once
def glass_bottle(): m = M('bottle'); m.p(Base_Color=(.006, .014, .006), Roughness=.09, Specular_IOR_Level=.7, Coat_Weight=1, Coat_Roughness=.05); return m

def snifter(loc, fill=True, lip=False):
    lathe([(0, 0), (.034, .001), (.030, .004), (.005, .010), (.004, .045), (.02, .055), (.040, .085), (.043, .11), (.032, .15), (.0308, .15), (.0415, .11), (.0385, .086), (.018, .058), (0, .054)], loc, glass(), 48)
    if fill: b = M('brandy'); b.p(Base_Color=(.85, .30, .04), Transmission_Weight=1, IOR=1.36, Roughness=0); lathe([(0, .056), (.018, .060), (.034, .080), (.035, .082), (0, .082)], loc, b, 40)

def owl(loc, s=1, rot=0, polished=True):
    """The bronze owl bookend."""
    b = brass(.2, (.42, .24, .11)) if polished else flat((.10, .075, .05), .75, .5); e = metal_eye()
    def build():
        box((.15, .12, .025), (0, 0, .0125), b, bev=.006); o = lathe([(0, .02), (.045, .025), (.060, .06), (.064, .10), (.054, .145), (.040, .165), (.044, .175), (.052, .20), (.048, .232), (.028, .248), (0, .252)], (0, 0, 0), b, 40); o.scale = (1, .86, 1)
        fe = [ (z, a) for z in np.arange(.05, .16, .014) for a in np.arange(-1.3, 1.31, .26)]
        for i, (z, a) in enumerate(fe): r = .062 - .3 * abs(z - .1) ** 1.3; ball(.0095, (r * math.sin(a + (i // 11 % 2) * .13), -r * .86 * math.cos(a), z), b, (.9, .45, 1.3), 10)
        for q in (-1, 1):
            o = ball(.05, (q * .056, .008, .098), b, (.32, .75, 1.25), 24); o.rotation_euler = (.1, q * .12, 0)
            lathe([(.0185, 0), (.021, .004), (.016, .008), (.012, .004), (0, .004)], (q * .021, -.036, .208), b, 32, (math.pi / 2, 0, 0)); ball(.0115, (q * .021, -.041, .208), e, seg=20)
            tube([(q * .028, -.008, .232), (q * .036, -.012, .252), (q * .040, -.022, .272), (q * .037, -.034, .285)], .012, b, [1.1, .85, .45, .06])        # the curved, pointed ears
            for t in (-.012, 0, .012): ball(.007, (q * .026 + t, -.052, .03), b, (.7, 1.6, .8), 10)
        tube([(0, -.044, .205), (0, -.056, .194), (0, -.054, .180)], .0075, b, [1, .8, .1]); box((.012, .14, .17), (-.07, 0, .10), b, bev=.004) if False else None
    o = group('owl', loc, rot, build); o.scale = (s, s, s); return o
@once
def metal_eye(): m = M('owleye'); m.p(Base_Color=(.95, .45, .04), Roughness=.05, Coat_Weight=1, Emission_Color=(1, .4, .05), Emission_Strength=.25); return m

def typewriter(loc, rot=0):
    bk = M('enamel'); bk.p(Base_Color=(.006, .006, .007), Roughness=.14, Coat_Weight=1, Coat_Roughness=.05); ch = brass(.18, (.72, .70, .66))
    def build():
        extrude([(-.17, 0), (.17, 0), (.17, .05), (.06, .13), (.05, .19), (-.12, .19), (-.17, .12)], .30, bk, rot=(0, 0, math.pi / 2), bev=.012)
        o = cyl(.024, .34, (0, .06, .225), flat((.012, .012, .012), .5), (0, math.pi / 2, 0)); 
        for s in (-1, 1): cyl(.022, .02, (s * .19, .06, .225), ch, (0, math.pi / 2, 0)); lathe([(0, 0), (.055, 0), (.057, .012), (.02, .014), (.012, .022), (0, .022)], (s * .085, .03, .19), ch, 40)
        box((.40, .03, .012), (0, .095, .215), ch); tube([(-.21, .05, .24), (-.24, .02, .27), (-.25, -.04, .28)], .004, ch, spline='BEZIER')
        for r in range(4):
            for k in range(11): x = (k - 5) * .0265 + r * .007 - .01; y, z = -.055 - r * .031, .125 - r * .024; cyl(.0105, .005, (x, -y * -1 - .03, z), bk, (.25, 0, 0), 18); o = lathe([(.0103, -.002), (.0118, 0), (.0103, .0035)], (x, y - .03, z), ch, 18, (.25, 0, 0)); cyl(.002, .05, (x, y - .025, z - .026), ch, seg=6)
        cyl(.007, .20, (0, -.205, .045), bk, (0, math.pi / 2, 0))
        o = mesh('sheet', [(-.105, .045 + .02 * math.sin(t * 2) + .05 * t, .235 + .24 * t) for t in np.linspace(0, 1, 9)] + [(.105, .045 + .02 * math.sin(t * 2) + .05 * t, .235 + .24 * t) for t in np.linspace(0, 1, 9)], [(i + 9, i + 10, i + 1, i) for i in range(8)], pic('paper', .85), [q for i in range(8) for q in ((1, .4 + i * .075), (1, .475 + i * .075), (0, .475 + i * .075), (0, .4 + i * .075))], True)
        for i in range(17): a = (i - 8) / 8; tube([(a * .03, -.02, .17), (a * .06, .0, .192), (a * .075, .025, .196)], .0014, ch)
    return group('typewriter', loc, rot, build)

def palm(loc, h=1.8, n=13, seed=0, pot=True, spread=1.):
    r = random.Random(seed); x, y, z = loc
    if pot: lathe([(0, 0), (.15, 0), (.19, .10), (.22, .30), (.245, .33), (.245, .37), (.21, .37), (.20, .33), (0, .33)], loc, r.choice([marble((.32, .13, .07), (.18, .07, .04), 3, .6), brass(.4)]), 40); z += .33
    for i in range(n):
        a = i * 2.4 + r.random(); L = h * r.uniform(.7, 1.05); up = r.uniform(.5, 1.25); st = [Vector((x, y, z)) + Vector((math.cos(a) * L * spread * .62 * t ** 1.25, math.sin(a) * L * spread * .62 * t ** 1.25, L * (up * t - .62 * up * t ** 2.6))) for t in np.linspace(0, 1, 26)]
        tube(st, .007, leaf((.05, .07, .02)), [1.3 - t for t in np.linspace(0, 1, 26)]); V, F = [], []
        for k in range(5, 26):
            t = k / 25; d = (st[k] - st[k - 1]).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized(); l = .34 * h / 1.8 * math.sin(min(1, (t - .1) * 1.15) * math.pi) ** .6 + .03
            for s in (-1, 1): p = st[k]; e = p + (sd * s * .85 + d * .65).normalized() * l - Vector((0, 0, l * .38)); mid = (p + e) / 2 + Vector((0, 0, .05 * l)); w = d * .017; m0 = len(V); V += [p - w * .3, p + w * .3, mid + w, mid - w, e]; F += [(m0, m0 + 1, m0 + 2, m0 + 3), (m0 + 3, m0 + 2, m0 + 4)]
        mesh('frond', V, F, leaf((.020 + r.random() * .012, .065 + r.random() * .035, .016)), None, True)

def broadleaf(loc, n=16, size=.42, seed=0, col=(.018, .07, .02)):
    r = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + r.random() * .5; L = size * r.uniform(.7, 1.3); el = r.uniform(.5, 1.3); V, F = [], []; nu, nv = 5, 12; b = Vector(loc) + Vector((0, 0, r.uniform(0, size * .5)))
        for j in range(nv):
            t = j / (nv - 1); c = b + Vector((math.cos(a), math.sin(a), 0)) * L * (.5 * t + .55 * t * t) * 1.1 + Vector((0, 0, L * (el * t * 1.4 - 1.25 * t * t * el))); w = L * .20 * math.sin(min(1, max(0, t - .22) / .78) * math.pi) ** .75 + .003; sd = Vector((-math.sin(a), math.cos(a), 0))
            for q in range(nu): u = q / (nu - 1) * 2 - 1; V.append(c + sd * w * u + Vector((0, 0, abs(u) * w * .45 + .008 * math.sin(t * 24) * abs(u))))
        F = [(j * nu + q, j * nu + q + 1, (j + 1) * nu + q + 1, (j + 1) * nu + q) for j in range(nv - 1) for q in range(nu - 1)]; mesh('leaf', V, F, leaf(col), None, True)

def ceiling(w, d, h, y0=0, mat=None, beams=0):
    mesh('ceil', [(-w / 2, y0, h), (-w / 2, y0 + d, h), (w / 2, y0 + d, h), (w / 2, y0, h)], [(0, 1, 2, 3)], mat or plaster((.22, .19, .15)))
    for i in range(beams): box((w, .22, .24), (0, y0 + d * (i + .5) / beams, h - .10), wood((.05, .02, .01), .5), bev=.02)

def shrouded(loc, rot, mat):
    """Sir Edmund under a linen sheet: a cloth dropped over a simple reclining form."""
    bpy.context.view_layer.update(); parts = [ball(.115, (0, .80, .12), None, (1, 1.2, 1)), box((.44, .60, .22), (0, .38, .13), bev=.10, seg=5), box((.36, .34, .20), (0, -.04, .12), bev=.09, seg=5)]
    for s in (-1, 1): parts += [cyl(.075, .92, (s * .10, -.62, .10), None, (math.pi / 2, 0, s * .05)), cyl(.05, .62, (s * .27, .30, .08), None, (math.pi / 2, 0, s * -.10)), box((.09, .10, .25), (s * .13, -1.10, .13), rot=(0, s * .35, 0), bev=.04, seg=4)]
    n, m_ = 130, 74; V = [((i / (m_ - 1) - .5) * 1.20, -1.28 + 2.45 * j / (n - 1), .42) for j in range(n) for i in range(m_)]; c = mesh('sheet', V, [(j * m_ + i, j * m_ + i + 1, (j + 1) * m_ + i + 1, (j + 1) * m_ + i) for j in range(n - 1) for i in range(m_ - 1)], mat, None, True)
    fl = floor(6, 6, None, -3); bpy.context.view_layer.update()
    for o in parts + [fl]: q = mod(o, 'COLLISION'); o.collision.thickness_outer = .004; o.collision.cloth_friction = 12
    cl = mod(c, 'CLOTH'); cl.settings.quality = 6; cl.settings.mass = .25; cl.settings.bending_stiffness = .25; cl.settings.tension_stiffness = cl.settings.compression_stiffness = 12; cl.collision_settings.use_self_collision = False; cl.collision_settings.distance_min = .005; cl.point_cache.frame_end = 34
    for f in range(1, 35): bpy.context.scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); 
    for o in parts + [fl, c]: bpy.data.objects.remove(o)
    bpy.context.scene.frame_set(1); o = link(bpy.data.objects.new('shroud', me)); me.shade_smooth(); mod(o, 'SUBSURF', levels=1, render_levels=1); mod(o, 'SOLIDIFY', thickness=.003); o.location = loc; o.rotation_euler = (0, 0, rot); return o
