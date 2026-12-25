"""Dresses, grooms and shades the people. person(spec) builds one posed character in the current scene."""
import math, numpy as np, bpy, bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
import human as H
from kit import *

RNG = np.random.default_rng(7); _state = RNG.bit_generator.state

def smoothstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def submesh(v, groups, keep=None):
    """Faces of the named base-mesh groups as (verts, faces, uvs, original indices)."""
    _, uv, F = H.base(); faces, uvs = [], []
    for g in groups:
        for f, t in F.get(g, []):
            if keep is None or all(keep[i] for i in f): faces.append(f); uvs += [uv[i] for i in t]
    used = sorted({i for f in faces for i in f}); new = {o: n for n, o in enumerate(used)}
    return v[used], [[new[i] for i in f] for f in faces], uvs, np.array(used)

def baked(o):
    """Applies an object's modifiers and returns (verts, faces)."""
    dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh()
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); f = [tuple(p.vertices) for p in me.polygons]
    o.evaluated_get(dg).to_mesh_clear(); return v.reshape(-1, 3), f

class Surf:
    """Ray and nearest-point queries against a mesh."""
    def __init__(s, *vf):
        V, F = [], []; n = 0
        for v, f in vf: V += [Vector(x) for x in v]; F += [[i + n for i in q] for q in f]; n += len(v)
        s.t = BVHTree.FromPolygons(V, F)
    def front(s, x, z, off=0, y0=-1.):
        h = s.t.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))
        if h[0] is None: return None
        nrm = h[1] if h[1].y < 0 else -h[1]
        return np.array(h[0] + nrm * off), np.array(nrm)
    def out(s, c, d, off=0):
        h = s.t.ray_cast(Vector(c) + Vector(d) * .4, -Vector(d))
        return None if h[0] is None else np.array(h[0]) + np.array(d) * off
    def near(s, p):
        q, n, *_ = s.t.find_nearest(Vector(p)); return np.array(q), np.array(n)

# ------------------------------------------------------------------ materials
def skin(tone=(.62, .36, .25), red=1., age=0., lips=(.45, .13, .11), lip_gloss=.45, beard=0., blush=0., shadow=None):
    m = M('skin'); co = m.obj()
    fine, mid, big = m.noise(420, 3, .6), m.noise(70, 4, .6), m.noise(14, 3, .55)
    c = m.mix(m.ramp(big, (.35, 0), (.7, 1)), [t * .9 for t in tone], [tone[0] * 1.08, tone[1] * 1.02, tone[2] * .98])
    c = m.mix(m.math('MULTIPLY', m.attr('red'), .5 * red), c, (tone[0] * .95, tone[1] * .52, tone[2] * .5))
    c = m.mix(m.math('MULTIPLY', m.ramp(mid, (.5, 0), (.75, 1)), .22 + .25 * age), c, (tone[0] * .72, tone[1] * .5, tone[2] * .42))
    if age: c = m.mix(m.math('MULTIPLY', m.ramp(m.voro(110), (.0, 1), (.16, 0)), .35 * age), c, (tone[0] * .5, tone[1] * .36, tone[2] * .3))
    if beard: c = m.mix(m.math('MULTIPLY', m.attr('beard'), m.math('ADD', .35 * beard, m.math('MULTIPLY', m.ramp(m.voro(1500), (.1, 1), (.5, 0)), .4 * beard))), c, (.09, .075, .075))
    if blush: c = m.mix(m.math('MULTIPLY', m.attr('blush'), blush), c, (.62, .17, .15))
    if shadow: c = m.mix(m.math('MULTIPLY', m.attr('lid'), .75), c, shadow)
    c = m.mix(m.attr('lips'), c, lips)
    h = m.math('ADD', m.math('MULTIPLY', m.voro(900), .5), m.math('MULTIPLY', fine, .7)); h = m.math('ADD', h, m.math('MULTIPLY', mid, .8 + age))
    r = m.math('ADD', m.math('MULTIPLY', fine, .22), .36 if age < .5 else .4)
    rough = m.n('ShaderNodeMix', Factor=m.attr('lips'), A=r, B=lip_gloss).outputs[0]
    m.p(Base_Color=c, Roughness=rough, Subsurface_Weight=.22, Subsurface_Radius=(1, .28, .12), Subsurface_Scale=.012, Specular_IOR_Level=.45, Normal=m.bump(h, .22 + .15 * age, .0012), Coat_Weight=.06, Coat_Roughness=.35)
    return m

def hair_mat(melanin=.8, red=.3, rough=.28, tint=(1, 1, 1), rand=.25, grey=None):
    m = M('hair'); hb = m.n('ShaderNodeBsdfHairPrincipled', {'parametrization': 'COLOR' if grey else 'MELANIN'})
    if grey: m.set(hb, Color=m.mix(m.n('ShaderNodeHairInfo').outputs['Random'], [grey * .55] * 3, [min(.9, grey * 1.35)] * 3), Roughness=rough, Radial_Roughness=.35)
    else: m.set(hb, Melanin=melanin, Melanin_Redness=red, Roughness=rough, Radial_Roughness=.35, Random_Color=rand, Random_Roughness=.2, Tint=tint)
    m.t.links.new(hb.outputs[0], m.out.inputs[0]); return m

def cloth(col, scale=900, rough=.85, sheen=.3, weave=.35, col2=None, pat=None, metallic=0, crease=.6):
    m = M('cloth'); u = m.obj()
    w = m.n('ShaderNodeTexWave', {'wave_type': 'BANDS', 'bands_direction': 'DIAGONAL'}, Vector=u, Scale=scale / 3, Distortion=1.5).outputs[1]
    n = m.noise(scale, 2); base = m.mix(m.noise(25, 3), [c * .8 for c in col], col)
    if col2 is not None:
        k = pat(m) if pat else m.ramp(m.math('ADD', w, m.math('MULTIPLY', n, .5)), (.5, 0), (.9, 1)); base = m.mix(k, base, col2)
    m.p(Base_Color=base, Roughness=rough, Sheen_Weight=sheen, Sheen_Roughness=.4, Metallic=metallic, Normal=m.bump(m.math('ADD', w, n), weave, .0008, creases(m, crease) if crease else None)); return m

def creases(m, amt=.3):
    """Soft diagonal folds, so clothes don't look moulded."""
    v = m.map(m.obj(), (10, 10, 4), (.3, .6, .2)); return m.bump(m.noise(1.0, 2, .35, .5, v), amt, .05)

def beaded(col, gold=(.9, .66, .30), step=.030):
    """Art-deco evening dress: silk velvet sewn with chevrons of beads."""
    m = M('beaded'); g = m.n('ShaderNodeSeparateXYZ', Vector=m.obj()).outputs; c = m.math('ADD', g[2], m.math('MULTIPLY', m.math('ABSOLUTE', g[0]), -1.25)); f = m.math('FRACT', m.math('DIVIDE', c, step)); f2 = m.math('FRACT', m.math('DIVIDE', c, step * 4))
    d = m.voro(420, rand=.35); bead = m.math('LESS_THAN', d, .42); k = m.math('MULTIPLY', m.math('MAXIMUM', m.math('LESS_THAN', f, .13), m.math('MULTIPLY', m.math('LESS_THAN', f2, .25), m.math('GREATER_THAN', m.voro(420, out='Color', rand=.35), .52))), bead)
    m.p(Base_Color=m.mix(k, m.mix(m.noise(9, 3), [q * .55 for q in col], col), gold), Metallic=m.math('MULTIPLY', k, .95), Roughness=m.mix(k, .5, .16), Sheen_Weight=.7, Sheen_Roughness=.35, Sheen_Tint=[min(1, q * 5) for q in col], Normal=m.bump(m.math('MULTIPLY', m.math('SUBTRACT', .42, d), k), .8, .003, creases(m, .55))); return m

def satin(col, rough=.32):
    m = M('satin'); m.p(Base_Color=m.mix(m.noise(9, 2), [c * .75 for c in col], col), Roughness=rough, Anisotropic=.6, Sheen_Weight=.3, Specular_IOR_Level=.6, Normal=m.bump(m.noise(6, 3, .45), .15, .01)); return m

def metal(col=(.83, .6, .28), rough=.2): m = M('metal'); m.p(Base_Color=col, Metallic=1, Roughness=rough); return m
def pearl(): m = M('pearl'); m.p(Base_Color=(.86, .8, .74), Roughness=.16, Coat_Weight=1, Coat_Roughness=.05, Subsurface_Weight=.3, Subsurface_Scale=.004, Sheen_Weight=.4); return m
def gem(col, ior=1.76, rough=0): m = M('gem'); m.p(Base_Color=col, Transmission_Weight=1, IOR=ior, Roughness=rough); return m
def lens():
    m = M('lens'); g = m.n('ShaderNodeBsdfGlossy', Roughness=.0); t = m.n('ShaderNodeBsdfTransparent'); x = m.n('ShaderNodeMixShader', Fac=.07)
    m.t.links.new(t.outputs[0], x.inputs[1]); m.t.links.new(g.outputs[0], x.inputs[2]); m.t.links.new(x.outputs[0], m.out.inputs[0]); return m

def eye_mat(iris, r):
    """The eyeball is a unit-free sphere whose local -y axis is the gaze."""
    m = M('eye'); co = m.obj(); sep = m.n('ShaderNodeSeparateXYZ', Vector=co).outputs
    d = m.math('DIVIDE', m.math('SQRT', m.math('ADD', m.math('POWER', sep[0], 2), m.math('POWER', sep[2], 2))), r)   # 0 at the pupil
    front = m.math('LESS_THAN', sep[1], 0)
    ang = m.math('ARCTAN2', sep[2], sep[0]); cmb = m.n('ShaderNodeCombineXYZ', X=m.math('MULTIPLY', ang, 5), Y=m.math('MULTIPLY', d, 2.2)).outputs[0]
    fib = m.noise(3.2, 5, .7, vec=cmb)
    ic = m.mix(m.ramp(fib, (.3, 0), (.7, 1)), [c * .35 for c in iris], [min(1, c * 1.15) for c in iris])
    ic = m.mix(m.ramp(d, (.17, .0), (.27, 1)), (iris[0] * .7 + .04, iris[1] * .6 + .02, iris[2] * .4), ic)
    ic = m.mix(m.ramp(d, (.40, 0), (.485, 1)), ic, (.012, .012, .015))
    ic = m.mix(m.ramp(d, (.165, 1), (.19, 0)), ic, (.002, .002, .002))
    veins = m.ramp(m.noise(260, 4, .7, 1.5), (.56, 0), (.66, 1))
    white = m.mix(m.math('MULTIPLY', veins, .16), (.74, .69, .65), (.6, .16, .12)); white = m.mix(m.ramp(d, (.7, 0), (1, 1)), white, (.55, .32, .27))
    k = m.math('MULTIPLY', m.ramp(d, (.47, 1), (.52, 0)), front)
    m.p(Base_Color=m.mix(k, white, ic), Roughness=.35, Subsurface_Weight=.1, Subsurface_Scale=.003, Coat_Weight=1, Coat_Roughness=.015, Coat_IOR=1.4); return m

# ------------------------------------------------------------------ the person
class Person: pass

def person(gender='male', age=40, muscle=.5, weight=.5, face=(), expr=(), iris=(.12, .25, .4), skin_kw=None, arms=None, turn=(0, 0, 0), gaze=(0, 0), blink=0):
    RNG.bit_generator.state = _state; P = Person(); sg = {'male': 1, 'female': 0}[gender]
    ex = [(('expression/units/caucasian/' + n), a) for n, a in expr]
    if blink: ex += [('expression/units/caucasian/eye-*-closure', blink)]
    v0 = H.morph(gender, age, muscle, weight, list(face) + ex + [('torso/torso-scale-horiz-decr', .5 if sg else .15)])
    a = arms or {}; R = {}
    down = a.get('down', 42)
    for s, S in ((1, 'L'), (-1, 'R')):
        R['upperarm01.' + S] = H.rot((1, 0, 0), a.get('fwd', 0)) @ H.rot((0, 1, 0), s * down)
        R['lowerarm01.' + S] = H.rot((1, 0, 0), a.get('bend', -12)) @ H.rot((0, 1, 0), s * a.get('in', 0))
        R['clavicle.' + S] = H.rot((0, 1, 0), s * a.get('slump', 5))
    v, mats = H.pose(v0, R)
    P.v = v; P.w = H.weight_mask; G = P.G = []                      # G: objects that move with the head
    eL, eR = H.bone_head(v, 'eye.L'), H.bone_head(v, 'eye.R')
    bw = np.zeros(len(v), bool); bi = sorted({i for f, _ in H.base()[2]['body'] for i in f}); bw[bi] = True
    head = (H.weight_mask(['head', 'special', 'jaw', 'oris', 'levator', 'temporalis', 'risorius', 'oculi', 'orbicularis', 'ear']) > .5) & bw
    hv = v[head]; P.ze = ze = (eL[2] + eR[2]) / 2; P.zt = zt = hv[:, 2].max(); P.u = u = zt - ze
    P.cx = cx = (eL[0] + eR[0]) / 2; P.yb = hv[:, 1].max(); mid = np.abs(hv[:, 2] - ze - .5 * u) < .01; P.yf = hv[mid][:, 1].min(); P.yc = (P.yb + P.yf) / 2; P.hw = np.abs(hv[mid][:, 0] - cx).max()
    P.eL, P.eR = eL, eR
    # vertex masks for the skin shader
    nose = v[head & (np.abs(v[:, 0] - cx) < .02) & (v[:, 2] < ze) & (v[:, 2] > ze - .06)]; tip = nose[nose[:, 1].argmin()]
    lipw = H.weight_mask(['oris']); mouth = v[(lipw > .6) & bw]
    d = lambda c, r: np.exp(-((v - c) ** 2).sum(1) / r ** 2)
    ck = [np.array([cx + s * .043, tip[1] + .035, tip[2] + .0]) for s in (1, -1)]
    red = np.clip(d(tip, .018) * .9 + .55 * sum(d(c, .028) for c in ck) + .8 * (np.abs(v[:, 0] - cx) > P.hw * .97) * head, 0, 1)
    blush = np.clip(sum(d(c + np.array([np.sign(c[0]) * .012, .01, .006]), .024) for c in ck), 0, 1)
    P.tip = tip
    # Lips: the lip ring of the mesh is where upper and lower lip vertices bulge; found from the mouth-corner landmarks.
    P.mz = mz = H.bone_tail(v, 'oris05')[2] * .5 + H.bone_tail(v, 'oris01')[2] * .5; my = min(H.bone_tail(v, 'oris05')[1], H.bone_tail(v, 'oris01')[1])
    P.my = my
    beard = smoothstep(P.ze - .035, P.ze - .055, v[:, 2]) * smoothstep(P.yc + .03, P.yc - .0, v[:, 1]) * head * (1 - np.clip(d(ck[0], .03) + d(ck[1], .03), 0, 1))
    lid = np.clip(sum(d(e + np.array([0, -.012, .010]), .014) for e in (eL, eR)), 0, 1) * (v[:, 2] > ze + .001)
    lips = LIPS()
    at = dict(red=red, blush=blush, lips=lips, beard=beard, lid=lid)
    sv, sf, su, si = submesh(v, ['body'], None)
    P.body = mesh('body', sv, sf, skin(**(skin_kw or {})), su, True, {k: q[si] for k, q in at.items()}); mod(P.body, 'SUBSURF', levels=2, render_levels=2); P.si = si
    P.surf = Surf(baked(P.body)); P.headmask = head
    # eyes
    P.eyes = []
    for g, c in (('helper-l-eye', eL), ('helper-r-eye', eR)):
        ev = submesh(v, [g])[0]; c = (ev.max(0) + ev.min(0)) / 2; r = np.ptp(ev, axis=0).max() / 2
        o = ball(r, (0, 0, 0), eye_mat(iris, r), seg=64, name='eye'); bm = bmesh.new(); bm.from_mesh(o.data)
        for q in bm.verts:                                                      # cornea bulge
            rr = math.hypot(q.co.x, q.co.z) / r
            if q.co.y < 0 and rr < .56: q.co.y -= r * .10 * (1 - (rr / .56) ** 2)
        bm.to_mesh(o.data); bm.free(); o.location = c; o.rotation_euler = (math.radians(gaze[1]), 0, math.radians(gaze[0])); G.append(o); P.eyes.append((c, r))
    lm = M('lash'); uvn = lm.n('ShaderNodeSeparateXYZ', Vector=lm.uv()).outputs
    lm.p(Base_Color=(.012, .008, .006), Roughness=.5)
    P.lash = []
    for sd in 'lr':
        for k in '12':
            q = submesh(v, [f'helper-{sd}-eyelashes-{k}']); lash_curves(P, q, .00011 if gender == 'female' else .00007, 1.0 if gender == 'female' else .7)
    P.head_rot = turn; return P

def LIPS():
    """Lip mask: the vertices MakeHuman's own lip-volume targets move."""
    m = np.zeros(len(H.base()[0]))
    for t in ('upper', 'lower'):
        i, o = H.target(f'mouth/mouth-{t}lip-volume-incr'); d = np.linalg.norm(o, axis=1); m[i] = np.maximum(m[i], d / d.max())
    return smoothstep(.12, .45, m)

def strands(P, name, pts, mat, r0=.00006, r1=.00002, head=True):
    """pts: list of (n,3) arrays -> one hair-curves object."""
    hc = bpy.data.hair_curves.new(name); hc.add_curves([len(p) for p in pts]); flat = np.concatenate(pts).astype('f')
    hc.position_data.foreach_set('vector', flat.ravel())
    rad = np.concatenate([np.linspace(r0, r1, len(p)) for p in pts]).astype('f'); a = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rad)
    hc.materials.append(mat.mat); o = link(bpy.data.objects.new(name, hc))
    if head: P.G.append(o)
    return o

def lash_curves(P, q, r, k):
    v, faces, *_ = q; adj = {}
    # each lash strip is a ribbon: the edge nearer the eyeball is the root
    c, R = min(P.eyes, key=lambda e: np.linalg.norm(e[0] - v.mean(0))); d = np.linalg.norm(v - c, axis=1); out = []
    for f in faces:
        i = sorted(f, key=lambda j: d[j]); roots, tips = i[:2], i[2:]
        a, b = v[roots[0]], v[roots[1]]
        t0, t1 = (v[tips[0]], v[tips[1]]) if len(tips) > 1 else (v[tips[0]],) * 2
        if np.linalg.norm(a - t0) > np.linalg.norm(a - t1): t0, t1 = t1, t0
        for s in np.linspace(0, 1, 7)[:-1] + RNG.random(6) * .1:
            p, t = a + (b - a) * s, t0 + (t1 - t0) * s; dv = (t - p) * k; up = np.array([0, 0, .15 * np.linalg.norm(dv) * np.sign(dv[2] + 1e-9)])
            out.append(np.array([p + dv * w + up * w * w + RNG.normal(0, .00015, 3) * w for w in np.linspace(0, 1, 5)]))
    m = getattr(P, 'lashm', None)
    if not m: m = P.lashm = M('lashm'); m.p(Base_Color=(.01, .007, .006), Roughness=.45)
    strands(P, 'lash', out, m, r, r * .25)

# ------------------------------------------------------------------ grooming
HAIRLINE = [(-1.1, -.95), (-.55, -.8), (-.25, -.5), (-.02, -.12), (.12, -.1), (.2, .15), (.4, .45), (.7, .6), (1.1, .64)]

def scalp(P, n, hairline=HAIRLINE, bald=None):
    """Random roots on the scalp, above a hairline given as (front-ness, height) in head units."""
    v, _, F = H.base(); v = P.v; tri = []
    for f, _ in F['body']:
        if all(P.headmask[i] for i in f):
            tri.append(f[:3]);
            if len(f) == 4: tri.append([f[0], f[2], f[3]])
    t = v[np.array(tri)]; area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); c = t.mean(1)
    keep = (c[:, 2] > P.ze - 1.1 * P.u); t, area = t[keep], area[keep]
    i = RNG.choice(len(t), n * 4, p=area / area.sum()); r = RNG.random((n * 4, 2)); fl = r.sum(1) > 1; r[fl] = 1 - r[fl]
    p = t[i, 0] + (t[i, 1] - t[i, 0]) * r[:, :1] + (t[i, 2] - t[i, 0]) * r[:, 1:]
    f = (P.yc - p[:, 1]) / (P.yb - P.yc); z = (p[:, 2] - P.ze) / P.u; hl = np.array(hairline)
    line = np.interp(f, hl[:, 0], hl[:, 1]) + RNG.normal(0, .035, len(p))
    ear = (np.abs(p[:, 0] - P.cx) > P.hw * 1.03) & (z < .25)
    ok = (z > line) & ~ear
    if bald is not None: ok &= ~bald((p[:, 0] - P.cx) / P.hw, f, z)
    return p[ok][:n]

def comb(P, roots, field, length, lift, steps=14, stop=None, jitter=.25, hang=None):
    """Grows a strand from each root: field(p, t, root) gives the direction, lift(p, t, root) the height over the head."""
    out, floor = [], P.ze - .98 * P.u
    for r in roots:
        L = length(r) if callable(length) else length; L *= 1 + RNG.normal(0, .12); st = L / steps
        p = r.copy(); pts = [p.copy()]; jz = RNG.normal(0, jitter); jt = RNG.normal(0, .07, 3)
        for k in range(1, steps + 1):
            t = k / steps; d = np.asarray(field(p, t, r), float) + jt; d /= np.linalg.norm(d) + 1e-9
            p = p + d * st; q, n = P.surf.near(p); h = max(.0004, lift(p, t, r) * (1 + jz)); s = np.dot(p - q, n)
            if s < h or hang is None or p[2] > hang: p = q + n * h                 # lie on the head; below `hang` the hair falls free
            if hang is None and p[2] < floor: break
            pts.append(p.copy())
            if stop and stop(p): break
        if len(pts) > 2: out.append(np.array(pts))
    return out

def face_hair(P, mat, shape, n, length, direction, r=.00007, lift=.0012):
    """Brows, moustaches and beards: shape(i) -> (x, z) on the face as seen from the front."""
    out = []
    for i in range(n):
        x, z = shape(i); h = P.surf.front(x, z)
        if h is None: continue
        p, nn = h; d = np.asarray(direction(x, z), float) + RNG.normal(0, .18, 3); d -= nn * np.dot(d, nn) * .8; d /= np.linalg.norm(d); L = length * (1 + RNG.normal(0, .25))
        out.append(np.array([p + d * L * t + nn * lift * math.sin(min(1, t * 1.3) * 2.2) for t in np.linspace(0, 1, 6)]))
    return strands(P, 'facehair', out, mat, r, r * .3)

def brows(P, mat, n=380, thick=.0042, arch=.004, rise=.019, length=.0085, inner=.012, outer=.052):
    for s, e in ((1, P.eL), (-1, P.eR)):
        def shape(i):
            t = RNG.random(); x = inner + (outer - inner) * t; z = rise + arch * math.sin(t * 2.4) - .006 * max(0, t - .65) / .35
            th = thick * (1 - .65 * t) * (.6 + .4 * min(1, t * 6)); return P.cx + s * x, P.ze + z + RNG.normal(0, .4) * th
        face_hair(P, mat, shape, n, length, lambda x, z: (s * 1, -.15, .75 - 13 * abs(x - P.cx)), r=.00006)

def moustache(P, mat, n=1500, width=.030, thick=.006, z=.0125, droop=.007, length=.012, curl=0):
    def shape(i):
        t = abs(RNG.normal(0, .5)) % 1; s = RNG.choice([-1, 1]); zz = P.mz + z - droop * t ** 1.6 + curl * max(0, t - .6)
        return P.cx + s * (.002 + width * t), zz + RNG.normal(0, .42) * thick * (1 - .55 * t)
    return face_hair(P, mat, shape, n, length, lambda x, z: (np.sign(x - P.cx) * 1, -.15, -.55), r=.00008, lift=.0025)

# ------------------------------------------------------------------ tailoring
def trimmed(m):
    """A copy of a material that vanishes wherever the 'cut' attribute is positive."""
    c = M('trim'); bpy.data.materials.remove(c.mat); c.mat = m.mat.copy(); c.t = c.mat.node_tree; out = next(n for n in c.t.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
    t = c.n('ShaderNodeBsdfTransparent'); x = c.n('ShaderNodeMixShader', Fac=c.math('GREATER_THAN', c.attr('cut'), 0)); c.t.links.new(src, x.inputs[1]); c.t.links.new(t.outputs[0], x.inputs[2]); c.t.links.new(x.outputs[0], out.inputs[0]); return c

def both_(*a): return np.minimum.reduce(a)
def either(*a): return np.maximum.reduce(a)
def neckhole(P, r=.07, low=.03, top=.06): return lambda c: either(both_(r - np.hypot(c[:, 0] - P.nb[0], (c[:, 1] - P.nb[1] - .008) * .92), c[:, 2] - (P.nb[2] - low)), c[:, 2] - (P.nb[2] + top))

def ridge(p): return (1 - 2.2 * abs(noise.noise(Vector(p)))) - .35

def drape(P, v, amt, pull=None):
    """Displacement for cloth that hangs on a body: bunching along the sleeves, drag lines from the armpits and from the button at `pull`."""
    out = np.zeros(len(v)); J = [[H.bone_head(P.v, f'{b}.{S}') for b in ('upperarm01', 'lowerarm01', 'wrist')] for S in 'LR']
    pull = np.array(pull if pull is not None else (P.nb[0], P.nb[1] - .12, P.nb[2] - .30))
    for i, p in enumerate(v):
        s = 1 if p[0] > P.nb[0] else 0; sh, el, wr = J[0 if s else 1]; best = None
        for k, (a, b) in enumerate(((sh, el), (el, wr))):
            ab = b - a; L = np.linalg.norm(ab); t = np.dot(p - a, ab) / L; d = np.linalg.norm(p - a - ab / L * np.clip(t, 0, L))
            if best is None or d < best[0]: best = (d, t + k * .27, L)
        d, t, L = best; arm = smoothstep(.02, .10, t) * smoothstep(.16, .09, d)
        q = p - (sh if s else sh); ang = math.atan2(p[1] - sh[1], abs(p[0] - sh[0]) + .02)
        near = .45 + .55 * math.exp(-((t - .27) / .09) ** 2) + .5 * math.exp(-(t - .05) ** 2 / .004)
        fa = near * (ridge((t * 17 + ang * 1.5, ang * .9 + s * 7, 1.3)) * .8 + ridge((t * 34 - ang * 2, ang * 1.6 + s * 3, 5.1)) * .3)
        dx, dz = p[0] - pull[0], p[2] - pull[2]; rr = math.hypot(dx, dz); th = math.atan2(dx, dz)
        ft = ridge((th * 3.2 + .3 * noise.noise(Vector((rr * 6, 0, 0))), rr * 2.2, p[1] * 3 + 9)) * smoothstep(.03, .14, rr) * smoothstep(.02, .10, sh[2] - p[2] + .02) * .55
        ap = math.hypot(p[0] - sh[0] * .88, p[2] - sh[2] + .13); ft += ridge((ap * 3, math.atan2(p[2] - sh[2] + .13, p[0] - sh[0] * .88) * 3.0, 3.3 + s)) * math.exp(-(ap / .10) ** 2) * .7
        out[i] = arm * fa + (1 - arm) * ft
    return out * amt

def vnormals(v, f):
    n = np.zeros_like(v); q = np.array([g if len(g) == 4 else (*g, g[-1]) for g in f]); fn = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    for k in range(4): np.add.at(n, q[:, k], fn)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)

def shell(P, groups, keep, off, mat, smooth=6, name='cloth', cut=None, thick=.002, levels=2, pad=0, folds=0, hang=0, pull=None):
    """Clothing made from the body: a smoothed copy pushed outwards by `off` metres."""
    v = P.v; vv, ff, uu, ii = submesh(v, groups, keep)
    if pad:                                                                      # tailored shoulders
        for s in (1, -1):
            c = H.bone_head(v, 'upperarm01.' + ('L' if s > 0 else 'R')); g = np.exp(-((vv - c - (0, 0, .03)) ** 2).sum(1) / .065 ** 2)[:, None]; vv = vv + g * np.array([s * .1, 0, 1]) * pad
    o = mesh(name, vv, ff, None, None, True)
    if smooth: mod(o, 'SMOOTH', factor=.5, iterations=smooth)
    mod(o, 'DISPLACE', strength=off, mid_level=0); mod(o, 'SUBSURF', levels=levels, render_levels=levels)
    bv, bf = baked(o); bpy.data.objects.remove(o)
    if hang: bv = bv + vnormals(bv, bf) * drape(P, bv, hang, pull)[:, None]
    full, at = Surf((bv, bf)), {}
    if cut is not None:                                                          # cut is a signed distance (> 0 = removed), trimmed per pixel by the material
        d = cut(bv); bf = [f for f in bf if d[list(f)].min() < 0]; at['cut'] = np.clip(d, -.05, .05); mat = trimmed(mat)
    o = mesh(name, bv, bf, mat, None, True, at)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    if folds:
        tx = bpy.data.textures.new('f', 'CLOUDS'); tx.noise_scale = .11; tx.noise_depth = 2; mod(o, 'DISPLACE', texture=tx, strength=folds, mid_level=.5, texture_coords='GLOBAL')
    if thick: mod(o, 'SOLIDIFY', thickness=thick, offset=1)
    return o, full

def sheet(surf, inner, outer, mat, off=.004, nu=8, nv=40, thick=.0022, name='panel', bulge=0, iters=8):
    """A cloth panel between two front-view curves [(x, z)], laid on a surface (lapels, ties, plackets)."""
    def along(c, t):
        c = np.array(c); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; s /= s[-1]; return np.array([np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])])
    V, last = [], None
    for j in range(nv):
        a, b = along(inner, j / (nv - 1)), along(outer, j / (nv - 1))
        for i in range(nu):
            w = i / (nu - 1); x, z = a + (b - a) * w; h = surf.front(x, z, off + bulge * math.sin(math.pi * w)); q = h[0] if h else (np.array([x, last[1], z]) if last is not None else np.array([x, 0, z])); V.append(q); last = q
    F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
    o = mesh(name, V, F, mat, None, True); mod(o, 'SMOOTH', factor=.5, iterations=iters); mod(o, 'SOLIDIFY', thickness=thick, offset=0); mod(o, 'BEVEL', width=.0008, segments=2); mod(o, 'SUBSURF', levels=1, render_levels=1); return o

def hide_under(P, covered):
    """Deletes skin that clothing fully covers, so it can't poke through. covered(verts) -> bool per vertex."""
    me = P.body.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); k = covered(np.array([q.co for q in bm.verts]))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(k[q.index] for q in f.verts)], context='FACES_ONLY'); bm.to_mesh(me); bm.free()

def neck_ring(P, z, off, surf=None, n=64, tilt=0.):
    """Points round the neck at height z (tilt lowers the front)."""
    c = H.bone_head(P.v, 'neck02'); out = []
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); q = (surf or P.surf).out(np.array([c[0], c[1], z - tilt * math.cos(a)]), d, off)
        out.append(q if q is not None else (out[-1] if out else c + d * .06))
    return np.array(out)

def band(rows, mat, thick=.0025, name='band', gap=0, sub=1):
    """Skins closed rings of equal length into a tube; gap leaves an opening at the front (in ring steps)."""
    n = len(rows[0]); V = np.concatenate(rows); F = []
    for j in range(len(rows) - 1):
        for i in range(n):
            if gap and (i < gap or i >= n - gap): continue
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = mesh(name, V, F, mat, None, True); mod(o, 'SOLIDIFY', thickness=thick, offset=1); mod(o, 'SUBSURF', levels=sub, render_levels=sub); return o

def finish_head(P):
    """Turns the head (body skinning + everything attached to it)."""
    if not any(P.head_rot): return
    yaw, pitch, roll = P.head_rot; R = H.rot((0, 0, 1), yaw) @ H.rot((1, 0, 0), pitch) @ H.rot((0, 1, 0), roll)
    part = lambda k: H.rot((0, 0, 1), yaw * k) @ H.rot((1, 0, 0), pitch * k) @ H.rot((0, 1, 0), roll * k)
    # spread over neck and head so the neck twists naturally
    v2, mats = H.pose(P.v, {'neck01': part(.2), 'neck02': part(.2), 'neck03': part(.2), 'head': part(.4)})
    me = P.body.data; me.vertices.foreach_set('co', v2[P.si].astype('f').ravel()); me.update(); Mx = Matrix(mats['head'].tolist())
    bpy.context.view_layer.update()
    for o in P.G: o.matrix_world = Mx @ o.matrix_world
