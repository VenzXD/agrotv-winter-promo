# AgroTV Christmas promo v2 - cinematic: evergreen / burgundy / gold.   promo2.py H|V [sheet]
import os, sys, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FMT = sys.argv[1] if len(sys.argv) > 1 else 'H'
SHEET = 'sheet' in sys.argv
FPS = 50
W, H = (1920, 1080) if FMT == 'H' else (1080, 1920)
ROOT = 'D:/agro-work/felicia'
SRC = ROOT + '/02_FOOTAGE/targ'
CACHE = ROOT + '/09_WORK/cache2'
OUT = ROOT + '/10_EXPORT'
HERE = os.path.dirname(os.path.abspath(__file__))
PF = HERE + '/fonts/Playfair.ttf'; PFI = HERE + '/fonts/PlayfairItalic.ttf'
MS = 'C:/Windows/Fonts/Montserrat-VariableFont_wght.ttf'
PB = 'C:/Windows/Fonts/Poppins-ExtraBold.ttf'; PS = 'C:/Windows/Fonts/Poppins-SemiBold.ttf'

GREEN_D = (6, 22, 15); GREEN = (16, 52, 36); GREEN_L = (28, 78, 54)
BURG = (92, 16, 26); RED = (160, 28, 38)
GOLD = (214, 176, 106); GOLD_L = (246, 226, 170); CREAM = (245, 238, 222); WHITE = (255, 255, 255)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def seg(t, a, b): return clamp((t - a) / (b - a))
def eio(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def eout5(x): x = clamp(x); return 1 - (1 - x) ** 5
def ein(x): x = clamp(x); return x ** 3
def lerp(a, b, x): return a + (b - a) * x

# key: (file, in, speed, colour-fix)
SH = {
 'C4021': ('C4021', 0.8, 0.9, ''), 'C4023': ('C4023', 0.4, 0.6, ''), 'C4024': ('C4024', 0.3, 0.6, ''),
 'C4010': ('C4010', 1.0, 0.6, ''), 'C4035': ('C4035', 0.3, 0.6, ''), 'C4026': ('C4026', 0.0, 0.5, 'green'),
 'C3991': ('C3991', 3.0, 0.7, ''), 'C3995': ('C3995', 0.2, 0.7, ''), 'C3985': ('C3985', 1.2, 0.6, ''),
 'C3971': ('C3971', 0.6, 0.6, ''), 'C3973': ('C3973', 4.0, 0.7, ''), 'C4013': ('C4013', 0.4, 0.6, ''),
 'C4031': ('C4031', 0.4, 0.6, ''), 'C3970': ('C3970', 6.5, 0.6, ''), 'C4028': ('C4028', 0.3, 0.6, ''),
}

if FMT == 'H':
    DUR = 30.0; OPEN = 3.0; END = 25.5
    MONT = [  # start, end, key, transition-in, chapter
        (3.0, 5.5, 'C4021', 'leak', None),
        (5.5, 7.0, 'C4023', 'dissolve', None),
        (7.0, 8.0, 'C4024', 'cut', None),
        (8.0, 11.0, 'C4010', 'cut', ('I', 'Gusturi de', 'sărbătoare', 'IZVAR  ·  BABA NEAGRĂ  ·  DULCIURI', 'L')),
        (11.0, 12.0, 'C4035', 'cut', None),
        (12.0, 13.0, 'C4026', 'leak', None),
        (13.0, 16.0, 'C3991', 'cut', ('II', 'Bucuria', 'iernii', 'PATINOAR  ·  CARUSEL  ·  ZÂMBETE', 'R')),
        (16.0, 17.0, 'C3995', 'cut', None),
        (17.0, 18.0, 'C3985', 'cut', None),
        (18.0, 21.0, 'C3971', 'dissolve', ('III', 'Tradiții', 'vii', 'MOȘ CRĂCIUN  ·  CĂSUȚA POVEȘTILOR', 'L')),
        (21.0, 22.0, 'C3973', 'cut', None),
        (22.0, 23.0, 'C4013', 'cut', None),
        (23.0, 25.5, 'C4028', 'leak', None),
    ]
else:
    DUR = 20.0; OPEN = 2.5; END = 16.5
    MONT = [
        (2.5, 4.5, 'C4021', 'leak', None),
        (4.5, 5.5, 'C4023', 'dissolve', None),
        (5.5, 8.0, 'C4010', 'cut', ('I', 'Gusturi de', 'sărbătoare', 'IZVAR  ·  BABA NEAGRĂ', 'T')),
        (8.0, 9.0, 'C4035', 'cut', None),
        (9.0, 11.5, 'C3991', 'leak', ('II', 'Bucuria', 'iernii', 'PATINOAR  ·  ZÂMBETE', 'B')),
        (11.5, 12.5, 'C3995', 'cut', None),
        (12.5, 15.0, 'C3971', 'dissolve', ('III', 'Tradiții', 'vii', 'MOȘ CRĂCIUN  ·  POVEȘTI', 'T')),
        (15.0, 16.5, 'C4028', 'leak', None),
    ]
FOCUS = {'C3971': (0.42, 0.5), 'C3991': (0.5, 0.55), 'C4010': (0.45, 0.5), 'C3970': (0.55, 0.45), 'C3995': (0.55, 0.4),
         'C4013': (0.5, 0.55), 'C4021': (0.6, 0.5), 'C4028': (0.45, 0.5)}
if FMT == 'V': FOCUS['C3971'] = (0.6, 0.5)

# ---------------- footage ----------------
def need():
    n = {}
    for i, (a, b, k, tr, ch) in enumerate(MONT):
        n[k] = max(n.get(k, 0), b - a + 0.9)
    return n

def cpath(k): return '%s/%s.rgb' % (CACHE, k)

def extract_all():
    os.makedirs(CACHE, exist_ok=True); jobs = []
    for k, s in need().items():
        p = cpath(k)
        if os.path.exists(p) and os.path.getsize(p) > 0: continue
        f, i0, sp, fix = SH[k]; vf_b = -0.01
        n = int(math.ceil(s * FPS * sp)) + 3
        cb = 'colorbalance=rs=-0.01:gs=0.012:bs=0.0:rm=0.02:bm=-0.02:rh=0.045:gh=0.012:bh=-0.045'
        if fix == 'green': vf_b = -0.06; cb = 'colorbalance=rs=0.04:gs=-0.07:bs=-0.01:rm=0.06:gm=-0.08:bm=-0.02:rh=0.05:gh=-0.02:bh=-0.05'
        vf = ('scale=1920:1080:flags=lanczos,format=yuv422p,eq=contrast=1.06:saturation=1.08:brightness=%.2f,format=gbrp,%s,'
              "curves=all='0/0.025 0.25/0.21 0.6/0.63 1/0.97',format=rgb24" % (vf_b, cb))
        jobs.append(['ffmpeg', '-v', 'error', '-y', '-ss', str(i0), '-i', '%s/%s.MP4' % (SRC, f), '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', p])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(subprocess.run, jobs))

_MM = {}
def mm(k):
    if k not in _MM:
        p = cpath(k); n = os.path.getsize(p) // (1920 * 1080 * 3)
        _MM[k] = np.memmap(p, np.uint8, 'r', shape=(n, 1080, 1920, 3))
    return _MM[k]

def src_frame(k, tl):
    a = mm(k); n = a.shape[0]; i = int(max(0.0, tl) * FPS * SH[k][2])
    if n > 1:
        per = 2 * (n - 1); i %= per
        if i >= n: i = per - i
    return a[min(i, n - 1)]

def clip(k, tl, zoom=1.0, focus=None, w=W, h=H):
    focus = focus or FOCUS.get(k, (0.5, 0.5))
    arr = src_frame(k, tl); sh, sw = arr.shape[:2]; a = w / h
    cw = min(sw, sh * a) / zoom; ch = cw / a
    x0 = clamp(focus[0] * sw - cw / 2, 0, sw - cw); y0 = clamp(focus[1] * sh - ch / 2, 0, sh - ch)
    im = Image.fromarray(np.asarray(arr))
    return np.asarray(im.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32) / 255.0

# ---------------- look ----------------
@functools.lru_cache(maxsize=1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 * 0.8 + ((y - H / 2) / (H / 2)) ** 2 * 0.8)
    return (1 - 0.38 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)

@functools.lru_cache(maxsize=1)
def grains():
    rng = np.random.default_rng(5)
    g = []
    for i in range(6):
        n = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
        n = np.asarray(Image.fromarray(n).resize((W, H), Image.BILINEAR))
        g.append(n[..., None] * 0.018)
    return g

def bloom(a, amt=0.22):
    small = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W // 6, H // 6), Image.BILINEAR)
    s = np.asarray(small).astype(np.float32) / 255.0
    l = s.mean(axis=2, keepdims=True)
    hi = s * np.clip((l - 0.62) / 0.38, 0, 1)
    hi_img = Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    hb = np.asarray(hi_img.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
    hb = hb * np.array([1.0, 0.78, 0.55], np.float32)  # warm halation
    return 1 - (1 - a) * (1 - hb * amt * 2.2)

@functools.lru_cache(maxsize=1)
def leak_img():
    lw, lh = W // 4, H // 4
    y, x = np.mgrid[0:lh, 0:lw].astype(np.float32)
    out = np.zeros((lh, lw, 3), np.float32)
    for cx, cy, r, col in ((0.35, 0.45, 0.45, (1.0, 0.62, 0.25)), (0.62, 0.6, 0.35, (1.0, 0.82, 0.5)),
                           (0.5, 0.3, 0.55, (0.95, 0.35, 0.18)), (0.8, 0.5, 0.25, (1.0, 0.95, 0.8))):
        d = ((x / lw - cx) ** 2 + ((y / lh - cy) * lh / lw) ** 2) / r ** 2
        out += np.exp(-d * 3)[..., None] * np.array(col, np.float32)
    return np.clip(out, 0, 1.5)

def add_leak(a, amt, shift):
    if amt <= 0.003: return a
    L = leak_img(); lw = L.shape[1]
    sx = int(shift * lw * 0.6)
    Ls = np.roll(L, sx, axis=1)
    big = np.asarray(Image.fromarray((np.clip(Ls / 1.5, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0 * 1.5
    return 1 - (1 - a) * (1 - np.clip(big * amt, 0, 1))

def finish(a, t, n):
    a = a * vignette()
    a = a + grains()[n % 6]
    return np.clip(a, 0, 1)

# ---------------- type ----------------
@functools.lru_cache(maxsize=64)
def font(path, size, wght=None):
    f = ImageFont.truetype(path, int(size))
    if wght: f.set_variation_by_axes([wght])
    return f

@functools.lru_cache(maxsize=256)
def tmask(s, path, size, wght=None, track=0.0):
    f = font(path, size, wght); asc, desc = f.getmetrics(); pad = int(size * 0.35)
    if track == 0:
        w = int(f.getlength(s)) + 2 * pad
        m = Image.new('L', (w, asc + desc + 2 * pad), 0); ImageDraw.Draw(m).text((pad, pad), s, font=f, fill=255)
    else:
        xs, x = [], 0.0
        for c in s: xs.append(x); x += f.getlength(c) + track * size
        w = int(x) + 2 * pad
        m = Image.new('L', (w, asc + desc + 2 * pad), 0); d = ImageDraw.Draw(m)
        for c, xx in zip(s, xs): d.text((xx + pad, pad), c, font=f, fill=255)
    bb = m.getbbox() or (0, 0, 1, 1)
    p = int(size * 0.25)
    return m.crop((bb[0] - p, bb[1] - p, bb[2] + p, bb[3] + p))

@functools.lru_cache(maxsize=64)
def gold_fill(w, h, shift=0.0):
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :] * 0.75 + np.linspace(0, 1, h, dtype=np.float32)[:, None] * 0.45 + shift
    stops = [(0.0, (150, 110, 50)), (0.22, (236, 208, 142)), (0.42, (196, 152, 78)), (0.58, (255, 241, 200)),
             (0.78, (184, 140, 66)), (1.0, (232, 200, 130)), (1.25, (150, 110, 50))]
    xs = np.array([s[0] for s in stops], np.float32); cs = np.array([s[1] for s in stops], np.float32)
    x = np.mod(x, 1.25)
    out = np.stack([np.interp(x, xs, cs[:, i]) for i in range(3)], -1)
    return Image.fromarray(out.astype(np.uint8), 'RGB')

def colorize(mask, col, alpha=1.0):
    im = Image.new('RGBA', mask.size, col + (0,))
    im.putalpha(mask if alpha >= 0.999 else mask.point(lambda v: int(v * alpha)))
    return im

def gold_text(mask, glow=0.45, shift=0.0):
    g = gold_fill(mask.width, mask.height, round(shift, 2)).convert('RGBA'); g.putalpha(mask)
    if glow > 0:
        gl = colorize(mask.filter(ImageFilter.GaussianBlur(max(2, mask.height * 0.12))), (255, 196, 110), glow)
        gl.alpha_composite(g); return gl
    return g

def paste(base, im, x, y, alpha=1.0):
    x, y = int(round(x)), int(round(y))
    if alpha <= 0.003: return
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(base.width, x + im.width), min(base.height, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    part = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    if part.mode != 'RGBA': part = part.convert('RGBA')
    if alpha < 0.997: part.putalpha(part.getchannel('A').point(lambda v: int(v * alpha)))
    base.alpha_composite(part, (x0, y0))

def rise(base, im, cx, cy, p, dist=26):
    """fade + rise + de-blur"""
    p = clamp(p)
    if p <= 0: return
    e = eout5(p)
    img = im
    r = (1 - e) * 6
    if r > 0.4:
        img = im.filter(ImageFilter.GaussianBlur(r))
    paste(base, img, cx - im.width / 2, cy - im.height / 2 + (1 - e) * dist, e)

@functools.lru_cache(maxsize=4096)
def glyph_blur(c, path, size, wght, rq):
    m = tmask(c, path, size, wght)
    return m.filter(ImageFilter.GaussianBlur(rq * 0.5)) if rq > 0 else m

def letters_gold(base, s, path, size, wght, cx, cy, t0, t, stagger=0.045, dur=0.9, glow=0.5, shift=0.0, alpha=1.0):
    """per-letter blur-in in gold"""
    f = font(path, size, wght)
    total = f.getlength(s); pad = int(size * 0.6)
    asc, desc = f.getmetrics()
    Wm, Hm = int(total) + 2 * pad, asc + desc + 2 * pad
    m = Image.new('L', (Wm, Hm), 0)
    any_ = False
    for i, c in enumerate(s):
        if c == ' ': continue
        p = seg(t, t0 + i * stagger, t0 + i * stagger + dur)
        if p <= 0: continue
        any_ = True
        e = eout5(p); rq = int(round((1 - e) * 16))
        g = glyph_blur(c, path, size, wght, rq)
        x = pad + f.getlength(s[:i]); gm = tmask(c, path, size, wght)
        # tmask crops: estimate offset from the glyph's own bbox
        bb = f.getbbox(c)
        ox = x + bb[0] - int(size * 0.25) - (g.width - gm.width) / 2
        oy = pad + bb[1] - int(size * 0.25) + (1 - e) * size * 0.18 - (g.height - gm.height) / 2
        a = g.point(lambda v, e=e: int(v * e))
        m.paste(Image.fromarray(np.maximum(np.asarray(m.crop((int(ox), int(oy), int(ox) + a.width, int(oy) + a.height))), np.asarray(a))), (int(ox), int(oy)))
    if not any_: return
    im = gold_text(m, glow, shift)
    paste(base, im, cx - Wm / 2, cy - Hm / 2 - (desc - asc) / 2 * 0 - size * 0.12, alpha)

def caps(s, size, col=CREAM, track=0.32, wght=500):
    return colorize(tmask(s, MS, size, wght, track), col)

# ---------------- particles ----------------
@functools.lru_cache(maxsize=1)
def bokeh_sprites():
    out = []
    for s in (18, 28, 40, 56, 76):
        S = s * 3; m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
        d.ellipse((S * 0.08, S * 0.08, S * 0.92, S * 0.92), fill=150)
        d.ellipse((S * 0.08, S * 0.08, S * 0.92, S * 0.92), outline=230, width=max(2, S // 22))
        m = m.filter(ImageFilter.GaussianBlur(S * 0.035)).resize((s, s), Image.LANCZOS)
        out.append(m)
    return out

@functools.lru_cache(maxsize=1)
def bokeh_parts():
    rng = np.random.default_rng(21); P = []
    cols = [(255, 214, 140), (255, 190, 110), (255, 236, 200), (230, 120, 90), (255, 200, 120)]
    for i in range(34 if FMT == 'H' else 30):
        P.append(dict(x=rng.random() * W, y=rng.random() * H, s=int(rng.integers(0, 5)), c=cols[int(rng.integers(0, 5))],
                      vx=(rng.random() - 0.5) * 14, vy=-6 - rng.random() * 14, a=0.10 + rng.random() * 0.22,
                      tw=0.4 + rng.random() * 1.2, ph=rng.random() * 6.28))
    return P

def draw_bokeh(base, t, amt):
    if amt <= 0: return
    sp = bokeh_sprites()
    for p in bokeh_parts():
        x = (p['x'] + t * p['vx']) % (W + 160) - 80; y = (p['y'] + t * p['vy']) % (H + 160) - 80
        a = p['a'] * (0.65 + 0.35 * math.sin(t * p['tw'] + p['ph'])) * amt
        m = sp[p['s']]
        paste(base, colorize(m, p['c']), x - m.width / 2, y - m.height / 2, a)

@functools.lru_cache(maxsize=1)
def snow_sprites():
    out = []
    for s in (4, 6, 8, 11):
        S = s * 4; m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((S * 0.2, S * 0.2, S * 0.8, S * 0.8), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(S * 0.12)).resize((s, s), Image.LANCZOS)
        out.append(colorize(m, WHITE))
    return out

@functools.lru_cache(maxsize=1)
def snow_parts():
    rng = np.random.default_rng(8); P = []
    for i in range(120 if FMT == 'H' else 100):
        s = int(rng.integers(0, 4))
        P.append(dict(x=rng.random() * W, y=rng.random() * (H + 60), s=s, v=30 + s * 16 + rng.random() * 20,
                      a=8 + rng.random() * 20, w=0.25 + rng.random() * 0.5, ph=rng.random() * 6.28, al=0.35 + 0.15 * s))
    return P

def draw_snow(base, t, amt):
    if amt <= 0: return
    sp = snow_sprites()
    for p in snow_parts():
        y = (p['y'] + t * p['v']) % (H + 60) - 30; x = p['x'] + math.sin(t * p['w'] * 2 + p['ph']) * p['a']
        s = sp[p['s']]; paste(base, s, x - s.width / 2, y - s.height / 2, p['al'] * amt)

@functools.lru_cache(maxsize=8)
def sparkle_img(s):
    S = s * 4; m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); c = S / 2
    d.polygon([(c, 0), (c + S * 0.06, c - S * 0.06), (S, c), (c + S * 0.06, c + S * 0.06), (c, S), (c - S * 0.06, c + S * 0.06), (0, c), (c - S * 0.06, c - S * 0.06)], fill=255)
    g = m.filter(ImageFilter.GaussianBlur(S * 0.06)); m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(g)))
    m = m.resize((s, s), Image.LANCZOS)
    glow = m.filter(ImageFilter.GaussianBlur(s * 0.12))
    out = colorize(glow, (255, 200, 120), 0.8); out.alpha_composite(colorize(m, GOLD_L))
    return out

def sparkle(base, x, y, s, a):
    if a <= 0.01: return
    im = sparkle_img(int(s))
    paste(base, im, x - im.width / 2, y - im.height / 2, a)

# ---------------- backgrounds ----------------
@functools.lru_cache(maxsize=2)
def bg_green():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.clip(np.sqrt(((x - W / 2) / (W * 0.7)) ** 2 + ((y - H * 0.45) / (H * 0.7)) ** 2), 0, 1)[..., None]
    c = np.array(GREEN_L, np.float32) * (1 - d) ** 1.3 + np.array(GREEN_D, np.float32) * (1 - (1 - d) ** 1.3)
    # subtle burgundy warmth at bottom
    c += (np.clip((y / H - 0.65) / 0.35, 0, 1) ** 2)[..., None] * np.array([30, -6, -2], np.float32)
    return np.clip(c / 255.0, 0, 1)

def gold_line(base, x0, y0, x1, y1, p, width=2, alpha=1.0):
    if p <= 0: return
    xe, ye = lerp(x0, x1, p), lerp(y0, y1, p)
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line((x0, y0, xe, ye), fill=GOLD + (int(255 * alpha),), width=width)
    base.alpha_composite(lay)

# ---------------- logo (white mono) ----------------
@functools.lru_cache(maxsize=4)
def logo_white(cap, shine=None):
    a = tmask('AGRO', PB, int(cap * 1.37), None, -0.012)
    bb = a.getbbox(); a = a.crop(bb)
    ph = int(a.height * 0.43); pw = a.width; ss = 4
    pm = Image.new('L', (pw * ss, ph * ss), 0); ImageDraw.Draw(pm).rounded_rectangle((0, 0, pw * ss - 1, ph * ss - 1), ph * ss // 2, fill=255)
    pm = pm.resize((pw, ph), Image.LANCZOS)
    t = tmask('TV MOLDOVA', PS, int(ph * 0.66), None, 0.16); t = t.crop(t.getbbox())
    if t.width > pw * 0.86: t = t.resize((int(pw * 0.86), max(1, int(t.height * pw * 0.86 / t.width))), Image.LANCZOS)
    knock = Image.new('L', (pw, ph), 0); knock.paste(t, ((pw - t.width) // 2, (ph - t.height) // 2))
    pm = Image.fromarray(np.clip(np.asarray(pm).astype(int) - np.asarray(knock), 0, 255).astype(np.uint8))
    gap = int(a.height * 0.10)
    M = Image.new('L', (pw, a.height + gap + ph), 0); M.paste(a, (0, 0)); M.paste(pm, (0, a.height + gap))
    return M

def draw_logo(base, cx, cy, cap, p, shine):
    if p <= 0: return
    M = logo_white(cap)
    im = colorize(M, WHITE)
    if 0 < shine < 1:
        # gold sheen band sweeping across
        w, h = M.size; x = np.arange(w, dtype=np.float32)[None, :]; y = np.arange(h, dtype=np.float32)[:, None]
        c = lerp(-0.3 * w, 1.3 * w, shine)
        band = np.exp(-(((x + y * 0.5) - c) / (w * 0.08)) ** 2)
        g = np.asarray(gold_fill(w, h)).astype(np.float32)
        rgb = 255 * (1 - band[..., None]) + g * band[..., None]
        im = Image.fromarray(rgb.astype(np.uint8), 'RGB').convert('RGBA'); im.putalpha(M)
    rise(base, im, cx, cy, p, 18)

# ---------------- scenes ----------------
def scene_open(t):
    """returns float array"""
    base = Image.fromarray((bg_green() * 255).astype(np.uint8)).convert('RGBA')
    draw_bokeh(base, t, clamp(t / 0.8))
    if FMT == 'H':
        ky, ty, ry = H * 0.40, H * 0.52, H * 0.62; tsize = 128
    else:
        ky, ty, ry = H * 0.42, H * 0.50, H * 0.58; tsize = 118
    rise(base, caps('TÂRGUL DE CRĂCIUN  ·  CHIȘINĂU', 26 if FMT == 'H' else 28, GOLD_L, 0.38), W / 2, ky, seg(t, 0.25, 1.1), 14)
    if FMT == 'H':
        letters_gold(base, 'Magia Crăciunului', PF, tsize, 600, W / 2, ty, 0.45, t)
    else:
        letters_gold(base, 'Magia', PF, tsize, 600, W / 2, ty - 70, 0.45, t)
        letters_gold(base, 'Crăciunului', PF, tsize, 600, W / 2, ty + 70, 0.65, t)
        ry += 70
    lp = eio(seg(t, 1.1, 2.0)); half = (360 if FMT == 'H' else 300) * lp
    gold_line(base, W / 2, ry, W / 2 - half, ry, 1, 2, 0.9); gold_line(base, W / 2, ry, W / 2 + half, ry, 1, 2, 0.9)
    sparkle(base, W / 2, ry, 34, eout(seg(t, 1.2, 1.6)) * (0.75 + 0.25 * math.sin(t * 7)))
    draw_snow(base, t, 0.6 * clamp(t / 1.0))
    return np.asarray(base.convert('RGB')).astype(np.float32) / 255.0

def panel_layer(t, a, b, ch):
    num, l1, l2, sub, side = ch
    pin = eio(seg(t, a, a + 0.7)); pout = eio(seg(t, b - 0.55, b - 0.05))
    if pin <= 0 or pout >= 1: return None, None
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if side in ('L', 'R'):
        pw = int(W * 0.40)
        off = (1 - pin) * pw + pout * pw
        x0 = -off if side == 'L' else W - pw + off
        rect = (int(x0), 0, int(x0 + pw), H)
        cx = x0 + pw / 2; cy = H / 2
        edge = (x0 + pw, 0, x0 + pw, H) if side == 'L' else (x0, 0, x0, H)
    else:
        ph = int(H * 0.40)
        off = (1 - pin) * ph + pout * ph
        y0 = -off if side == 'T' else H - ph + off
        rect = (0, int(y0), W, int(y0 + ph))
        cx = W / 2; cy = y0 + ph / 2
        edge = (0, y0 + ph, W, y0 + ph) if side == 'T' else (0, y0, W, y0)
    # panel fill: evergreen gradient
    pw_, ph_ = rect[2] - rect[0], rect[3] - rect[1]
    g = Image.fromarray((bg_green()[:ph_, :pw_] * 255).astype(np.uint8)) if (ph_ <= H and pw_ <= W) else None
    if g is not None: lay.paste(g, (rect[0], rect[1]))
    d = ImageDraw.Draw(lay)
    d.line(edge, fill=GOLD + (230,), width=3)
    # inner hairline frame
    ins = 28
    d.rectangle((rect[0] + ins, rect[1] + ins, rect[2] - ins, rect[3] - ins), outline=GOLD + (70,), width=1)
    # text
    ta = 1 - pout
    big = 92 if FMT == 'H' else 96
    gap = big * 0.95
    rise(lay, gold_text(tmask(num, PFI, 44, 500), 0.3), cx, cy - gap * 1.25, seg(t, a + 0.35, a + 0.95) * ta, 12)
    rise(lay, colorize(tmask(l1, PF, big, 500), CREAM), cx, cy - gap * 0.35, seg(t, a + 0.45, a + 1.05) * ta)
    rise(lay, gold_text(tmask(l2, PFI, big, 500), 0.35), cx, cy + gap * 0.55, seg(t, a + 0.55, a + 1.15) * ta)
    lp = eio(seg(t, a + 0.7, a + 1.3)) * ta
    gold_line(lay, cx, cy + gap * 1.25, cx - 70 * lp, cy + gap * 1.25, 1, 2)
    gold_line(lay, cx, cy + gap * 1.25, cx + 70 * lp, cy + gap * 1.25, 1, 2)
    rise(lay, caps(sub, 19 if FMT == 'H' else 22, CREAM, 0.28, 500), cx, cy + gap * 1.62, seg(t, a + 0.8, a + 1.35) * ta, 10)
    # focus: shift footage toward the visible side
    return lay, side

def shot(i, t):
    a, b, k, tr, ch = MONT[i]
    tl = t - (a - 0.45)
    z = 1.02 + 0.07 * seg(t, a - 0.45, b + 0.45)
    foc = FOCUS.get(k, (0.5, 0.5))
    if ch:
        s = ch[4]
        foc = {'L': (min(0.75, foc[0] + 0.2), foc[1]), 'R': (max(0.25, foc[0] - 0.2), foc[1]),
               'T': (foc[0], min(0.8, foc[1] + 0.2)), 'B': (foc[0], max(0.2, foc[1] - 0.2))}[s]
        z += 0.08 if s in 'LR' else 0.0
    return clip(k, tl, z, foc)

def scene_montage(t):
    idx = None
    for i, (a, b, k, tr, ch) in enumerate(MONT):
        if a <= t < b: idx = i
    if idx is None: idx = 0 if t < MONT[0][0] else len(MONT) - 1
    a, b, k, tr, ch = MONT[idx]
    img = shot(idx, t)
    # transitions into idx and out of idx
    if tr == 'dissolve' and t < a + 0.3 and idx > 0:
        p = eio((t - (a - 0.3)) / 0.6); img = shot(idx - 1, t) * (1 - p) + img * p
    if idx + 1 < len(MONT) and MONT[idx + 1][3] == 'dissolve' and t > b - 0.3:
        p = eio((t - (b - 0.3)) / 0.6); img = img * (1 - p) + shot(idx + 1, t) * p
    img = bloom(img)
    # light leaks around leak cuts
    for j, (aj, bj, kj, trj, chj) in enumerate(MONT):
        if trj == 'leak':
            amt = math.exp(-((t - aj) / 0.22) ** 2) * (0.55 if kj == 'C4026' else 0.85)
            if amt > 0.01: img = add_leak(img, amt, (t - aj) * 1.5)
    # panel
    if ch:
        lay, side = panel_layer(t, a, b, ch)
        if lay is not None:
            base = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
            base.alpha_composite(lay)
            img = np.asarray(base.convert('RGB')).astype(np.float32) / 255.0
    return img

def scene_end(t):
    tau = t - END
    base = Image.fromarray((bg_green() * 255).astype(np.uint8)).convert('RGBA')
    draw_bokeh(base, t, 1.0)
    if FMT == 'H':
        ty, sy, ry, ly, tsz, cap = H * 0.37, H * 0.48, H * 0.565, H * 0.70, 112, 76
        letters_gold(base, 'Sărbători fericite!', PF, tsz, 600, W / 2, ty, END + 0.25, t, 0.04, 0.9, 0.55)
        rise(base, caps('CRĂCIUN FERICIT ȘI UN AN NOU ÎMBELȘUGAT', 24, CREAM, 0.30), W / 2, sy, seg(tau, 1.0, 1.7), 12)
    else:
        ty, sy, ry, ly, tsz, cap = H * 0.36, H * 0.50, H * 0.585, H * 0.69, 126, 88
        letters_gold(base, 'Sărbători', PF, tsz, 600, W / 2, ty, END + 0.25, t, 0.04, 0.9, 0.55)
        letters_gold(base, 'fericite!', PF, tsz, 600, W / 2, ty + 140, END + 0.45, t, 0.04, 0.9, 0.55)
        rise(base, caps('CRĂCIUN FERICIT ȘI', 26, CREAM, 0.30), W / 2, sy, seg(tau, 1.0, 1.7), 12)
        rise(base, caps('UN AN NOU ÎMBELȘUGAT', 26, CREAM, 0.30), W / 2, sy + 46, seg(tau, 1.1, 1.8), 12)
    lp = eio(seg(tau, 1.2, 2.0)); half = (240 if FMT == 'H' else 220) * lp
    gold_line(base, W / 2 - 22, ry, W / 2 - 22 - half, ry, 1, 2); gold_line(base, W / 2 + 22, ry, W / 2 + 22 + half, ry, 1, 2)
    sparkle(base, W / 2, ry, 30, eout(seg(tau, 1.3, 1.7)) * (0.8 + 0.2 * math.sin(t * 6)))
    draw_logo(base, W / 2, ly, cap, seg(tau, 1.5, 2.3), seg(tau, 2.5, 3.4))
    # twinkles near title
    for k, (fx, fy, ph) in enumerate(((0.30, -0.05, 0.0), (0.71, 0.04, 1.7), (0.62, -0.07, 3.1))):
        a_ = max(0, math.sin(t * 2.2 + ph)) ** 6 * seg(tau, 1.2, 1.8)
        sparkle(base, W * fx, ty + H * fy, 26, a_)
    draw_snow(base, t, 0.7)
    a = np.asarray(base.convert('RGB')).astype(np.float32) / 255.0
    # fade in from last shot
    if tau < 0.6:
        p = eio(tau / 0.6)
        last = bloom(shot(len(MONT) - 1, t)) * 0.9
        a = last * (1 - p) + a * p
    return a

def render(t, n=0):
    if t < OPEN - 0.35:
        a = scene_open(t)
    elif t < OPEN + 0.0:
        # leak covers the switch from the title card into footage
        a = scene_open(t)
        a = add_leak(a, math.exp(-((t - OPEN) / 0.22) ** 2) * 1.05, (t - OPEN) * 1.5)
        if t > OPEN - 0.08: a = scene_montage(t)
    elif t < END:
        a = scene_montage(t)
    else:
        a = scene_end(t)
    a = finish(a, t, n)
    return Image.fromarray((a * 255).astype(np.uint8))

def render_frame(n): return render(n / FPS, n).tobytes()

# ---------------- audio ----------------
SR = 48000
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def tt(n): return np.arange(n) / SR

def celesta(f, dur=2.2, v=1.0):
    t = tt(int(SR * dur)); a = np.minimum(1, t / 0.003)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.25 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 6) \
        + 0.08 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 12)
    return s * a * v

def piano_bass(f, dur=2.0):
    t = tt(int(SR * dur)); a = np.minimum(1, t / 0.008)
    s = sum((1 / n) * np.sin(2 * np.pi * f * n * t) * np.exp(-t * (1.5 + n * 0.9)) for n in range(1, 6))
    return s * a

def strings(freqs, dur, att=0.8, rel=0.9):
    t = tt(int(SR * dur)); s = np.zeros_like(t)
    vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.2 * t)
    for f in freqs:
        for dt in (-0.003, 0.0, 0.0035):
            ph = 2 * np.pi * f * (1 + dt) * np.cumsum(vib) / SR
            for n in range(1, 9): s += (1 / n) * (0.82 ** n) * np.sin(n * ph)
    env = np.minimum(1, t / att) * np.clip((dur - t) / rel, 0, 1)
    return s * env / (len(freqs) * 3)

def boom():
    t = tt(int(SR * 2.5)); f = 38 + 30 * np.exp(-t * 6)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8) * np.minimum(1, t / 0.01)

def swell(rng, dur=1.2):
    n = int(SR * dur); t = tt(n); x = rng.standard_normal(n)
    y = np.zeros(n); acc = 0.0
    fc = 400 + 6000 * (t / dur) ** 2; al = 1 - np.exp(-2 * np.pi * fc / SR)
    for i in range(n): acc += al[i] * (x[i] - acc); y[i] = acc
    return y * (t / dur) ** 2.5

def bells(rng, v=1.0):
    n = int(SR * 0.1); t = tt(n); s = np.zeros(n)
    for f in rng.uniform(5500, 11000, 6): s += np.sin(2 * np.pi * f * t + rng.random() * 6)
    return (s * 0.1 + np.diff(rng.standard_normal(n + 1)) * 0.2) * np.exp(-t * 50) * v

def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g

def reverb(x, sec=2.6, mix=0.32):
    rng = np.random.default_rng(1); n = int(SR * sec); t = tt(n)
    ir = rng.standard_normal(n) * np.exp(-t * 2.4); ir[:int(SR * 0.012)] = 0
    L = len(x) + n; N = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    y *= np.std(x) / (np.std(y) + 1e-9)
    return x + mix * y

def make_audio(path):
    rng = np.random.default_rng(4)
    n = int(SR * (DUR + 2)); mus = np.zeros(n); fx = np.zeros(n)
    BAR = 2.0
    CH = {'D': (38, [62, 66, 69]), 'Bm': (35, [59, 62, 66]), 'G': (31, [59, 62, 67]), 'A': (33, [61, 64, 69]),
          'Em': (40, [59, 64, 67]), 'F#m': (42, [61, 66, 69])}
    prog = ['D', 'Bm', 'G', 'A', 'D', 'F#m', 'G', 'A']
    MEL = {'D': [78, 81, 86, 85], 'Bm': [83, 78, 74, 78], 'G': [79, 83, 86, 83], 'A': [81, 76, 73, 76],
           'F#m': [81, 78, 73, 78]}
    CH1 = MONT[3][0] if FMT == 'H' else MONT[2][0]
    nb = int(math.ceil(END / BAR))
    for b in range(nb):
        t0 = b * BAR
        if t0 >= END: break
        c = prog[b % 8]; root, pd = CH[c]
        L = min(BAR, END - t0)
        add(mus, strings([mtof(m) for m in pd] + [mtof(pd[0] - 12)], L + 0.9, 0.7 if b else 1.6), t0, 0.30 if t0 >= OPEN else 0.22)
        if t0 >= OPEN:
            add(mus, piano_bass(mtof(root)), t0, 0.42); add(mus, piano_bass(mtof(root + 7)), t0 + 1.0, 0.25)
        mel = MEL[c]
        for k, m in enumerate(mel):
            ts = t0 + k * 0.5
            if ts >= END: continue
            if t0 < OPEN and k % 2: continue
            add(mus, celesta(mtof(m)), ts, 0.20)
            if t0 >= CH1 and k in (1, 3): add(mus, celesta(mtof(m + 12), 1.2), ts + 0.25, 0.07)
        if t0 >= CH1:
            for q in range(8): add(mus, bells(rng, 1.0 if q % 2 == 0 else 0.5), t0 + q * 0.25, 0.30)
    # ending: G A D
    for c, o, L in (('G', 0.0, 1.0), ('A', 1.0, 1.0), ('D', 2.0, DUR - END - 2.0 + 1.0)):
        root, pd = CH[c]
        add(mus, strings([mtof(m) for m in pd] + [mtof(pd[0] - 12), mtof(pd[2] + 12)], L + 1.0, 0.25, 1.4), END + o, 0.34)
        add(mus, piano_bass(mtof(root), 3.0), END + o, 0.45)
    for k, m in enumerate([74, 78, 81, 86, 90, 93, 98]):
        add(mus, celesta(mtof(m), 3.0), END + 2.0 + k * 0.08, 0.16)
    # fx
    add(fx, boom(), 0.25, 0.35); add(fx, boom(), END + 0.05, 0.4)
    for a, b, k, tr, ch in MONT:
        if tr == 'leak': add(fx, swell(rng, 1.0), a - 1.0, 0.12)
        if ch: add(fx, boom(), a, 0.22)
    add(fx, swell(rng, 1.4), END - 1.4, 0.12)
    shine = END + 2.5
    add(fx, celesta(mtof(98), 2.0), shine + 0.35, 0.10); add(fx, celesta(mtof(103), 2.0), shine + 0.45, 0.07)
    mix = reverb(mus, 2.6, 0.34) + reverb(fx, 1.8, 0.2)
    t = tt(n); mix *= np.clip((DUR - t) / 0.8, 0, 1); mix *= np.clip(t / 0.05, 0, 1)
    mix = mix[:int(SR * DUR)]; mix /= np.max(np.abs(mix)) + 1e-9; mix *= 0.8
    st = np.stack([mix, mix], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    from multiprocessing import Pool
    extract_all()
    tag = 'ORIZONTAL_16x9' if FMT == 'H' else 'VERTICAL_9x16'
    nw = int(os.environ.get('PROMO_WORKERS', '12'))
    if SHEET:
        ts = ([0.5, 1.2, 2.4, 3.6, 6.2, 7.5, 8.5, 9.6, 12.0, 14.2, 16.5, 19.5, 22.5, 24.5, 25.9, 27.0, 28.2, 29.8] if FMT == 'H' else
              [0.5, 1.3, 2.2, 3.4, 5.0, 6.2, 7.0, 8.5, 9.8, 12.0, 13.4, 15.8, 16.8, 17.8, 18.8, 19.8])
        with Pool(nw) as pool: ims = pool.starmap(render, [(t, int(t * FPS)) for t in ts])
        tw = 480 if FMT == 'H' else 270; th = int(tw * H / W); cols = 6
        sheet = Image.new('RGB', (cols * tw, ((len(ims) + cols - 1) // cols) * th))
        for i, im in enumerate(ims):
            tm = im.resize((tw, th), Image.LANCZOS); ImageDraw.Draw(tm).text((6, 4), '%.1f' % ts[i], fill='yellow')
            sheet.paste(tm, ((i % cols) * tw, (i // cols) * th))
        sheet.save('%s/AGROTV_CRACIUN_v2_%s_sheet.jpg' % (OUT, tag), quality=88)
        sys.exit(0)
    wav = ROOT + '/04_AUDIO/promo2_%s.wav' % FMT
    make_audio(wav)
    out = '%s/AGROTV_CRACIUN_v2_%s.mp4' % (OUT, tag)
    lufs = '-23' if FMT == 'H' else '-14'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                           '-i', '-', '-i', wav, '-af', 'loudnorm=I=%s:TP=-1.5:LRA=11' % lufs, '-ar', '48000',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k',
                           '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    N = int(DUR * FPS)
    with Pool(nw) as pool:
        B = nw * 4
        for s0 in range(0, N, B):
            for b in pool.map(render_frame, range(s0, min(N, s0 + B)), chunksize=1):
                ff.stdin.write(b)
            print('frame', s0, '/', N, flush=True)
    ff.stdin.close(); ff.wait()
    print('DONE', out, flush=True)
