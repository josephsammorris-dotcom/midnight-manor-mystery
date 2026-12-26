"""Paints the flat artwork (wallpaper, rugs, parquet, pictures, papers) into art/tex/. Everything is generated."""
import numpy as np, os, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter, zoom
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tex'); os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(3)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{OUT}/{n}.png')
def fbm(h, w, base=4, octs=6, tile=False):
    out = np.zeros((h, w)); amp = 1
    for o in range(octs):
        k = base * 2 ** o; g = R.random((min(h, k) + 3, min(w, int(k * w / h) + 1) + 3)); z = zoom(g, (h / (g.shape[0] - 3), w / (g.shape[1] - 3)), order=1)[:h, :w]; out += amp * z; amp *= .5
    out -= out.min(); return out / out.max()

def damask(n=768):
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1
    def motif(x, y):
        x = np.abs(x); r = np.hypot(x, y); a = np.arctan2(x, y); m = np.zeros_like(x)
        flame = .52 * (1 - np.abs(y) ** 1.6) * np.abs(np.cos(y * 2.2)) ** .5; m = np.maximum(m, (np.abs(x - flame) < .028) * (np.abs(y) < .92))
        for i, (cy, s, t) in enumerate([(-.45, .36, .5), (-.12, .42, .7), (.22, .34, .9), (.5, .22, 1.1)]):      # leaves
            px, py = x, y - cy; q = px * math.cos(t) - py * math.sin(t); p = px * math.sin(t) + py * math.cos(t); w = .11 * np.sin(np.clip(q / s, 0, 1) * math.pi) ** .8 * (1 + .25 * np.sin(q * 60)); m = np.maximum(m, (np.abs(p) < w) & (np.abs(p) > .012) & (q > 0) & (q < s))
        rr = np.hypot(x, y - .1); m = np.maximum(m, rr < .13 + .035 * np.cos(np.arctan2(x, y - .1) * 8)); m = np.where(rr < .05, 0, m); m = np.maximum(m, (np.abs(x) < .012) & (np.abs(y) < .8)); return m.astype(float)
    a = np.maximum(motif(x, y), motif(((x + 2) % 2) - 1, ((y + 2) % 2) - 1)); save(gaussian_filter(a, 1.2, mode='wrap'), 'damask')

def rug(w=1200, h=1800, a=(.20, .022, .022), b=(.014, .020, .045), c=(.42, .29, .13), name='rug'):
    S = 3; W, Hh = w // S, h // S; im = np.zeros((Hh, W, 3)); y, x = np.mgrid[0:Hh, 0:W]; d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, Hh - 1 - y))
    im[:] = a; cx, cy = np.abs(x - W / 2 + .5), np.abs(y - Hh / 2 + .5)
    fld = d > 62; px, py = (cx % 26) - 13, ((cy + 13 * (cx // 26 % 2)) % 26) - 13; pr = np.hypot(px, py); pa = np.arctan2(py, px); g = (pr < 5.5 + 2.2 * np.cos(4 * pa)) & fld; im[g] = np.array(c) * .62; im[(pr < 2.2) & fld] = b; im[(np.abs(np.abs(px) + np.abs(py) - 13) < .9) & fld] = np.array(b) * 1.3
    md = cx / (W * .30) + cy / (Hh * .27); im[(md < 1.08) & fld] = c; im[(md < 1.04) & fld] = b; st = (md < 1.0); ang = np.arctan2(cy, cx); rr = np.hypot(cx, cy)
    im[st & (np.sin(ang * 8 + rr * .11) > .55)] = c; im[st & (np.sin(rr * .30) > .8)] = a; im[(md < .34)] = a; im[(md < .30) & (np.cos(ang * 8) > .1)] = c; im[md < .1] = b
    co = (W * .5 - cx) / (W * .24) + (Hh * .5 - cy) / (Hh * .2); q = (co < 1.4) & fld; im[q] = b; im[q & (np.sin((cx + cy) * .3) * np.sin((cx - cy) * .3) > .5)] = c
    im[d <= 62] = c; bd = (d > 12) & (d < 58); im[bd] = b; u = np.where(np.minimum(y, Hh - 1 - y) < np.minimum(x, W - 1 - x), x, y); k = (u % 36) - 18; e = d - 35
    im[bd & (np.abs(k) + np.abs(e) < 15)] = a; im[bd & (np.abs(k) + np.abs(e) < 9)] = c; im[bd & (np.abs(k) + np.abs(e) < 4)] = b; im[(d > 17) & (d < 20) | (d > 51) & (d < 54)] = a; im[d < 5] = b
    im = im * (.72 + .5 * R.random((Hh, W, 1))) * (.75 + .5 * fbm(Hh, W, 6)[..., None]); im = np.kron(im, np.ones((S, S, 1))); save(np.clip(im, 0, 1) ** (1 / 2.2), name)

def parquet(n=2048, cells=32, k=5):
    """Herringbone: each cell belongs to a horizontal or a vertical plank k cells long."""
    c = n // 40; cells = 40; y, x = np.mgrid[0:c * cells, 0:c * cells]; i, j = x // c, y // c; fx, fy = x % c, y % c; d = (i - j) % (2 * k); hz = d < k
    pid = np.where(hz, ((i - d) % cells) * 97 + j * 13, 5003 + i * 89 + ((j + d) % cells) * 17); tone = R.random(20011)[pid % 20011]; e = c * .05
    along = np.where(hz, d * c + fx, (2 * k - 1 - d) * c + fy); across = np.where(hz, fy, fx); gap = (across < e) | (across > c - e) | (along < e) | (along > k * c - e)
    g = fbm(c * cells, c * cells, 6); grain = R.random((400, 97))[(across * 3 + pid) % 400, (pid + along // 60) % 97]; grain = .75 * grain + .25 * R.random(grain.shape)
    im = np.array([.40, .22, .11]) * (.62 + .55 * tone + .16 * grain + .15 * g)[..., None]; im[gap] *= .25; save(im, 'parquet'); save(gaussian_filter(1 - gap * .8 - .1 * grain, .8), 'parquet_h')

def painting(name, seed, w=900, h=640, moon=True):
    global R; R = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w]; u, v = x / w, y / h; pal = [((.05, .07, .10), (.42, .36, .24)), ((.10, .06, .04), (.60, .36, .16)), ((.04, .07, .07), (.35, .42, .36))][seed % 3]
    cl = fbm(h, w, 3); sky = np.array(pal[0]) + (np.array(pal[1]) - pal[0]) * ((v * 1.2) ** 1.5 * .7 + .55 * cl ** 2)[..., None]; im = sky
    if moon: im = im + np.exp(-np.hypot(x - w * .68, y - h * .26) / 42)[..., None] * np.array([.7, .62, .42])
    for k in range(5):
        ln = h * (.46 + .11 * k) - 60 * (1 - k * .12) * (zoom(R.random(7 + 5 * k), w / (7 + 5 * k), order=3)[:w] - .3); m = y > np.resize(ln, w)[None]; c = np.array(pal[0]) * (1.5 - .25 * k) + np.array(pal[1]) * .14 * (4 - k) / 4; im = np.where(m[..., None], c * (.7 + .6 * fbm(h, w, 14)[..., None]), im)
    sx = w * (.2 + .15 * (seed % 2)); 
    for t in range(9): dx = sx + R.normal(0, 60); hh = R.uniform(70, 190); m = (np.abs(x - dx) < 26 * np.clip((y - h * .72 + hh) / hh, 0, 1) * (.7 + .5 * fbm(h, w, 30))) & (y < h * .74) & (y > h * .72 - hh); im = np.where(m[..., None], np.array(pal[0]) * .55, im)
    st = gaussian_filter(R.random((h, w)), (1.0, 5)); st = (st - st.mean()) / st.std(); im = im * (1 + .06 * st[..., None]); vg = 1 - .6 * ((u - .5) ** 2 + (v - .5) ** 2) * 1.6; save(np.clip(im * vg[..., None], 0, 1) ** .8, name)

def paper(name='paper', w=600, h=800, lines=True, seed=1):
    global R; R = np.random.default_rng(seed); a = np.array([.86, .79, .64]) * (.86 + .2 * fbm(h, w, 5)[..., None]); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(im)
    if lines:
        for i in range(22):
            x = 70; y = 90 + i * 28
            while x < w - 80 - (R.random() < .2) * 200: l = int(R.uniform(12, 60)); d.line([(x, y), (x + l, y)], fill=(50, 38, 36), width=6); x += l + 11
    im.save(f'{OUT}/{name}.png')

def clockface():
    n = 512; im = Image.new('RGB', (n, n), (226, 214, 184)); d = ImageDraw.Draw(im)
    for r, w in ((250, 5), (205, 2), (120, 1)): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), outline=(40, 28, 20), width=w)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 40)
    for i, t in enumerate(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        a = math.radians(i * 30); s = Image.new('L', (150, 60)); ImageDraw.Draw(s).text((75, 30), t, 255, font=f, anchor='mm'); s = s.rotate(-i * 30, expand=True); im.paste((30, 20, 16), (int(256 + 178 * math.sin(a) - s.width / 2), int(256 - 178 * math.cos(a) - s.height / 2)), s)
    for a, l, w in ((337.5 + 0, 100, 13), (100, 150, 8)): t = math.radians(a); d.line([(256, 256), (256 + l * math.sin(t), 256 - l * math.cos(t))], fill=(16, 12, 14), width=w)
    d.ellipse((244, 244, 268, 268), fill=(16, 12, 14)); im.save(f'{OUT}/clock.png')

if __name__ == '__main__':
    damask(); rug(); rug(600, 2400, (.16, .018, .03), (.03, .02, .04), (.5, .36, .17), 'runner'); parquet(); [painting(f'pic{i}', i) for i in range(5)]; paper(); paper('blank', lines=False); clockface()
