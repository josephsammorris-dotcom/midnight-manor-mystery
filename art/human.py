"""Turns the CC0 MakeHuman base mesh and morph targets into a posed bust we can dress and light.

Only MakeHuman's CC0 *assets* are read (base.obj, .target, .mhskel, .mhw); none of its code is used.
Point MH_DATA at a checkout's makehuman/data folder.
Coordinates here are Blender's: metres, z up, the person faces -y, their left hand is +x.
"""
import json, os, functools
import numpy as np

MH = os.environ.get('MH_DATA', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../makehumancommunity/makehuman/makehuman/data'))

@functools.lru_cache(None)
def base():
    v, uv, faces, group = [], [], {}, None
    for line in open(os.path.join(MH, '3dobjs/base.obj')):
        p = line.split()
        if not p: continue
        if p[0] == 'v': v.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': uv.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': group = p[1]
        elif p[0] == 'f':
            c = [q.split('/') for q in p[1:]]
            faces.setdefault(group, []).append(([int(q[0]) - 1 for q in c], [int(q[1]) - 1 for q in c]))
    return np.array(v), np.array(uv), faces

@functools.lru_cache(None)
def target(name):
    idx, off = [], []
    for line in open(os.path.join(MH, 'targets', name + '.target')):
        p = line.split()
        if len(p) == 4 and p[0][0] != '#': idx.append(int(p[0])); off.append([float(x) for x in p[1:]])
    return np.array(idx, int), np.array(off).reshape(-1, 3)

@functools.lru_cache(None)
def rig():
    d = json.load(open(os.path.join(MH, 'rigs/default.mhskel')))
    w = json.load(open(os.path.join(MH, 'rigs/default_weights.mhw')))['weights']
    return d, w

def morph(gender, age, muscle=.5, weight=.5, extra=()):
    """gender 'male'/'female'; age 25..90; muscle/weight 0..1; extra = [(target, amount)]."""
    v = base()[0].copy()
    def add(name, amt):
        if abs(amt) < 1e-4: return
        i, o = target(name); v[i] += o * amt
    old = min(1, max(0, (age - 25) / 65)); ages = [('young', 1 - old), ('old', old)]
    def split(x, lo, mid, hi):
        return [(lo, max(0, 1 - 2 * x)), (mid, 1 - abs(2 * x - 1)), (hi, max(0, 2 * x - 1))]
    mus, wei = split(muscle, 'minmuscle', 'averagemuscle', 'maxmuscle'), split(weight, 'minweight', 'averageweight', 'maxweight')
    for a, wa in ages:
        add(f'macrodetails/caucasian-{gender}-{a}', wa)
        for m, wm in mus:
            for g, wg in wei:
                add(f'macrodetails/universal-{gender}-{a}-{m}-{g}', wa * wm * wg)
    for name, amt in extra:
        if name[:2] == '*-': add(name.replace('*-', 'l-'), amt); add(name.replace('*-', 'r-'), amt)
        elif '/*-' in name: add(name.replace('/*-', '/l-'), amt); add(name.replace('/*-', '/r-'), amt)
        elif '-*-' in name: add(name.replace('-*-', '-left-'), amt); add(name.replace('-*-', '-right-'), amt)
        else: add(name, amt)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) * .1

def rot(axis, deg):
    a = np.asarray(axis, float); a /= np.linalg.norm(a); t = np.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K

def joint(v, name):
    return v[rig()[0]['joints'][name]].mean(0)

def bone_head(v, bone): return joint(v, rig()[0]['bones'][bone]['head'])
def bone_tail(v, bone): return joint(v, rig()[0]['bones'][bone]['tail'])

def pose(v, rots):
    """rots: {bone: 3x3 world-space rotation about the bone's head}. Returns posed verts and bone matrices."""
    bones, weights = rig()[0]['bones'], rig()[1]
    M = {}
    def mat(b):
        if b in M: return M[b]
        par = bones[b]['parent']; P = mat(par) if par else np.eye(4)
        if b in rots:
            h = bone_head(v, b); L = np.eye(4); L[:3, :3] = rots[b]; L[:3, 3] = h - rots[b] @ h; P = P @ L
        M[b] = P; return P
    out, tot = np.zeros_like(v), np.zeros(len(v)); vh = np.c_[v, np.ones(len(v))]
    for b, w in weights.items():
        if b not in bones: continue
        a = np.array(w); i = a[:, 0].astype(int); k = a[:, 1]
        np.add.at(out, i, (vh[i] @ mat(b).T)[:, :3] * k[:, None]); np.add.at(tot, i, k)
    ok = tot > 1e-6; out[ok] /= tot[ok, None]; out[~ok] = v[~ok]
    return out, {b: mat(b) for b in bones}

def weight_mask(prefixes):
    m = np.zeros(len(base()[0]))
    for b, w in rig()[1].items():
        if b.startswith(tuple(prefixes)):
            a = np.array(w); m[a[:, 0].astype(int)] += a[:, 1]
    return np.clip(m, 0, 1)
