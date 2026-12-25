"""Renders the final plates.   python render_all.py [name ...]
Writes art/out/<name>_{key,fire,storm,depth}_x.exr and <name>.json (where flames, glass and eyes sit on screen)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stages import *
from bpy_extras.object_utils import world_to_camera_view as wcv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True)
W, H_, SPP, G = 1600, 900, int(os.environ.get('SPP', 72)), ['key', 'fire', 'storm']
def anchors(an):
    sc = bpy.context.scene; bpy.context.view_layer.update(); f = sc.camera.data.lens / 36; o = {}
    for k, p in an.items(): v = wcv(sc, sc.camera, Vector(p)); o[k] = [round(v.x, 5), round(1 - v.y, 5), round(v.z, 4), round(f / v.z, 5)]     # x, y, distance, screen widths per metre
    return o
def go(name):
    t = time.time(); reset()
    if name == 'portrait': portrait(); render(f'{TEX}/edmund.png', 736, 928, 96, .7); return print(name, time.time() - t, flush=True)
    who = name if name in cast.CAST else None; an = interview(who) if who else exterior() if name == 'exterior' else SCENES[name](); a = anchors(an); json.dump(a, open(f'{OUT}/{name}.json', 'w')); render(f'{OUT}/{name}', W, H_, SPP, groups=G); print(name, round(time.time() - t), flush=True)
    if who:                                                                      # the same shot with the eyes shut, just around the eyes
        t = time.time(); reset(); interview(who, 1); ex = [a['eyeL'], a['eyeR']]; m = .034 * a['eyeL'][3]; b = (min(e[0] for e in ex) - m, max(e[0] for e in ex) + m, 1 - max(e[1] for e in ex) - m * 1.5, 1 - min(e[1] for e in ex) + m * 1.5)
        render(f'{OUT}/{name}-blink', W, H_, SPP, groups=G, border=b); print(name, 'blink', round(time.time() - t), flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['portrait', 'study', 'exterior', 'iris', 'vivienne', 'marsh', 'gallery', 'library', 'clara', 'crane', 'vane', 'conservatory', 'cellar', 'bedrooms']:
        try: go(n)
        except Exception as e: import traceback; traceback.print_exc()
