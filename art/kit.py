"""Shared Blender helpers: a clean scene, node-material shorthand, simple modelling and the render set-up."""
import bpy, bmesh, math, numpy as np, os
from mathutils import Vector, Matrix

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    return sc

class M:
    """Tiny node-graph builder: m = M('oak'); m.n('ShaderNodeTexNoise', Scale=4) ..."""
    def __init__(s, name, **principled):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True; s.t = s.mat.node_tree
        s.bsdf = s.t.nodes['Principled BSDF']; s.out = s.t.nodes['Material Output']; s.set(s.bsdf, **principled)
        s._co = None
    def set(s, node, **kw):
        for k, val in kw.items():
            k = k.replace('_', ' '); i = node.inputs.get(k) or node.inputs[int(k[1:])] if not node.inputs.get(k) else node.inputs[k]
            if isinstance(val, bpy.types.NodeSocket): s.t.links.new(val, i)
            else:
                if i.type == 'RGBA' and not hasattr(val, '__len__'): val = (val, val, val, 1)
                if i.type == 'RGBA' and len(val) == 3: val = (*val, 1)
                if i.type == 'VECTOR' and not hasattr(val, '__len__'): val = (val, val, val)
                i.default_value = val
        return node
    def n(s, kind, props=None, **kw):
        node = s.t.nodes.new(kind)
        for k, val in (props or {}).items(): setattr(node, k, val)
        return s.set(node, **kw)
    def obj(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def uv(s): return s.n('ShaderNodeTexCoord').outputs['UV']
    def gen(s): return s.n('ShaderNodeTexCoord').outputs['Generated']
    def attr(s, name): return s.n('ShaderNodeAttribute', {'attribute_name': name}).outputs['Fac']
    def attrc(s, name): return s.n('ShaderNodeAttribute', {'attribute_name': name}).outputs['Color']
    def map(s, vec, scale=(1, 1, 1), rot=(0, 0, 0), loc=(0, 0, 0)):
        return s.n('ShaderNodeMapping', Vector=vec, Scale=scale, Rotation=rot, Location=loc).outputs[0]
    def noise(s, scale=5, detail=4, rough=.5, dist=0, vec=None, col=False):
        nd = s.n('ShaderNodeTexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=dist)
        s.t.links.new(vec if vec is not None else s.obj(), nd.inputs['Vector'])
        return nd.outputs[1 if col else 0]
    def voro(s, scale=5, vec=None, feature='F1', out='Distance', rand=1):
        nd = s.n('ShaderNodeTexVoronoi', {'feature': feature}, Scale=scale, Randomness=rand)
        s.t.links.new(vec if vec is not None else s.obj(), nd.inputs['Vector']); return nd.outputs[out]
    def ramp(s, fac, *stops):
        nd = s.n('ShaderNodeValToRGB', Fac=fac); e = nd.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = (c, c, c, 1) if not hasattr(c, '__len__') else (*c[:3], 1)
        return nd.outputs[0]
    def mix(s, fac, a, b, mode='MIX'):
        nd = s.n('ShaderNodeMix', {'data_type': 'RGBA', 'blend_type': mode}); ins = nd.inputs
        for sock, val in ((ins[0], fac), (ins[6], a), (ins[7], b)):
            if isinstance(val, bpy.types.NodeSocket): s.t.links.new(val, sock)
            else: sock.default_value = val if sock == ins[0] else ((*val[:3], 1) if hasattr(val, '__len__') else (val, val, val, 1))
        return nd.outputs[2]
    def math(s, op, a, b=0, c=0, clamp=False):
        nd = s.n('ShaderNodeMath', {'operation': op, 'use_clamp': clamp})
        for i, val in enumerate((a, b, c)):
            if isinstance(val, bpy.types.NodeSocket): s.t.links.new(val, nd.inputs[i])
            else: nd.inputs[i].default_value = val
        return nd.outputs[0]
    def bump(s, h, strength=.3, dist=.01, normal=None):
        nd = s.n('ShaderNodeBump', Strength=strength, Distance=dist, Height=h)
        if normal is not None: s.t.links.new(normal, nd.inputs['Normal'])
        return nd.outputs[0]
    def img(s, path, vec=None, data=False):
        im = bpy.data.images.load(path, check_existing=True)
        if data: im.colorspace_settings.name = 'Non-Color'
        nd = s.n('ShaderNodeTexImage', {'image': im})
        if vec is not None: s.t.links.new(vec, nd.inputs[0])
        return nd.outputs[0]
    def p(s, **kw): s.set(s.bsdf, **kw); return s

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def mesh(name, verts, faces, mat=None, uvs=None, smooth=False, attrs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in verts], [], [tuple(int(i) for i in f) for f in faces]); me.update()
    if uvs is not None:
        lay = me.uv_layers.new(name='uv'); lay.data.foreach_set('uv', np.asarray(uvs, 'f').ravel())
    for k, a in (attrs or {}).items():
        at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(a, 'f'))
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat.mat if isinstance(mat, M) else mat)
    return link(o)

def mod(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items(): setattr(m, k, v)
    return m

def bevel(o, w=.004, seg=2): mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', angle_limit=.6, harden_normals=False); return o

def box(size, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), bev=.004, seg=2, name='box'):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    sx, sy, sz = size
    uv = []
    for face in f:
        n = {(0, 3, 2, 1): 2, (4, 5, 6, 7): 2, (0, 1, 5, 4): 1, (2, 3, 7, 6): 1}.get(face, 0)
        for i in face:
            p = v[i]; uv.append((p[0] + .5, p[1] + .5) if n == 2 else (p[0] + .5, p[2] + .5) if n == 1 else (p[1] + .5, p[2] + .5))
    o = mesh(name, v, f, mat, uv); o.location = loc; o.rotation_euler = rot
    if bev: bevel(o, min(bev, min(size) * .3), seg)
    return o

def lathe(profile, loc=(0, 0, 0), mat=None, seg=48, rot=(0, 0, 0), scale=1, name='lathe', smooth=True):
    """profile: [(radius, z), ...] bottom to top, spun about z."""
    pr = [(r * scale, z * scale) for r, z in profile]; v, f, n = [], [], len(pr)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in pr]
    for i in range(seg):
        for j in range(n - 1):
            a, b = i * n + j, ((i + 1) % seg) * n + j; f.append((a, b, b + 1, a + 1))
    o = mesh(name, v, f, mat); o.location = loc; o.rotation_euler = rot
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if smooth: o.data.shade_smooth(); mod(o, 'EDGE_SPLIT', split_angle=.7)
    return o

def cyl(r, h, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), seg=32, name='cyl', bev=0):
    b = bev or min(r, h) * .06
    return lathe([(0, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2), (0, h / 2)], loc, mat, seg, rot, name=name)

def ball(r, loc=(0, 0, 0), mat=None, scale=(1, 1, 1), seg=32, name='ball'):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    if mat: me.materials.append(mat.mat)
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.scale = scale; return o

def tube(points, r, mat=None, radii=None, name='tube', cyclic=False, res=6, spline='POLY'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True; cu.resolution_u = 16
    if spline == 'BEZIER':
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
        for i, (bp, p) in enumerate(zip(sp.bezier_points, points)):
            bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = radii[i] if radii else 1
    else:
        sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
        for i, (q, p) in enumerate(zip(sp.points, points)): q.co = (*p, 1); q.radius = radii[i] if radii else 1
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    if mat: cu.materials.append(mat.mat)
    return link(o)

def extrude(poly, depth, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.003, name='ex'):
    """Extrudes a 2-D polygon (x, z) along y."""
    n = len(poly); v = [(x, -depth / 2, z) for x, z in poly] + [(x, depth / 2, z) for x, z in poly]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh(name, v, f, mat); o.location = loc; o.rotation_euler = rot
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if bev: bevel(o, bev)
    return o

def profile_run(profile, a, b, mat, name='mould', up=(0, 0, 1)):
    """Sweeps a 2-D profile [(out, up)] in a straight line from a to b (cornices, skirting, picture frames)."""
    a, b, up = Vector(a), Vector(b), Vector(up); d = (b - a).normalized(); out = d.cross(up).normalized(); n = len(profile)
    v = [a + out * x + up * z for x, z in profile] + [b + out * x + up * z for x, z in profile]
    f = [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    o = mesh(name, v, f, mat); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def look(o, at): o.rotation_euler = (Vector(at) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler(); return o

def camera(loc, at, lens=35, fstop=None, focus=None, shift=(0, 0)):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.shift_x, c.shift_y = shift; o = link(bpy.data.objects.new('cam', c)); o.location = loc; look(o, at)
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus or at) - Vector(loc)).length
    bpy.context.scene.camera = o; return o

def light(kind, loc, power, col=(1, 1, 1), size=.2, at=None, group='key', spot=60, blend=.6, size_y=None, spread=None):
    l = bpy.data.lights.new(group, kind); l.energy = power; l.color = col
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
        if spread: l.spread = math.radians(spread)
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend
    o = link(bpy.data.objects.new(group, l)); o.location = loc; o.lightgroup = group
    if at: look(o, at)
    return o

def emit(name, col, strength): m = M(name); m.p(Base_Color=0, Emission_Color=col, Emission_Strength=strength); return m

def hexc(h):
    h = h.lstrip('#'); return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))

def render(path, w, h, spp=64, exposure=0, groups=(), border=None, bounces=8):
    """Path-traces the scene. With `groups`, also writes one denoised EXR per light group so the game can relight it live."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp
    cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = bounces
    cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.threads_mode = 'AUTO'; r.use_persistent_data = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposure
    r.image_settings.file_format = 'PNG'; r.filepath = path
    if border: r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
    if groups: passes(path, groups)
    bpy.ops.render.render(write_still=True)

def passes(path, groups):
    """One denoised, linear EXR per light group plus depth: <path>_<group>.exr, <path>_depth.exr."""
    sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_z = True; vl.cycles.denoising_store_passes = True; sc.cycles.use_denoising = False
    for g in groups: vl.lightgroups.add(name=g)
    if not sc.world.lightgroup: sc.world.lightgroup = groups[0]
    t = bpy.data.node_groups.new('split', 'CompositorNodeTree'); sc.compositing_node_group = t; sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
    rl = t.nodes.new('CompositorNodeRLayers'); d, f = os.path.split(path)
    def out(sock, name):
        o = t.nodes.new('CompositorNodeOutputFile'); o.directory = d; o.file_name = f'{f}_{name}_'; o.format.media_type = 'IMAGE'; o.format.file_format = 'OPEN_EXR'; o.format.color_depth = '16'; o.format.exr_codec = 'ZIP'
        o.file_output_items.new('RGBA' if name != 'depth' else 'FLOAT', 'x'); t.links.new(sock, o.inputs[0])
    for g in groups:
        n = t.nodes.new('CompositorNodeDenoise'); t.links.new(rl.outputs['Combined_' + g], n.inputs['Image']); t.links.new(rl.outputs['Denoising Albedo'], n.inputs['Albedo']); t.links.new(rl.outputs['Denoising Normal'], n.inputs['Normal']); out(n.outputs[0], g)
    out(rl.outputs['Depth'], 'depth')
