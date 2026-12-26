"""The six suspects and Sir Edmund. Each function builds the character at the origin, facing -y."""
from people import *

def tb(P, drop=.036):
    """Torso landmarks: neck base, shoulder height, and the smoothed-body helper mask."""
    P.nb = H.bone_head(P.v, 'neck01') - (0, 0, drop); P.hip = H.bone_head(P.v, 'spine05')[2]; P.sh = H.bone_head(P.v, 'upperarm01.L'); return P

def torso_mask(P, sleeves=True, zmin=None):
    w = H.weight_mask(['wrist', 'finger', 'metacarpal']); legs = H.weight_mask(['upperleg02', 'lowerleg', 'foot', 'toe'])
    k = (w < .4) & (legs < .5) & (P.v[:, 2] > (zmin if zmin is not None else P.hip - .15))
    if not sleeves: k &= H.weight_mask(['upperarm', 'lowerarm']) < .35
    return k

def suit(P, col, lapel_col=None, waist=None, shirt=(.78, .77, .74), tie='bow', tie_col=(.015, .015, .018), button=.27, lap_w=.085, shoulder=.012, notch=True, stiff=False, coat_kw=None, waistcoat=None, sat=False, collar_h=.036):
    tb(P); x0, zn = P.nb[0], P.nb[2]; zb = zn - button                          # zb: where the jacket closes
    keep = torso_mask(P); sm = cloth(shirt, 1100, .7, .1, .12, crease=.08)
    zt_ = zn + .012; half = lambda z: np.interp(z, [zb, zb + .10, zt_ - .03, zt_ + .03], [.004, .042, .062, .070])
    _, ss = shell(P, ['helper-tights'], keep, .006, sm, 10, 'shirt', cut=neckhole(P, .060, -.01))
    surfs = ss
    if waistcoat:
        zw = zn - button * .72; hw = lambda z: np.interp(z, [zw, zn], [.003, .07])
        _, ws = shell(P, ['helper-tights'], keep & (H.weight_mask(['upperarm02', 'lowerarm']) < .5), .010, cloth(waistcoat, 700, .85, .3), 10, 'waistcoat', cut=lambda c: either(both_(hw(c[:, 2]) - np.abs(c[:, 0] - x0), c[:, 2] - zw, P.nb[1] - c[:, 1]), neckhole(P, .078, top=.0)(c)))
        for i in range(3): p = ws.front(x0 + .002, zw - .012 - i * .042, .003)[0]; b = ball(.0058, p, metal((.12, .09, .06), .35), (1, .45, 1), 16)
        surfs = ws
    cm = cloth(col, **{'sheen': .06, **(coat_kw or {})}); arm = H.weight_mask(['upperarm', 'lowerarm']); 
    _, js = shell(P, ['helper-tights'], keep, .0125, cm, 6, 'jacket', thick=.004, levels=3, hang=.019, pull=(x0, P.nb[1] - .12, zb),
        pad=.012,
        cut=lambda c: either(both_(half(c[:, 2]) + .010 * smoothstep(zb, zb + .05, c[:, 2]) - np.abs(c[:, 0] - x0), c[:, 2] - zb, P.nb[1] + .02 - c[:, 1]), neckhole(P, .080, top=.036)(c)))
    both = js
    lm = satin(lapel_col or col, .3) if sat else cm
    for s in (1, -1):
        inn = [(x0 + s * .003, zb - .004), (x0 + s * half(zb + .10) * .93, zb + .10), (x0 + s * .058, zt_ - .03), (x0 + s * .066, zt_ + .002)]
        ntc = [(x0 + s * lap_w * 1.28, zn - .055), (x0 + s * lap_w * (.98 if notch else 1.18), zn - .038)] if notch else [(x0 + s * lap_w * 1.12, zn - .05)]
        out = [(x0 + s * .007, zb - .006), (x0 + s * lap_w * .95, zb + .12)] + ntc + [(x0 + s * .088, zn + .0), (x0 + s * .080, zt_ + .002)]
        sheet(both, inn, out, lm, .0065, nu=9, nv=60, thick=.0032, name='lapel', bulge=.004)
    coat_collar(P, js, cm, x0, zt_)
    for i in range(1 if button > .2 else 2):
        h = js.front(x0 + .004, zb - .022 - i * .09, .006)
        if h: b = ball(.0085, h[0], metal((.05, .04, .035), .3), (1, .4, 1), 20)
    hide_under(P, lambda v: v[:, 2] < zn - .005)
    # shirt collar
    z0 = zn + .016; cs = cloth(shirt, 1300, .55, .05, .08); r = [neck_ring(P, z0 + dz, o, tilt=.012) for dz, o in ((0, .006), (collar_h * .5, .005), (collar_h, .005))]
    band(r, cs, .002, 'collar')
    if not stiff:
        rr = [neck_ring(P, z0 + collar_h, .007, tilt=.012), neck_ring(P, z0 + collar_h * .4, .014, tilt=.016), neck_ring(P, z0 - .008, .022, tilt=.028)]
        for k in (1, 2):                                                         # collar points
            for i, amt in ((1, .3), (2, .8), (3, 1), (4, .6), (5, .25)):
                for q in (i, -i): rr[k][q][2] -= amt * .014 * k; rr[k][q][1] -= .003 * k * amt
        band(rr, cs, .0022, 'collar2', gap=1)
    zc = z0 + (.018 if tie == 'bow' else .008); h = r[1][0]; ky = h[1] - .012
    tm = satin(tie_col, .38)
    if tie == 'bow':
        for s in (1, -1):
            V, F, nu, nv = [], [], 9, 9
            for j in range(nv):
                t = j / (nv - 1); w = .006 + .017 * math.sin(min(1, t * 1.15) * math.pi / 2) ** 1.2 - .003 * (t > .9)
                for i in range(nu):
                    a = i / (nu - 1) * 2 - 1; V.append((h[0] + s * (.004 + .052 * t), ky - .007 * math.sin(t * math.pi) * (1 - a * a) - .001 + .012 * t * t + .002 * math.sin(a * 7) * (1 - t), zc + a * w))
            F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
            o = mesh('bow', V, F, tm, None, True); mod(o, 'SOLIDIFY', thickness=.006, offset=0); mod(o, 'SUBSURF', levels=2, render_levels=2)
        o = box((.017, .013, .018), (h[0], ky - .004, zc), tm, bev=.004, seg=4); mod(o, 'SUBSURF', levels=2, render_levels=2)
    elif tie:
        o = mesh('knot', *knot((h[0], ky + .001, zc - .006)), tm, None, True); mod(o, 'SUBSURF', levels=3, render_levels=3)
        zlow = zb - .01
        sheet(ss, [(x0 - .010, zc - .022), (x0 - .021, zc - .12), (x0 - .030, zlow)], [(x0 + .010, zc - .022), (x0 + .021, zc - .12), (x0 + .030, zlow)], tm, .005, nu=9, nv=40, thick=.003, name='tie', bulge=.005)
    if tie == 'bow':
        for i in range(3):
            q = ss.front(x0, zc - .055 - i * .052, .002)
            if q: ball(.0042, q[0], pearl(), (1, .5, 1), 16)
    P.js = js; return P

def coat_collar(P, js, mat, x0, z, r=.086, stand=.030):
    """The fold of a jacket collar round the back of the neck, meeting the lapels at the front."""
    c = H.bone_head(P.v, 'neck02'); rows = [[], [], []]; n = 41
    for i in range(n):
        a = math.radians(56 + 248 * i / (n - 1)); d = np.array([math.sin(a), -math.cos(a), 0]); e = smoothstep(0, .3, i / (n - 1)) * smoothstep(1, .7, i / (n - 1))
        top = P.surf.out(np.array([c[0], c[1], z + .004 + stand * e]), d, .024); top = top if top is not None else c + d * .080
        q = np.array([P.nb[0], P.nb[1] + .012, 0]) + d * (r + .022 * e); h = js.t.ray_cast(Vector((q[0], q[1], z + .2)), Vector((0, 0, -1))); low = np.array(h[0]) + np.array((0, 0, .006)) if h[0] else np.array([q[0], q[1], z - .02])
        low = low - (0, 0, .012 * (1 - e)); top = low + (top - low) * (.1 + .9 * e) + (0, 0, .003 * e)
        rows[0].append(top + d * -.003 - (0, 0, .012)); rows[1].append(top + d * .003); rows[2].append(low)
    mid = [(a * .5 + b * .5) + (0, 0, .004) for a, b in zip(rows[1], rows[2])]; R = [rows[0], rows[1], mid, rows[2]]
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
    o = mesh('coatcollar', np.concatenate(R), F, mat, None, True); mod(o, 'SMOOTH', factor=.4, iterations=2); mod(o, 'SOLIDIFY', thickness=.0035, offset=1); mod(o, 'SUBSURF', levels=2, render_levels=2); return o

class Surf2:
    """The front-most of several surfaces."""
    def __init__(s, *a): s.a = a
    def front(s, x, z, off=0): h = [q for q in (k.front(x, z, off) for k in s.a) if q]; return min(h, key=lambda q: q[0][1]) if h else None

def knot(c):
    x, y, z = c; t, b = (.022, .012, .018), (.012, .009, -.021)
    V = [(x + sx * r[0], y + sy * r[1] - (.004 if sy < 0 else 0), z + r[2]) for r in (b, t) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

def slick(P, mat, n=26000, part=None, lift=.006, sides=.0035, length=.085, hairline=HAIRLINE, bald=None, wave=0, grey=None, shine=1):
    """Brilliantined gentleman's hair, combed back (part=None) or over from a side parting."""
    roots = scalp(P, n, hairline, bald); px = None if part is None else P.cx + part * P.hw
    def field(p, t, r):
        f = (P.yc - p[1]) / (P.yb - P.yc); x = (p[0] - P.cx) / P.hw; z = (p[2] - P.ze) / P.u
        if part is not None and z > .45:
            s = 1 if r[0] > px else -1; return (s * (.95 if s * part < 0 else .5), .75 + wave * math.sin(p[2] * 130), -.25)
        return (.1 * x, 1, -.35 - .9 * max(0, .5 - z)) if z > .35 else (0, .75, -.75)
    def h(p, t, r):
        z = (p[2] - P.ze) / P.u; k = smoothstep(.1, .75, z); return (sides + (lift - sides) * k) * min(1, .3 + t * 3) * (1 - .35 * t) + .0004 * math.sin(p[0] * 520 + p[2] * 90) * k
    def L(r): z = (r[2] - P.ze) / P.u; return .014 + (length - .014) * smoothstep(-.1, .55, z)
    s = comb(P, roots, field, L, h, 12, jitter=.35); return strands(P, 'hair', s, mat, .00007, .00003)

def bob(P, mat, n=42000, part=.35, end=-.62, vol=.017, waves=(95, .006), hairline=None, inward=.35, band_z=None, fringe=False):
    """A 1920s bob, falling from a parting and set in finger waves."""
    hl = hairline or [(-1.1, -.95), (-.55, -.75), (-.25, -.4), (0, -.1), (.12, .0), (.2, .3), (.4, .5), (.7, .56), (1.1, .58)]
    roots = scalp(P, n, hl); px = P.cx + part * P.hw; zend = P.ze + end * P.u; fw, aw = waves
    def field(p, t, r):
        s = 1 if r[0] > px else -1; x = (p[0] - P.cx) / P.hw; z = (p[2] - P.ze) / P.u; f = (P.yc - r[1]) / (P.yb - P.yc)
        if z > .55: d = np.array([s * 1., .75 if f > 0 else .2 + .8 * -f, -.35])
        else: d = np.array([.12 * s * (z > 0), .7 * (f > .1) * (z > -.15), -1.])
        d[1] += aw * 85 * math.cos((p[2] - .12 * abs(p[0]) + .3 * p[1]) * fw)
        if p[2] < zend + .03: d += np.array([-np.sign(x) * inward * 1.3, -.25 if f > -.3 else -.5 * inward, 0])
        return d
    def h(p, t, r):
        z = (p[2] - P.ze) / P.u; base_ = vol * smoothstep(0, .22, t) * (1 - .25 * smoothstep(.7, 1, z)); return base_ * (.55 + .45 * RAND(r)) + .0045 * math.sin((p[2] - .12 * abs(p[0]) + .3 * p[1]) * fw) * smoothstep(.1, .3, t)
    RAND = lambda r: abs(math.sin(r[0] * 91357 + r[1] * 47353 + r[2] * 28411))
    s = comb(P, roots, field, lambda r: .06 + max(0, r[2] - zend) * 1.35, h, 26, stop=lambda p: p[2] < zend - .012 * RAND(p), jitter=.12, hang=P.ze - .05 * P.u)
    over = lambda q: ((np.abs(q[:, 0] - P.cx) < .80 * P.hw) & (q[:, 2] < P.ze + .42 * P.u) & (q[:, 1] < P.yc - .02)).any()
    s = [q for q in s if not over(q)]; return strands(P, 'hair', s, mat, .000075, .00003)

def spectacles(P, mat, r=.0215, wire=.0011, drop=.003, y=.017):
    z = P.ze - drop; yf = min(P.eL[1], P.eR[1]) - .0125 - y * .5; dx = abs(P.eL[0] - P.eR[0]) / 2 + .001; o = []
    for s in (1, -1):
        c = np.array([P.cx + s * dx, yf, z]); o.append(tube([c + (r * math.cos(a), .002 * math.cos(2 * a), r * .93 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]], wire, mat, cyclic=True))
        l = lathe([(0, -.0006), (r * .7, -.0003), (r, 0)], c, lens(), 48, (math.pi / 2, 0, 0)); l.scale = (1, .93, 1); o.append(l)
        o.append(tube([c + (s * r, 0, .004), c + (s * (r + .008), .004, .005), np.array([P.cx + s * P.hw * 1.03, yf + .05, z + .006]), np.array([P.cx + s * P.hw * 1.05, P.yc - .005, z + .004])], wire * .9, mat, spline='BEZIER'))
    b = P.surf.front(P.cx, z + .004, .003)[0]
    o.append(tube([(P.cx - dx + r, yf, z + .004), (P.cx, min(yf, b[1]) - .002, z + .008), (P.cx + dx - r, yf, z + .004)], wire, mat, spline='BEZIER')); P.G += o

def necklace(P, n, r, w, top, low, mat=None):
    """A long string of beads hanging down the chest, laid on the front of the body."""
    for t in np.linspace(-1, 1, n):
        h = Surf2(*getattr(P, 'dress', []), P.surf).front(P.nb[0] + w * math.sin(t * math.pi / 2), top - (top - low) * math.cos(t * math.pi / 2) ** .8, r)
        if h: ball(r, h[0], mat or pearl(), seg=16)

def pearls(P, n=46, r=.0042, z=.0, drop=.05, surf=None, mat=None):
    c = P.nb; s = surf or P.surf; m = mat or pearl()
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); zz = P.nb[2] + z - drop * (.5 + .5 * math.cos(a)) ** 1.5
        q = s.out(np.array([c[0], c[1], zz]), d, r * .8)
        if q is not None: ball(r, q, m, seg=20)

def earring(P, s, col, mat=None):
    e = P.v[P.headmask]; e = e[(np.abs(e[:, 0] - P.cx) > P.hw * .98) & (np.sign(e[:, 0] - P.cx) == s) & (e[:, 2] < P.ze + .02)]; p = e[e[:, 2].argmin()] + (s * .004, 0, -.002)
    g = metal((.9, .88, .84), .12); P.G += [ball(.0035, p, mat or gem(col)), tube([p, p + (0, 0, -.016)], .0005, g), lathe([(0, -.011), (.0045, -.005), (.0055, 0), (.003, .005), (0, .006)], p + (0, 0, -.026), mat or gem(col), 8, smooth=False)]

# ------------------------------------------------------------------ the suspects
def vivienne(blink=0, gaze=(0, 0)):
    P = tb(person('female', 41, .42, .42, face=[('head/head-oval', .6), ('cheek/*-cheek-bones-incr', .7), ('mouth/mouth-upperlip-volume-incr', .3), ('mouth/mouth-lowerlip-volume-incr', .35), ('nose/nose-point-width-decr', .5), ('nose/nose-scale-horiz-decr', .35), ('chin/chin-width-decr', .3), ('eyes/*-eye-scale-incr', .25), ('eyebrows/eyebrows-trans-up', .3), ('neck/neck-scale-vert-incr', .3)],
        expr=[('eyebrows-*-extern-up', .35), ('eye-*-slit', .18), ('mouth-corner-puller', .12)], iris=(.10, .22, .16), blink=blink, gaze=gaze, turn=(12, 3, -3), arms=dict(down=30),
        skin_kw=dict(tone=(.68, .43, .33), red=.35, lips=(.30, .012, .018), lip_gloss=.22, blush=.3, shadow=(.16, .10, .09))))
    hm = hair_mat(.28, .35, .22, rand=.18); bob(P, hm, waves=(92, .0065), vol=.018); brows(P, hair_mat(.7, .3), 260, .0022, .008, .021, .007)
    m = beaded((.006, .060, .036)); zn = P.nb[2]; x0 = P.nb[0]
    vee = lambda c: zn - .150 + np.abs(c[:, 0] - x0) * 1.45
    vcut = lambda c: either(both_(c[:, 2] - vee(c), .096 - np.abs(c[:, 0] - x0), P.nb[1] + .04 - c[:, 1]), neckhole(P, .094, .06)(c))
    o, s = shell(P, ['helper-tights'], torso_mask(P, False), .013, m, 14, 'gown', cut=vcut, folds=.004, levels=3)
    bead = metal((.92, .74, .40), .18)                                           # beaded neckline
    for sx in (1, -1):
        for t in np.linspace(0, 1, 34):
            x = x0 + sx * (.002 + .092 * t); h = s.front(x, zn - .152 + abs(x - x0) * 1.45, .004)
            if h: ball(.0034, h[0], bead if int(t * 33) % 3 else gem((.75, .95, .85), 2.2), seg=12)
    P.dress = [s]; hide_under(P, lambda v: (v[:, 2] < vee(v) - .03) & (np.abs(v[:, 0] - x0) < .14)); fur_stole(P, (.75, .68, .58)); pearls(P, 50, .0046, z=.045, drop=.03); necklace(P, 60, .0040, .082, zn + .02, zn - .085)
    d = P.surf.front(x0, zn - .092, .008)[0]; lathe([(0, -.016), (.007, -.008), (.010, 0), (.006, .007), (0, .008)], d, gem((.6, .8, 1), 2.3), 8, smooth=False); 
    for sx in (1, -1): earring(P, sx, (.7, .85, 1), gem((.8, .9, 1), 2.3))
    # diamond hair clip
    q, n_ = P.surf.near((P.cx - P.hw * 1.1, P.yc - .035, P.ze + .5 * P.u)); c = q + n_ * .024
    for i in range(9): a = i / 9 * 2 * math.pi; P.G.append(ball(.0036, c + np.array([n_[1] * -math.cos(a) * .010, n_[0] * math.cos(a) * .010, math.sin(a) * .013]), gem((.9, .95, 1), 2.4), seg=10))
    P.G.append(ball(.006, c, gem((.1, .6, .4), 1.6), seg=12))
    finish_head(P); return P

def fur_stole(P, col):
    m = hair_mat(.12, .3, .4, rand=.4); zn = P.nb[2]; pts = []; path = []
    for t in np.linspace(-1, 1, 41):
        a = t * 2.35; c = np.array([P.nb[0] + math.sin(a) * .205, P.nb[1] + .045 + math.cos(a) * .125 - .03 * abs(t), zn - .045 - .115 * abs(t) ** 2.2]); path.append(c)
    path = np.array(path); core = tube(path, .040, cloth([c * .5 for c in col], 300), [max(.1, (1 - abs(t) ** 8)) * (.75 + .25 * math.cos(t * 1.4)) for t in np.linspace(-1, 1, 41)])
    n = 36000; i = RNG.random(n) * 39.99; k = i.astype(int); f = (i - k)[:, None]; c = path[k] * (1 - f) + path[k + 1] * f; tan = path[k + 1] - path[k]; tan /= np.linalg.norm(tan, axis=1)[:, None]
    r = RNG.normal(0, 1, (n, 3)); r -= tan * (r * tan).sum(1)[:, None]; r /= np.linalg.norm(r, axis=1)[:, None]
    for q in range(n):
        d = r[q] + tan[q] * .55 * np.sign(k[q] - 20) + (0, 0, -.35) + RNG.normal(0, .15, 3); d /= np.linalg.norm(d); L = .020 + RNG.random() * .012; p = c[q] + r[q] * .036
        pts.append(np.array([p + d * L * t + (0, 0, -.006 * t * t) for t in (0, .33, .66, 1)]))
    strands(P, 'fur', pts, m, .00008, .00002, head=False)

def marsh(blink=0, gaze=(0, 0)):
    P = person('male', 66, .4, .72, face=[('head/head-round', .5), ('neck/neck-double-incr', .5), ('nose/nose-volume-incr', .5), ('cheek/*-cheek-volume-incr', .4), ('eyes/*-eye-bag-incr', .6), ('nose/nose-point-width-incr', .3), ('mouth/mouth-scale-horiz-decr', .2)],
        expr=[('eyebrows-*-inner-up', .7), ('mouth-depression', .15), ('mouth-compression', .3)], iris=(.13, .10, .06), blink=blink, gaze=gaze, turn=(-13, 2, 2), arms=dict(down=30),
        skin_kw=dict(tone=(.64, .38, .29), red=1.2, age=.8, lips=(.40, .16, .14), lip_gloss=.4))
    hm = hair_mat(rough=.35, grey=.32); slick(P, hm, 15000, None, .005, .006, .035, bald=lambda x, f, z: (z > .42) & (f > -.75))
    brows(P, hm, 420, .0055, .003, .018, .012); moustache(P, hm, 2400, .034, .0085, .013, .012, .015)
    suit(P, (.10, .072, .042), tie='long', tie_col=(.10, .012, .018), waistcoat=(.085, .06, .038), lap_w=.082, coat_kw=dict(scale=3600, col2=(.15, .115, .07), rough=.95, weave=.3)); spectacles(P, metal((.8, .58, .25), .18)); finish_head(P); return P

def clara(blink=0, gaze=(0, 0)):
    P = tb(person('female', 25, .45, .42, face=[('head/head-triangular', .25), ('mouth/mouth-lowerlip-volume-incr', .5), ('mouth/mouth-upperlip-volume-incr', .15), ('eyes/*-eye-scale-incr', .5), ('nose/nose-scale-horiz-decr', .4), ('nose/nose-point-up', .4), ('nose/nose-scale-vert-decr', .25), ('chin/chin-width-decr', .3), ('nose/nose-width3-decr', .4)],
        expr=[('eyebrows-*-inner-up', .55), ('eyebrows-*-down', .25), ('mouth-depression', .12)], iris=(.16, .28, .42), blink=blink, gaze=gaze, turn=(-14, 1, 4), arms=dict(down=30),
        skin_kw=dict(tone=(.70, .45, .35), red=.8, lips=(.34, .03, .035), lip_gloss=.3, blush=.45, shadow=(.30, .15, .13))))
    hm = hair_mat(.5, 1.0, .25, rand=.2); bob(P, hm, part=-.3, end=-.5, vol=.020, waves=(125, .0075), inward=.6); brows(P, hair_mat(.75, .8), 300, .0028, .005, .020, .008)
    zn, x0 = P.nb[2], P.nb[0]; m = beaded((.24, .006, .014), (.85, .50, .30), .046); scoop = lambda c: zn - .075 + 5.5 * np.abs(c[:, 0] - x0) ** 2
    o, s = shell(P, ['helper-tights'], torso_mask(P, False), .013, m, 14, 'dress', levels=3, cut=lambda c: either(both_(c[:, 2] - scoop(c), .088 - np.abs(c[:, 0] - x0), P.nb[1] + .04 - c[:, 1]), neckhole(P, .088, .05)(c), both_(np.abs(c[:, 0] - x0) - .138 + .25 * np.clip(P.sh[2] - .02 - c[:, 2], -.02, 0), c[:, 2] - P.sh[2] + .07)), folds=.004)
    hide_under(P, lambda v: (v[:, 2] < scoop(v) - .03) & (np.abs(v[:, 0] - x0) < np.where(v[:, 2] > P.sh[2] - .09, .112, .14))); gold = metal((.9, .68, .33), .16); necklace(P, 56, .0024, .07, zn + .03, zn - .035, gold); h = P.surf.front(x0, zn - .042, .004)[0]; lathe([(0, -.012), (.006, -.005), (.007, .002), (0, .008)], h, gem((.8, .02, .04)), 8, smooth=False)
    for sx in (1, -1): earring(P, sx, (.85, .03, .05))
    # beaded headband sitting on the hair
    c = np.array([P.cx, P.yc, P.ze + .52 * P.u]); hb = []
    for i in range(96):
        a = 2 * math.pi * i / 96; d = np.array([math.sin(a), -math.cos(a), 0]); q = P.surf.out(c + (0, 0, .010 * math.cos(a)), d, .017); hb.append(q if q is not None else hb[-1])
    hb = np.array(hb); P.G.append(band([hb + (0, 0, -.007), hb, hb + (0, 0, .007)], satin((.16, .006, .012)), .002))
    for i in range(0, 96, 2): dd = hb[i] - c; dd /= np.linalg.norm(dd); P.G.append(ball(.0028, hb[i] + dd * .003, gold if i % 4 else gem((.9, .9, .95), 2.3), seg=10))
    finish_head(P); return P

def crane(blink=0, gaze=(0, 0)):
    P = person('male', 68, .35, .3, face=[('head/head-rectangular', .7), ('head/head-scale-vert-incr', .4), ('nose/nose-hump-incr', .6), ('nose/nose-scale-vert-incr', .4), ('cheek/*-cheek-inner-decr', .6), ('cheek/*-cheek-bones-incr', .6), ('mouth/mouth-upperlip-volume-decr', .5), ('eyes/*-eye-bag-incr', .5), ('eyes/*-eye-eyefold-down', .4)],
        expr=[('eyebrows-*-up', .3), ('mouth-compression', .4), ('eye-*-slit', .25)], iris=(.25, .33, .38), blink=blink, gaze=gaze, turn=(8, -5, 0), arms=dict(down=30),
        skin_kw=dict(tone=(.60, .39, .31), red=.6, age=1, lips=(.38, .19, .17), lip_gloss=.45))
    hm = hair_mat(rough=.26, grey=.62); hl = [(-1.1, -.95), (-.55, -.8), (-.25, -.5), (-.02, -.12), (.12, -.1), (.2, .3), (.35, .75), (.7, .72), (1.1, .72)]
    slick(P, hm, 24000, .45, .0055, .0035, .08, hairline=hl); brows(P, hm, 380, .0045, .005, .020, .010)
    suit(P, (.010, .010, .012), tie='bow', tie_col=(.75, .74, .71), stiff=True, sat=True, waistcoat=(.70, .69, .66), notch=False, collar_h=.045); finish_head(P); return P

def vane(blink=0, gaze=(0, 0)):
    P = person('male', 46, .72, .55, face=[('head/head-square', .6), ('chin/chin-cleft-incr', .5), ('chin/chin-width-incr', .4), ('chin/chin-prominent-incr', .3), ('cheek/*-cheek-bones-incr', .4), ('nose/nose-greek-incr', .3), ('eyebrows/eyebrows-trans-down', .3)],
        expr=[('eyebrows-right-up', .7), ('mouth-corner-puller', .35), ('eye-*-slit', .25)], iris=(.09, .15, .24), blink=blink, gaze=gaze, turn=(15, 0, -4), arms=dict(down=30),
        skin_kw=dict(tone=(.56, .33, .22), red=.7, age=.3, lips=(.40, .16, .13), beard=.55))
    hm = hair_mat(.96, .2, .2, rand=.1); slick(P, hm, 30000, .4, .009, .004, .09, wave=.35); brows(P, hm, 420, .0050, .003, .0155, .009); moustache(P, hm, 1500, .030, .0038, .0115, .004, .0085)
    suit(P, (.012, .015, .030), lapel_col=(.008, .008, .010), tie='bow', sat=True, stiff=True, notch=False, button=.30, lap_w=.09)
    for i, c in enumerate([(.45, .02, .03), (.03, .06, .30), (.55, .42, .10)]):   # medals on the left breast
        x, z = P.nb[0] + .105 + i * .021, P.nb[2] - .125; h, k = P.js.front(x, z, .010), P.js.front(x, z - .028, .009)
        if h and k: box((.017, .003, .030), h[0], cloth([q * .5 for q in c]), bev=.001); cyl(.0095, .003, k[0], metal((.85, .65, .3) if i != 1 else (.8, .8, .82), .42), (math.pi / 2, 0, 0))
    finish_head(P); return P

def iris(blink=0, gaze=(0, 0)):
    P = tb(person('female', 32, .42, .36, face=[('head/head-oval', .5), ('nose/nose-scale-horiz-decr', .35), ('cheek/*-cheek-bones-incr', .4), ('chin/chin-width-decr', .2), ('mouth/mouth-lowerlip-volume-incr', .2), ('eyes/*-eye-scale-incr', .3), ('nose/nose-point-width-decr', .3)],
        expr=[('eyebrows-*-down', .12), ('mouth-corner-puller', .08), ('mouth-compression', .1)], iris=(.17, .10, .05), blink=blink, gaze=gaze, turn=(5, 2, 0), arms=dict(down=30),
        skin_kw=dict(tone=(.66, .42, .33), red=.5, lips=(.42, .13, .12), lip_gloss=.4, blush=.2)))
    hm = hair_mat(.9, .35, .24, rand=.12); updo(P, hm); brows(P, hm, 360, .0036, .003, .0175, .0085)
    zn, x0 = P.nb[2], P.nb[0]; bl = cloth((.62, .57, .50), 1200, .7, .2, .2); keep = torso_mask(P)
    _, bs = shell(P, ['helper-tights'], keep, .007, bl, 20, 'blouse', cut=neckhole(P, .060, -.01), hang=.007, levels=3)
    r = [neck_ring(P, zn + .012 + dz, o, tilt=.012) for dz, o in ((0, .012), (.018, .007), (.036, .006), (.050, .008))]; band(r, bl, .002, 'collar')
    half = lambda z: np.interp(z, [zn - .26, zn - .1, zn + .03], [.012, .055, .078])
    cg = cloth((.055, .026, .085), 1500, .95, .15, .8); arm = H.weight_mask(['upperarm', 'lowerarm']); _, cs = shell(P, ['helper-tights'], keep, .011, cg, 7, 'cardigan', thick=.004, levels=3, pad=.004, hang=.017, cut=lambda c: either(both_(half(c[:, 2]) + .004 - np.abs(c[:, 0] - x0), P.nb[1] + .02 - c[:, 1]), neckhole(P, .078)(c)))
    both = cs; hide_under(P, lambda v: v[:, 2] < zn - .005)
    for s in (1, -1): sheet(both, [(x0 + s * (half(z) - .004), z) for z in (zn - .25, zn - .1, zn + .025)], [(x0 + s * (half(z) + .018), z) for z in (zn - .25, zn - .1, zn + .025)], cg, .005, nu=5, thick=.004)
    for i in range(4):
        h = bs.front(x0, zn - .045 - i * .045, .002)
        if h: ball(.0042, h[0], pearl(), (1, .5, 1), 14)
    h = r[1][0]; gold = metal((.8, .58, .28), .22); o = lathe([(0, 0), (.012, .0), (.0135, .002), (.012, .004), (0, .005)], h + (0, -.003, -.004), gold, 40, (math.pi / 2, 0, 0)); o.scale = (1, 1.25, 1)
    o = lathe([(0, 0), (.010, .0), (.008, .003), (0, .0045)], h + (0, -.0075, -.004), cloth((.75, .66, .56), 100, .4, 0, .05), 40, (math.pi / 2, 0, 0)); o.scale = (1, 1.25, 1)
    spectacles(P, metal((.10, .075, .06), .25), .0205, .0013); finish_head(P); return P

def updo(P, mat, n=36000):
    """Centre-parted hair drawn back into a low chignon."""
    hl = [(-1.1, -.8), (-.55, -.65), (-.25, -.35), (0, -.05), (.12, .05), (.2, .32), (.4, .5), (.7, .56), (1.1, .60)]
    bun = np.array([P.cx, P.yb + .024, P.ze - .02]); roots = scalp(P, n, hl)
    def field(p, t, r):
        s = 1 if r[0] > P.cx else -1; z = (p[2] - P.ze) / P.u; g = bun - p; g /= np.linalg.norm(g); f = (P.yc - p[1]) / (P.yb - P.yc)
        k = smoothstep(.75, .1, f); return g * (.35 + k) + np.array([s * .9 * (z > .5) * (1 - k * .8), .25, -.55 * (z > .1) * (1 - k * .6) + .1 * math.sin(p[1] * 110 + p[2] * 40)])
    s = comb(P, roots, field, lambda r: np.linalg.norm(bun - r) * 1.25, lambda p, t, r: .010 * math.sin(min(1, t * 1.6) * math.pi / 2) + .0004 * math.sin(p[2] * 200), 18, stop=lambda p: np.linalg.norm(p - bun) < .024, jitter=.2); strands(P, 'hair', s, mat, .000075, .00004)
    pts = []
    for i in range(9000):
        a0, r0 = RNG.random() * 6.283, RNG.random() ** .5; ph = RNG.random() * 6.283; R, q = .021, .0145 * r0; pts.append(np.array([bun + (R * math.cos(a0 + t) + q * math.cos(ph + t * 1.5) * math.cos(a0 + t), .5 * q * math.sin(ph + t * 1.5) + .004, R * math.sin(a0 + t) + q * math.cos(ph + t * 1.5) * math.sin(a0 + t)) for t in np.linspace(0, 1.8, 10)]))
    strands(P, 'bun', pts, mat, .00008, .00004); P.G.append(ball(.024, bun + (0, -.004, 0), cloth((.01, .007, .005)), (1, .5, 1)))

def edmund(blink=0, gaze=(0, 0)):
    P = person('male', 74, .5, .68, face=[('head/head-square', .5), ('nose/nose-hump-incr', .5), ('nose/nose-volume-incr', .3), ('eyes/*-eye-bag-incr', .5), ('cheek/*-cheek-volume-incr', .2)],
        expr=[('eyebrows-*-down', .5), ('mouth-compression', .3)], iris=(.2, .28, .34), blink=blink, gaze=gaze, turn=(-16, 0, 0), arms=dict(down=30), skin_kw=dict(tone=(.62, .38, .29), red=.9, age=1, lips=(.40, .18, .15)))
    hm = hair_mat(rough=.3, grey=.55); slick(P, hm, 24000, -.4, .008, .005, .08); brows(P, hm, 520, .006, .004, .018, .013); moustache(P, hm, 3000, .038, .008, .013, .010, .017); beard_full(P, hm)
    suit(P, (.012, .012, .014), tie='bow', sat=True, stiff=True, notch=False, waistcoat=(.65, .64, .6)); finish_head(P); return P

def beard_full(P, mat, n=9000):
    def shape(i): t = RNG.random() * 2 - 1; return P.cx + t * P.hw * .78, P.mz - .012 - RNG.random() * .035 * (1 - .3 * abs(t)) + .035 * abs(t) ** 2
    face_hair(P, mat, shape, n, .022, lambda x, z: (.25 * np.sign(x - P.cx), -.35, -1), lift=.003)

CAST = dict(vivienne=vivienne, marsh=marsh, clara=clara, crane=crane, vane=vane, iris=iris, edmund=edmund)
