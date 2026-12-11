# AgroTV winter promo - Targul de Craciun footage + 2D graphics.  promo.py H|V [sheet]
import os, sys, math, json, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FMT = sys.argv[1] if len(sys.argv) > 1 else 'H'
SHEET = 'sheet' in sys.argv
FPS = 50
W, H = (1920, 1080) if FMT == 'H' else (1080, 1920)
U = 1.0
ROOT = 'D:/agro-work/felicia'
SRC = ROOT + '/02_FOOTAGE/targ'
CACHE = ROOT + '/09_WORK/cache'
OUT = ROOT + '/10_EXPORT'
FONTS = 'C:/Windows/Fonts/'
FX, FB, FS, FM = [FONTS + 'Poppins-%s.ttf' % s for s in ('ExtraBold', 'Bold', 'SemiBold', 'Medium')]
AUB = (27, 16, 48); AUB_L = (58, 32, 90); MAG = (143, 23, 102); TEAL = (0, 144, 153)
TEAL_L = (43, 179, 177); CREAM = (247, 240, 229); WHITE = (255, 255, 255)

# ---------------- easing ----------------
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def seg(t, a, b): return clamp((t - a) / (b - a))
def eio(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def eback(x, s=1.4): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, x): return a + (b - a) * x

# ---------------- shots ----------------
# key: (file, in_sec, speed, full_res)
SH = {
 'C3985': ('C3985', 0.3, 0.6, 0), 'C4010': ('C4010', 0.5, 0.6, 0), 'C3987': ('C3987', 0.3, 0.6, 0),
 'C4013': ('C4013', 0.3, 0.6, 1), 'C3978': ('C3978', 0.5, 0.6, 0), 'C4026': ('C4026', 0.0, 0.5, 1),
 'C4021': ('C4021', 0.0, 1.0, 1), 'C3991': ('C3991', 0.5, 0.7, 0), 'C4031': ('C4031', 0.3, 0.6, 0),
 'C4035': ('C4035', 0.3, 0.6, 1), 'C3973': ('C3973', 2.0, 0.7, 0), 'C4029': ('C4029', 0.3, 0.6, 0),
 'C4023': ('C4023', 0.5, 0.8, 1), 'C4028': ('C4028', 0.3, 0.8, 1), 'C4010b': ('C4010', 2.0, 0.8, 1),
 'C3985b': ('C3985', 1.5, 0.8, 1), 'C3991b': ('C3991', 3.0, 0.8, 1), 'C3995': ('C3995', 0.0, 0.8, 1),
 'C3973b': ('C3973', 5.0, 0.8, 1), 'C3971': ('C3971', 0.5, 0.8, 1), 'C4031b': ('C4031', 2.0, 0.8, 1),
 'C3970': ('C3970', 6.0, 0.7, 1),
}

if FMT == 'H':
    DUR = 30.0
    C = dict(DROP=(0.15, 1.15), TX1=(0.95, 1.55), TX2=(1.35, 1.95), TXOUT=(2.6, 3.0), IRIS=(3.0, 3.5),
             S2=(3.5, 5.5), SHRINK=(5.5, 6.4), DOORS=(6.4, 9.1), HERO_OPEN=9.5, ZOOM=(10.5, 11.5),
             COLL=(23.5, 26.0), END=26.0)
    COLS, ROWS = 4, 3
    CELLS = ['C3985', 'C4010', 'C3987', 'C4013', 'C3978', 'C4026', 'C4021', 'C3991', 'C4031', 'C4035', 'C3973', 'C4029']
    NUMS = [3, 8, 12, 5, 17, 1, 24, 10, 21, 14, 19, 7]
    LIGHTS, HERO = 5, 6
    MONT = [(11.5, 13.5, 'C4021', 'none'), (13.5, 14.5, 'C4023', 'cut'), (14.5, 15.5, 'C4028', 'cut'),
            (15.5, 17.5, 'C4010b', 'stripe'), (17.5, 18.5, 'C3985b', 'iris'), (18.5, 19.5, 'C3991b', 'cut'),
            (19.5, 20.5, 'C3995', 'shutter'), (20.5, 21.5, 'C3973b', 'cut'), (21.5, 22.5, 'C3971', 'stripe'),
            (22.5, 23.5, 'C4031b', 'cut')]
    LABELS = [(3.85, 5.3, 'TÂRGUL DE CRĂCIUN'), (11.9, 13.3, 'CĂSUȚA LUI MOȘ CRĂCIUN'), (15.8, 17.3, 'IZVAR FIERBINTE'),
              (17.8, 19.3, 'PATINOAR'), (21.7, 23.25, 'TRADIȚII ȘI BUCURIE')]
    TITLE = ['Magia sărbătorilor']; SUB = 'a ajuns în Chișinău'
    END_T = ['Sărbători fericite!']; END_S = ['Crăciun fericit și un An Nou îmbelșugat!']
    ORN = dict(x=W / 2, y=360, R=105)
    TITLE_Y = [650]; SUB_Y = 752; TSIZE = 104; SSIZE = 36
    TAG = dict(w=620, h=290, hole=200); END_TY = [640]; END_SY = [728]; ETS = 86; ESS = 34
    LABEL_POS = (96, H - 150); MARG, GAP = 150, 28
else:
    DUR = 20.0
    C = dict(DROP=(0.15, 1.15), TX1=(0.95, 1.55), TX2=(1.25, 1.85), TXOUT=(2.6, 3.0), IRIS=(3.0, 3.5),
             S2=(3.5, 5.0), SHRINK=(5.0, 5.9), DOORS=(5.9, 7.9), HERO_OPEN=8.3, ZOOM=(9.0, 10.0),
             COLL=None, END=16.0)
    COLS, ROWS = 3, 3
    CELLS = ['C3985', 'C4010', 'C3987', 'C4026', 'C4021', 'C4013', 'C4031', 'C3991', 'C4035']
    NUMS = [3, 8, 12, 1, 24, 5, 17, 10, 21]
    LIGHTS, HERO = 3, 4
    MONT = [(10.0, 11.5, 'C4021', 'none'), (11.5, 12.5, 'C4023', 'stripe'), (12.5, 13.5, 'C4010b', 'cut'),
            (13.5, 14.5, 'C3991b', 'iris'), (14.5, 15.0, 'C3995', 'cut'), (15.0, 16.0, 'C3971', 'shutter')]
    LABELS = [(3.85, 4.85, 'TÂRGUL DE CRĂCIUN'), (10.3, 11.35, 'CĂSUȚA LUI MOȘ CRĂCIUN'), (12.6, 13.4, 'IZVAR FIERBINTE'),
              (13.8, 14.45, 'PATINOAR')]
    TITLE = ['Magia', 'sărbătorilor']; SUB = 'a ajuns în Chișinău'
    END_T = ['Sărbători', 'fericite!']; END_S = ['Crăciun fericit și', 'un An Nou îmbelșugat!']
    ORN = dict(x=W / 2, y=690, R=135)
    TITLE_Y = [1100, 1230]; SUB_Y = 1352; TSIZE = 120; SSIZE = 38
    TAG = dict(w=720, h=340, hole=600); END_TY = [1100, 1225]; END_SY = [1345, 1399]; ETS = 112; ESS = 40
    LABEL_POS = (70, H - 380); MARG, GAP = 70, 22

TRH = 0.22  # half transition length

# ---------------- footage cache ----------------
def need_seconds():
    need = {}
    def add(k, s): need[k] = max(need.get(k, 0), s)
    add(CELLS[LIGHTS], C['ZOOM'][1] - C['IRIS'][0] + 0.2)
    for k in CELLS: add(k, C['ZOOM'][1] - C['DOORS'][0] + 0.2)
    add('C4021', MONT[0][1] - C['HERO_OPEN'] + 0.4)
    for a, b, k, _ in MONT[1:]: add(k, b - a + 0.6)
    if C['COLL']:
        for k in ('C3970', 'C4035', 'C4013'): add(k, C['COLL'][1] - C['COLL'][0] + 0.2)
    return need

def cache_path(k): return '%s/%s_%s.rgb' % (CACHE, k, 'F' if SH[k][3] else 'h')
def cache_size(k): return (1920, 1080) if SH[k][3] else (960, 540)

def extract_all():
    os.makedirs(CACHE, exist_ok=True)
    jobs = []
    for k, s in need_seconds().items():
        p = cache_path(k)
        if os.path.exists(p) and os.path.getsize(p) > 0: continue
        f, i0, sp, full = SH[k]
        n = int(math.ceil(s * FPS * sp)) + 3
        cw, ch = cache_size(k)
        vf = ('scale=%d:%d:flags=lanczos,format=yuv422p,eq=contrast=1.05:saturation=1.16,format=gbrp,'
              'colorbalance=rs=0.03:bs=-0.035:rm=0.02:bm=-0.02,format=rgb24' % (cw, ch))
        jobs.append(['ffmpeg', '-v', 'error', '-y', '-ss', str(i0), '-i', '%s/%s.MP4' % (SRC, f), '-frames:v', str(n),
                     '-vf', vf, '-f', 'rawvideo', p])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(subprocess.run, jobs))

_MM = {}
def mm(k):
    if k not in _MM:
        cw, ch = cache_size(k); p = cache_path(k)
        n = os.path.getsize(p) // (cw * ch * 3)
        _MM[k] = np.memmap(p, np.uint8, 'r', shape=(n, ch, cw, 3))
    return _MM[k]

def src_frame(k, tl):
    a = mm(k); n = a.shape[0]
    i = int(max(0.0, tl) * FPS * SH[k][2])
    if n > 1:
        per = 2 * (n - 1); i %= per
        if i >= n: i = per - i
    return a[min(i, n - 1)]

def clipimg(k, tl, w, h, zoom=1.0, focus=(0.5, 0.5)):
    w, h = max(1, int(round(w))), max(1, int(round(h)))
    arr = src_frame(k, tl); sh, sw = arr.shape[:2]
    a = w / h
    cw = min(sw, sh * a) / zoom; ch = cw / a
    x0 = clamp(focus[0] * sw - cw / 2, 0, sw - cw); y0 = clamp(focus[1] * sh - ch / 2, 0, sh - ch)
    im = Image.fromarray(np.asarray(arr))
    rs = Image.BILINEAR if w < cw else Image.BICUBIC
    return im.resize((w, h), rs, box=(x0, y0, x0 + cw, y0 + ch), reducing_gap=2.0 if w < cw else None)

# ---------------- drawing helpers ----------------
@functools.lru_cache(maxsize=64)
def font(path, size): return ImageFont.truetype(path, int(size))

@functools.lru_cache(maxsize=256)
def text_img(s, path, size, fill, track=0.0):
    f = font(path, size); asc, desc = f.getmetrics(); pad = int(size * 0.1)
    if track == 0:
        w = int(f.getlength(s)) + 2 * pad
        im = Image.new('RGBA', (w, asc + desc + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad, pad), s, font=f, fill=fill)
        return im
    xs, x = [], 0.0
    for ch in s: xs.append(x); x += f.getlength(ch) + track * size
    w = int(x - track * size) + 2 * pad
    im = Image.new('RGBA', (w, asc + desc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for ch, xx in zip(s, xs): d.text((xx + pad, pad), ch, font=f, fill=fill)
    return im

def trimmed(im):
    bb = im.getchannel('A').getbbox()
    return im.crop(bb) if bb else im

def paste(base, im, x, y, alpha=1.0):
    x, y = int(round(x)), int(round(y))
    if alpha <= 0.003: return
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(base.width, x + im.width), min(base.height, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    part = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    if part.mode != 'RGBA': part = part.convert('RGBA')
    if alpha < 0.997:
        a = part.getchannel('A').point(lambda v: int(v * alpha)); part.putalpha(a)
    base.alpha_composite(part, (x0, y0))

def reveal(base, timg, cx, cy, p, alpha=1.0):
    p = clamp(p)
    if p <= 0: return
    w, h = timg.size; off = int(round((1 - eout(p)) * h))
    if off >= h: return
    paste(base, timg.crop((0, 0, w, h - off)), cx - w / 2, cy - h / 2 + off, alpha)

@functools.lru_cache(maxsize=64)
def grad(w, h, c1, c2, mid=1.0, diag=0.0):
    x = np.linspace(0, 1, w)[None, :] + diag * np.linspace(1, 0, h)[:, None]
    x = np.clip(x / (mid * (1 + diag)), 0, 1)
    c1 = np.array(c1, float); c2 = np.array(c2, float)
    g = c1[None, None] * (1 - x[..., None]) + c2[None, None] * x[..., None]
    return Image.fromarray(g.astype(np.uint8), 'RGB')

@functools.lru_cache(maxsize=4)
def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.42) / (H * 0.75)) ** 2)
    d = np.clip(d, 0, 1)[..., None]
    c = np.array(AUB_L, np.float32) * (1 - d) + np.array(AUB, np.float32) * d
    return Image.fromarray(c.astype(np.uint8), 'RGB').convert('RGBA')

@functools.lru_cache(maxsize=64)
def rrect_mask(w, h, r, ss=2):
    m = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), int(r * ss), fill=255)
    return m.resize((w, h), Image.LANCZOS)

def rounded(im, r):
    w, h = im.size
    out = im.convert('RGBA')
    if r >= 1:
        m = rrect_mask(w, h, int(r), 2 if max(w, h) < 900 else 1)
        out.putalpha(m)
    return out

# ---------------- brand assets ----------------
@functools.lru_cache(maxsize=8)
def logo_img(cap):
    a = trimmed(text_img('AGRO', FX, int(cap * 1.37), WHITE, -0.012))
    a = a.resize((a.width, a.height))
    g = grad(a.width, a.height, MAG, TEAL, 0.62).convert('RGBA'); g.putalpha(a.getchannel('A'))
    ph = int(a.height * 0.43); pw = a.width
    ss = 4
    pill = Image.new('RGBA', (pw * ss, ph * ss), (0, 0, 0, 0))
    m = Image.new('L', (pw * ss, ph * ss), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw * ss - 1, ph * ss - 1), ph * ss // 2, fill=255)
    pg = grad(pw, ph, MAG, TEAL, 1.0).convert('RGBA'); pg.putalpha(m.resize((pw, ph), Image.LANCZOS))
    t = trimmed(text_img('TV MOLDOVA', FS, int(ph * 0.66), WHITE, 0.16))
    if t.width > pw * 0.86: t = t.resize((int(pw * 0.86), int(t.height * pw * 0.86 / t.width)), Image.LANCZOS)
    pg.alpha_composite(t, ((pw - t.width) // 2, (ph - t.height) // 2))
    gap = int(a.height * 0.10)
    out = Image.new('RGBA', (pw, a.height + gap + ph), (0, 0, 0, 0))
    out.alpha_composite(g, (0, 0)); out.alpha_composite(pg, (0, a.height + gap))
    return out

@functools.lru_cache(maxsize=4)
def ornament(R):
    ss = 4; S = int(R * ss)
    w, h = int(2.3 * R), int(2.75 * R)
    big = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    cx, cy = w * ss // 2, int((h - 1.12 * R) * ss)
    m = Image.new('L', big.size, 0); ImageDraw.Draw(m).ellipse((cx - S, cy - S, cx + S, cy + S), fill=255)
    g = grad(big.width, big.height, MAG, TEAL, 0.9, 0.8).convert('RGBA'); g.putalpha(m)
    big.alpha_composite(g)
    # band + dots
    band = Image.new('RGBA', big.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    for k, yy in enumerate((-0.18, 0.22)):
        bd.arc((cx - S * 1.02, cy + yy * S - S * 0.28, cx + S * 1.02, cy + yy * S + S * 0.28), 0, 180, fill=CREAM + (230,), width=int(S * 0.05))
    for k in range(7):
        ang = math.pi * (0.15 + 0.7 * k / 6); px = cx - math.cos(ang) * S * 0.88; py = cy + 0.02 * S + math.sin(ang) * S * 0.25
        r = S * 0.045; bd.ellipse((px - r, py - r, px + r, py + r), fill=CREAM + (235,))
    bm = Image.new('L', big.size, 0); bm.paste(band.getchannel('A'), (0, 0)); bm = Image.fromarray(np.minimum(np.asarray(bm), np.asarray(m)))
    band.putalpha(bm); big.alpha_composite(band)
    # highlight
    hl = Image.new('L', big.size, 0); ImageDraw.Draw(hl).ellipse((cx - S * 0.62, cy - S * 0.78, cx - S * 0.05, cy - S * 0.32), fill=110)
    hl = hl.filter(ImageFilter.GaussianBlur(S * 0.08)); hl = Image.fromarray(np.minimum(np.asarray(hl), np.asarray(m)))
    wl = Image.new('RGBA', big.size, WHITE + (0,)); wl.putalpha(hl); big.alpha_composite(wl)
    # cap + loop
    capw, caph = S * 0.46, S * 0.3
    d.rounded_rectangle((cx - capw / 2, cy - S - caph * 0.8, cx + capw / 2, cy - S + caph * 0.25), int(S * 0.06), fill=CREAM)
    for i in range(4):
        x = cx - capw / 2 + capw * (i + 0.5) / 4
        d.line((x, cy - S - caph * 0.7, x, cy - S + caph * 0.15), fill=(222, 210, 190), width=int(S * 0.02))
    lr = S * 0.12; ly = cy - S - caph * 0.8 - lr * 0.8
    d.ellipse((cx - lr, ly - lr, cx + lr, ly + lr), outline=CREAM, width=int(S * 0.035))
    img = big.resize((w, h), Image.LANCZOS)
    return img, (w / 2, (ly - lr) / ss), (w / 2, cy / ss)  # image, attach point, circle center

@functools.lru_cache(maxsize=4)
def gift_tag(tw, th):
    ss = 3; pad = 60
    W2, H2 = (tw + 2 * pad), (th + 2 * pad)
    m = Image.new('L', (W2 * ss, H2 * ss), 0); d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = pad * ss, pad * ss, (pad + tw) * ss, (pad + th) * ss
    c = int(th * 0.22) * ss; r = 18 * ss
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=255)
    d.polygon([(x0 - 2, y0 - 2), (x0 + c, y0 - 2), (x0 - 2, y0 + c)], fill=0)
    d.polygon([(x1 + 2, y0 - 2), (x1 - c, y0 - 2), (x1 + 2, y0 + c)], fill=0)
    hx, hy, hr = (pad + tw / 2) * ss, (pad + th * 0.14) * ss, 15 * ss
    d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=0)
    m = m.resize((W2, H2), Image.LANCZOS)
    tag = Image.new('RGBA', (W2, H2), CREAM + (255,)); tag.putalpha(m)
    dd = ImageDraw.Draw(tag)
    hx, hy, hr = pad + tw / 2, pad + th * 0.14, 15
    dd.ellipse((hx - hr - 5, hy - hr - 5, hx + hr + 5, hy + hr + 5), outline=(214, 199, 176), width=3)
    ins = 16
    dd.rounded_rectangle((pad + ins, pad + th * 0.30, pad + tw - ins, pad + th - ins), 10, outline=(226, 213, 192), width=2)
    lg = logo_img(int(th * 0.30))
    tag.alpha_composite(lg, (int(pad + (tw - lg.width) / 2), int(pad + th * 0.30 + (th * 0.70 - ins - lg.height) / 2)))
    sh = Image.new('RGBA', (W2, H2), (8, 3, 16, 0))
    sa = m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.55))
    sh.putalpha(sa)
    out = Image.new('RGBA', (W2, H2 + 20), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 18)); out.alpha_composite(tag, (0, 0))
    return out, (hx, hy)

# ---------------- snow ----------------
@functools.lru_cache(maxsize=1)
def snow_sprites():
    dots = []
    for s in (3, 4, 6, 8, 10):
        S = s * 4; im = Image.new('L', (S * 2, S * 2), 0); ImageDraw.Draw(im).ellipse((S / 2, S / 2, S * 1.5, S * 1.5), fill=255)
        im = im.filter(ImageFilter.GaussianBlur(S * 0.12)).resize((s * 2, s * 2), Image.LANCZOS)
        sp = Image.new('RGBA', im.size, WHITE + (0,)); sp.putalpha(im.point(lambda v: int(v * 0.85))); dots.append(sp)
    flakes = []
    for s in (16, 22, 30, 38):
        rots = []
        for r in range(12):
            S = s * 4; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); c = S / 2; L = S * 0.46; lw = max(4, int(S * 0.055))
            for k in range(6):
                a = math.radians(r * 5 + k * 60); ex, ey = c + math.cos(a) * L, c + math.sin(a) * L
                d.line((c, c, ex, ey), fill=255, width=lw)
                for fr, bl in ((0.55, 0.22), (0.78, 0.15)):
                    bx, by = c + math.cos(a) * L * fr, c + math.sin(a) * L * fr
                    for sgn in (-1, 1):
                        b = a + sgn * math.radians(45)
                        d.line((bx, by, bx + math.cos(b) * L * bl, by + math.sin(b) * L * bl), fill=255, width=lw)
            d.ellipse((c - lw * 1.4, c - lw * 1.4, c + lw * 1.4, c + lw * 1.4), fill=255)
            im = im.resize((s, s), Image.LANCZOS)
            sp = Image.new('RGBA', (s, s), WHITE + (0,)); sp.putalpha(im.point(lambda v: int(v * 0.8))); rots.append(sp)
        flakes.append(rots)
    return dots, flakes

@functools.lru_cache(maxsize=1)
def snow_parts():
    rng = np.random.default_rng(7); P = []
    nd, nf = (110, 22) if FMT == 'H' else (95, 20)
    for i in range(nd + nf):
        flake = i >= nd
        sz = rng.integers(0, 4 if flake else 5)
        v = (55 + sz * 22 + rng.random() * 30) * (1.25 if flake else 1.0)
        P.append(dict(f=flake, s=int(sz), x=rng.random() * W, y=rng.random() * (H + 80), v=v, a=8 + rng.random() * 26,
                      w=0.3 + rng.random() * 0.6, ph=rng.random() * 6.28, rs=(rng.random() - 0.5) * 1.2))
    return P

def draw_snow(base, t, amt=1.0):
    if amt <= 0: return
    dots, flakes = snow_sprites()
    for p in snow_parts():
        y = (p['y'] + t * p['v']) % (H + 80) - 40
        x = p['x'] + math.sin(t * p['w'] * 2 + p['ph']) * p['a']
        if p['f']:
            sp = flakes[p['s']][int((t * p['rs'] * 12 + p['ph'] * 5)) % 12]
        else:
            sp = dots[p['s']]
        paste(base, sp, x - sp.width / 2, y - sp.height / 2, amt)

# ---------------- label pill ----------------
def draw_label(base, t):
    for a, b, s in LABELS:
        if not (a <= t < b + 0.01): continue
        pin = eout(seg(t, a, a + 0.4)); pout = ein(seg(t, b - 0.28, b))
        txt = text_img(s, FS, 27, WHITE, 0.14); tx = trimmed(txt)
        ph = 60; pw = tx.width + 2 * 30 + 22
        cur = int(pw * pin * (1 - pout))
        if cur < 4: return
        x, y = LABEL_POS
        g = grad(pw, ph, MAG, TEAL, 1.0).convert('RGBA').crop((0, 0, cur, ph))
        g.putalpha(rrect_mask(cur, ph, min(ph // 2, cur // 2)))
        paste(base, g, x, y)
        # dot + text clipped to pill
        lay = Image.new('RGBA', (cur, ph), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((24, ph / 2 - 5, 34, ph / 2 + 5), fill=WHITE)
        tp = clamp((t - a - 0.12) / 0.35) * (1 - pout)
        off = int((1 - eout(tp)) * ph * 0.7)
        lay.alpha_composite(tx, (50, (ph - tx.height) // 2 + off)) if 50 + tx.width <= cur + 400 else None
        lay = lay.crop((0, 0, cur, ph))
        m = Image.fromarray(np.minimum(np.asarray(lay.getchannel('A')), np.asarray(rrect_mask(cur, ph, min(ph // 2, cur // 2)))))
        lay.putalpha(m); paste(base, lay, x, y)

# ---------------- scenes ----------------
def draw_ornament_at(base, cx, cy, R, ang, top=0, alpha=1.0):
    img, att, cen = ornament(R)
    rot = img.rotate(ang, Image.BICUBIC, center=att, expand=False)
    ax, ay = cx - cen[0], cy - cen[1]
    d = ImageDraw.Draw(base)
    d.line((cx, top, cx, cy - (cen[1] - att[1])), fill=CREAM + (int(170 * alpha),), width=2)
    paste(base, rot, ax, ay, alpha)

def scene_intro(base, t):
    o = ORN; R = o['R']
    p = seg(t, *C['DROP']); land = C['DROP'][1]
    cy = lerp(-R * 2.2, o['y'], eback(p, 1.2))
    sw = 7 * math.exp(-2.6 * max(0, t - land)) * math.sin(8 * max(0, t - land)) if t > land else 0
    ip = seg(t, *C['IRIS'])
    if ip <= 0:
        draw_ornament_at(base, o['x'], cy, R, sw)
    # titles
    out = seg(t, *C['TXOUT'])
    for i, (s, y) in enumerate(zip(TITLE, TITLE_Y)):
        ti = trimmed(text_img(s, FB, TSIZE, WHITE))
        pin = seg(t, C['TX1'][0] + i * 0.12, C['TX1'][1] + i * 0.12)
        reveal(base, ti, W / 2, y, pin * (1 - out) if out <= 0 else 1 - out)
    si = trimmed(text_img(SUB, FM, SSIZE, TEAL_L, 0.04))
    reveal(base, si, W / 2, SUB_Y, seg(t, *C['TX2']) if out <= 0 else 1 - out)

def iris_comp(base, t):
    """ornament circle expands to full frame with the lights clip inside"""
    ip = seg(t, *C['IRIS']); o = ORN; R = o['R']
    img, att, cen = ornament(R)
    cx, cy = o['x'], o['y']
    diag = math.hypot(max(cx, W - cx), max(cy, H - cy))
    r = lerp(R, diag + 20, eio(ip))
    full = clipimg(CELLS[LIGHTS], t - C['IRIS'][0], W, H, 1.0 + 0.04 * seg(t, C['IRIS'][0], C['SHRINK'][0])).convert('RGBA')
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    # fade from ornament artwork to footage inside circle
    if ip < 0.25:
        draw_ornament_at(base, cx, cy, R, 0, alpha=1.0)
    full.putalpha(m.point(lambda v: int(v * clamp(ip / 0.25))))
    base.alpha_composite(full)
    d = ImageDraw.Draw(base)
    if ip < 1:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=TEAL_L + (255,), width=10)
        d.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16), outline=CREAM + (160,), width=3)

def grid_geom():
    cw = (W - 2 * MARG - (COLS - 1) * GAP) / COLS; ch = cw * H / W
    gh = ROWS * ch + (ROWS - 1) * GAP
    y0 = (H - gh) / 2 + (20 if FMT == 'H' else 30)
    return [(MARG + (i % COLS) * (cw + GAP), y0 + (i // COLS) * (ch + GAP), cw, ch) for i in range(COLS * ROWS)]

@functools.lru_cache(maxsize=1)
def door_times():
    rng = np.random.default_rng(3)
    idx = [i for i in range(len(CELLS)) if i not in (LIGHTS, HERO)]
    rng.shuffle(idx)
    a, b = C['DOORS']; T = {}
    for j, i in enumerate(idx): T[i] = a + (b - a) * j / max(1, len(idx) - 1)
    T[HERO] = C['HERO_OPEN']; T[LIGHTS] = -99
    return T

@functools.lru_cache(maxsize=32)
def door_face(cw, ch, num):
    im = Image.new('RGBA', (cw, ch), CREAM + (255,)); d = ImageDraw.Draw(im)
    n = trimmed(text_img(str(num), FB, int(ch * 0.46), AUB))
    im.alpha_composite(n, ((cw - n.width) // 2, int(ch * 0.40 - n.height / 2)))
    bw, bh = int(cw * 0.22), max(4, int(ch * 0.025))
    g = grad(bw, bh, MAG, TEAL).convert('RGBA'); g.putalpha(rrect_mask(bw, bh, bh / 2))
    im.alpha_composite(g, ((cw - bw) // 2, int(ch * 0.70)))
    lab = trimmed(text_img('DECEMBRIE', FS, max(10, int(ch * 0.07)), (150, 130, 160), 0.2))
    im.alpha_composite(lab, ((cw - lab.width) // 2, int(ch * 0.79)))
    d.rounded_rectangle((5, 5, cw - 6, ch - 6), 12, outline=(232, 220, 202), width=2)
    return im

def window_at(t):
    G = grid_geom(); ident = (0.0, 0.0, float(W))
    def focus(i): x, y, w, h = G[i]; return (x, y, w)
    sp = seg(t, *C['SHRINK']); zp = seg(t, *C['ZOOM'])
    if t < C['ZOOM'][0]:
        A, B, e = focus(LIGHTS), ident, eio(sp)
    else:
        A, B, e = ident, focus(HERO), eio(zp)
    lw = math.exp(lerp(math.log(A[2]), math.log(B[2]), e))
    # keep the focus point moving consistently: interpolate the window centre
    ca = (A[0] + A[2] / 2, A[1] + A[2] * H / W / 2); cb = (B[0] + B[2] / 2, B[1] + B[2] * H / W / 2)
    k = (lw - A[2]) / (B[2] - A[2]) if abs(B[2] - A[2]) > 1e-6 else e
    cx = lerp(ca[0], cb[0], k); cy = lerp(ca[1], cb[1], k)
    return cx - lw / 2, cy - lw * H / W / 2, lw, (sp if t < C['ZOOM'][0] else 1 - zp)

def scene_grid(base, t):
    G = grid_geom(); T = door_times()
    wx, wy, ww, rr = window_at(t); s = W / ww
    radius = 18 * eio(rr)
    for i, (x, y, cw, ch) in enumerate(G):
        X, Y, CW, CH = (x - wx) * s, (y - wy) * s, cw * s, ch * s
        if X > W or Y > H or X + CW < 0 or Y + CH < 0: continue
        ot = T[i]
        k = CELLS[i]
        if t < ot:  # closed door
            ap = 0.0
        else:
            ap = eio(seg(t, ot, ot + 0.55))
        base_t = (t - C['IRIS'][0]) if i == LIGHTS else max(0.0, t - ot)
        if ap > 0 or i == LIGHTS:
            ci = clipimg(k, base_t, CW, CH)
            # vignette-ish darkening while door still mostly closed
            paste(base, rounded(ci, radius * 1.0), X, Y)
        if ap < 1 and i != LIGHTS:
            face = door_face(int(round(cw)), int(round(ch)), NUMS[i])
            if s != 1.0: face = face.resize((max(1, int(CW)), max(1, int(CH))), Image.BILINEAR)
            dw = int(face.width * math.cos(ap * math.pi / 2))
            if dw >= 2:
                f2 = face.resize((dw, face.height), Image.BILINEAR)
                if ap > 0:
                    sh = int(255 * 0.45 * math.sin(ap * math.pi / 2))
                    dark = Image.new('RGBA', f2.size, (20, 10, 30, sh)); f2 = f2.copy(); f2.alpha_composite(dark)
                paste(base, rounded(f2, min(radius, dw / 2)), X, Y)
    # heading
    hp = eio(seg(t, C['SHRINK'][1] - 0.2, C['SHRINK'][1] + 0.4)) * (1 - eio(seg(t, C['ZOOM'][0], C['ZOOM'][0] + 0.3)))
    if hp > 0:
        hd = trimmed(text_img('CALENDARUL SĂRBĂTORILOR', FS, 30 if FMT == 'H' else 34, TEAL_L, 0.22))
        reveal(base, hd, W / 2, G[0][1] - (58 if FMT == 'H' else 80), hp)

def shot_local(i, t):
    a, b, k, tr = MONT[i]
    if i == 0 and k == 'C4021': return t - C['HERO_OPEN']
    return t - (a - 0.25)

def shot_img(i, t):
    a, b, k, tr = MONT[i]
    z = 1.0 + 0.06 * seg(t, a - 0.25, b + 0.25)
    return clipimg(k, shot_local(i, t), W, H, z).convert('RGBA')

@functools.lru_cache(maxsize=4)
def dist_map(cx, cy):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.sqrt((x - cx) ** 2 + (y - cy) ** 2)

def transition(A, B, kind, p):
    a = np.asarray(A.convert('RGB')); b = np.asarray(B.convert('RGB'))
    if kind == 'stripe':
        k = 0.35; band = 320 if FMT == 'H' else 260
        e = lerp(-(band + H * k), W + 10, eio(p))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = xx - yy * k - e
        sw = 46
        sidx = (np.floor((xx * 0.6 + yy) / sw).astype(np.int32)) % 3
        cols = np.array([MAG, CREAM, TEAL], np.uint8)[sidx]
        out = np.where((u < 0)[..., None], b, np.where((u < band)[..., None], cols, a))
    elif kind == 'iris':
        cx, cy = (int(W * 0.5), int(H * 0.45))
        D = dist_map(cx, cy); r = eio(p) * (math.hypot(W, H) * 0.6 + 30)
        out = np.where((D < r)[..., None], b, a)
        ring = (D >= r) & (D < r + 16); ring2 = (D >= r + 16) & (D < r + 22)
        out = out.copy(); out[ring] = TEAL_L; out[ring2] = CREAM
    elif kind == 'shutter':
        n = 5; out = a.copy(); bw = W / n
        for i in range(n):
            pi = eio(seg(p, i * 0.09, i * 0.09 + 0.62)); yb = int(pi * H)
            x0, x1 = int(i * bw), int((i + 1) * bw)
            if yb > 0:
                out[:yb, x0:x1] = b[:yb, x0:x1]
                if yb < H: out[max(0, yb - 10):yb, x0:x1] = TEAL_L
    else:
        out = b
    return Image.fromarray(np.ascontiguousarray(out)).convert('RGBA')

def scene_montage(base, t):
    # find transition window
    for j in range(1, len(MONT)):
        sj, kind = MONT[j][0], MONT[j][3]
        if kind in ('stripe', 'iris', 'shutter') and abs(t - sj) < TRH:
            p = (t - (sj - TRH)) / (2 * TRH)
            base.alpha_composite(transition(shot_img(j - 1, t), shot_img(j, t), kind, p)); return
    for i, (a, b, k, tr) in enumerate(MONT):
        if a <= t < b or (i == len(MONT) - 1 and t >= a):
            base.alpha_composite(shot_img(i, t)); return

def scene_collage(base, t):
    c0, c1 = C['COLL']; keys = ['C3970', 'C4035', 'C4013']; foc = [(0.55, 0.5), (0.5, 0.5), (0.5, 0.55)]
    m, g = 80, 30; sw = (W - 2 * m - 2 * g) / 3; sh = H - 2 * m
    for i, k in enumerate(keys):
        d = 1 if i % 2 == 0 else -1
        pin = eout(seg(t, c0 + i * 0.1, c0 + i * 0.1 + 0.6)); pout = ein(seg(t, c1 - 0.5 + i * 0.06, c1 - 0.5 + i * 0.06 + 0.42))
        y = m + d * H * (1 - pin) - d * H * pout
        ci = clipimg(k, t - c0, sw, sh, 1.0 + 0.05 * seg(t, c0, c1), foc[i])
        paste(base, rounded(ci, 24), m + i * (sw + g), y)

def scene_end(base, t):
    tau = t - C['END']
    # decor ornaments
    dec = [(0.17, 0.30, 62, 0.0), (0.84, 0.22, 52, 0.12), (0.07, 0.14, 40, 0.22)] if FMT == 'H' else \
          [(0.16, 0.20, 64, 0.0), (0.85, 0.15, 52, 0.12), (0.10, 0.62, 40, 0.25), (0.90, 0.70, 46, 0.18)]
    for fx, fy, R, dl in dec:
        p = seg(tau, dl, dl + 0.8); cy = lerp(-R * 3, fy * H, eback(p, 1.1))
        sw = 6 * math.exp(-1.6 * max(0, tau - dl)) * math.sin(5 * max(0, tau - dl) + dl * 9) + 1.5 * math.sin(t * 1.3 + fx * 9)
        draw_ornament_at(base, fx * W, cy, R, sw)
    # gift tag
    tg = TAG; tag, (hx, hy) = gift_tag(tg['w'], tg['h'])
    p = seg(tau, 0.1, 0.85); holey = lerp(-tg['h'] - 80, tg['hole'], eback(p, 1.0))
    land = max(0.0, tau - 0.85)
    ang = (5.5 * math.exp(-2.2 * land) * math.sin(6.5 * land)) if tau > 0.85 else 0.0
    ang += 0.8 * math.sin(t * 1.1)
    rot = tag.rotate(ang, Image.BICUBIC, center=(hx, hy))
    d = ImageDraw.Draw(base); d.line((W / 2, 0, W / 2, holey), fill=CREAM + (190,), width=3)
    paste(base, rot, W / 2 - hx, holey - hy)
    for i, (s, y) in enumerate(zip(END_T, END_TY)):
        reveal(base, trimmed(text_img(s, FB, ETS, WHITE)), W / 2, y, seg(tau, 0.75 + i * 0.12, 1.25 + i * 0.12))
    for i, (s, y) in enumerate(zip(END_S, END_SY)):
        reveal(base, trimmed(text_img(s, FM, ESS, TEAL_L, 0.02)), W / 2, y, seg(tau, 1.05 + i * 0.1, 1.55 + i * 0.1))

def render(t):
    base = background().copy()
    if t < C['IRIS'][0]:
        scene_intro(base, t)
    elif t < C['S2'][0]:
        iris_comp(base, t); scene_intro(base, t) if t < C['TXOUT'][1] else None
    elif t < C['SHRINK'][0]:
        z = 1.0 + 0.04 * seg(t, C['IRIS'][0], C['SHRINK'][0])
        base.alpha_composite(clipimg(CELLS[LIGHTS], t - C['IRIS'][0], W, H, z).convert('RGBA'))
    elif t < C['ZOOM'][1]:
        scene_grid(base, t)
    elif t < (C['COLL'][0] if C['COLL'] else C['END']):
        scene_montage(base, t)
    elif C['COLL'] and t < C['END']:
        scene_collage(base, t)
    else:
        scene_end(base, t)
    draw_label(base, t)
    draw_snow(base, t, clamp(t / 1.0))
    if t > DUR - 0.12: pass
    return base.convert('RGB')

def render_frame(n): return render(n / FPS).tobytes()

# ---------------- audio ----------------
SR = 48000
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env_t(n): return np.arange(n) / SR

def glock(f, dur=1.6, vel=1.0):
    t = env_t(int(SR * dur)); a = np.minimum(1, t / 0.0015)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + 0.32 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9) \
        + 0.1 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)
    return s * a * vel

def bass(f, dur=0.9):
    t = env_t(int(SR * dur)); a = np.minimum(1, t / 0.006)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.5) * a

def pad(freqs, dur):
    t = env_t(int(SR * dur)); s = np.zeros_like(t)
    for f in freqs:
        for dt in (-0.0025, 0, 0.0025):
            ff = f * (1 + dt)
            s += np.sin(2 * np.pi * ff * t) + 0.22 * np.sin(4 * np.pi * ff * t) + 0.08 * np.sin(6 * np.pi * ff * t)
    env = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.35)
    return s * env / (len(freqs) * 3)

def kick():
    t = env_t(int(SR * 0.35)); f = 48 + 70 * np.exp(-t * 32); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 10)

def jingle(rng, vel=1.0):
    n = int(SR * 0.09); t = env_t(n); s = np.zeros(n)
    for f in rng.uniform(5200, 11000, 6): s += np.sin(2 * np.pi * f * t + rng.random() * 6)
    nz = np.diff(rng.standard_normal(n + 1))
    return (s * 0.12 + nz * 0.25) * np.exp(-t * 55) * vel

def whoosh(rng, dur=0.5):
    n = int(SR * dur); t = env_t(n); x = rng.standard_normal(n)
    out = np.zeros(n); y = 0.0
    fc = 300 + 3500 * np.sin(np.pi * t / dur) ** 2
    al = 1 - np.exp(-2 * np.pi * fc / SR)
    for i in range(n): y += al[i] * (x[i] - y); out[i] = y
    return out * np.sin(np.pi * t / dur) ** 1.5 * 0.9

def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g

def reverb(x, sec=1.8, mix=0.25):
    rng = np.random.default_rng(1); n = int(SR * sec); t = env_t(n)
    ir = rng.standard_normal(n) * np.exp(-t * 3.2); ir[0] = 0
    L = len(x) + n; N = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    y *= np.std(x) / (np.std(y) + 1e-9)
    return x + mix * y

def make_audio(path):
    rng = np.random.default_rng(11)
    n = int(SR * (DUR + 1.0)); mus = np.zeros(n); sfx = np.zeros(n)
    BEAT = 0.5; BAR = 2.0
    CH = {'C': ([48], [60, 64, 67]), 'Am': ([45], [57, 60, 64]), 'F': ([41], [57, 60, 65]), 'G': ([43], [55, 59, 62])}
    prog = ['C', 'Am', 'F', 'G']
    MEL = {'C': [76, 79, 84, 79, 76, None, 74, 76], 'Am': [72, 76, 81, 76, 72, None, 71, 72],
           'F': [69, 72, 77, 72, 69, None, 67, 69], 'G': [71, 74, 79, 74, 71, None, 74, 77]}
    END = C['END']; GRID = 6.0
    nb = int(math.ceil(END / BAR))
    for b in range(nb):
        t0 = b * BAR
        if t0 >= END: break
        c = prog[b % 4]; bs, pd = CH[c]
        add(mus, pad([mtof(m) for m in pd], min(BAR, END - t0) + 0.3), t0, 0.22)
        if t0 >= 2.0:
            add(mus, bass(mtof(bs[0])), t0, 0.5); add(mus, bass(mtof(bs[0])), t0 + 1.0, 0.38)
        for k, m in enumerate(MEL[c]):
            tt = t0 + k * 0.25
            if m is None or tt >= END: continue
            if t0 < 2.0 and k % 4: continue
            if t0 < GRID and k % 2: continue
            add(mus, glock(mtof(m)), tt, 0.22 if t0 >= GRID else 0.18)
        if t0 >= GRID:
            for q in range(4):
                add(mus, kick(), t0 + q * BEAT, 0.55)
            for q in range(16):
                add(mus, jingle(rng, 1.0 if q % 2 == 0 else 0.55), t0 + q * 0.125, 0.5)
    # ending: F G C + arpeggio
    seq = [('F', 0.0, 1.0), ('G', 1.0, 1.0), ('C', 2.0, DUR - END - 2.0 + 0.6)]
    for c, o, L in seq:
        bs, pd = CH[c]
        add(mus, pad([mtof(m) for m in pd] + [mtof(pd[0] + 12)], L + 0.4), END + o, 0.26)
        add(mus, bass(mtof(bs[0]), 1.6), END + o, 0.5)
    for k, m in enumerate([72, 76, 79, 84, 88, 91, 96]):
        add(mus, glock(mtof(m), 2.2), END + 0.45 + k * 0.07, 0.2)
    add(mus, glock(mtof(84), 2.5), END + 2.0, 0.22); add(mus, glock(mtof(91), 2.5), END + 2.0, 0.14)
    # sfx
    add(sfx, glock(mtof(91), 2.0), C['DROP'][0] + 0.62, 0.25); add(sfx, glock(mtof(96), 2.0), C['DROP'][0] + 0.64, 0.12)
    ws = [C['IRIS'][0] - 0.1, C['SHRINK'][0] - 0.1, C['ZOOM'][0] - 0.05, END - 0.25]
    ws += [a - 0.25 for a, b, k, tr in MONT if tr in ('stripe', 'iris', 'shutter')]
    if C['COLL']: ws += [C['COLL'][0] - 0.2, C['COLL'][1] - 0.55]
    for w in ws: add(sfx, whoosh(rng), w, 0.16)
    pent = [79, 81, 84, 86, 88, 91]
    for i, tt in door_times().items():
        if tt > 0: add(sfx, glock(mtof(pent[i % len(pent)])), tt + 0.05, 0.12)
    mix = reverb(mus, 1.8, 0.28) + reverb(sfx, 1.2, 0.2)
    t = env_t(n); fade = np.clip((DUR - t) / 0.6, 0, 1); mix *= fade
    mix = mix[:int(SR * DUR)]
    mix /= np.max(np.abs(mix)) + 1e-9; mix *= 0.8
    st = np.stack([mix, mix], 1)
    import wave
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

# ---------------- main ----------------
if __name__ == '__main__':
    from multiprocessing import Pool
    extract_all()
    tag = 'ORIZONTAL_16x9' if FMT == 'H' else 'VERTICAL_9x16'
    os.makedirs(OUT, exist_ok=True)
    nw = int(os.environ.get('PROMO_WORKERS', '12'))
    if SHEET:
        ts = [0.6, 1.3, 2.2, 3.2, 4.4, 5.9, 7.2, 8.6, 9.9, 10.9, 12.5, 15.5, 17.4, 19.5, 22.0, C['END'] - 1.2, C['END'] + 0.6, DUR - 0.2]
        with Pool(nw) as pool: ims = pool.map(render, ts)
        tw = 480 if FMT == 'H' else 270; th = int(tw * H / W); cols = 6
        sheet = Image.new('RGB', (cols * tw, ((len(ims) + cols - 1) // cols) * th))
        for i, im in enumerate(ims):
            t = im.resize((tw, th), Image.LANCZOS); ImageDraw.Draw(t).text((6, 4), '%.1f' % ts[i], fill='yellow')
            sheet.paste(t, ((i % cols) * tw, (i // cols) * th))
        sheet.save('%s/AGROTV_IARNA_%s_sheet.jpg' % (OUT, tag), quality=88)
        sys.exit(0)
    wav = ROOT + '/04_AUDIO/promo_%s.wav' % FMT
    os.makedirs(ROOT + '/04_AUDIO', exist_ok=True)
    make_audio(wav)
    out = '%s/AGROTV_IARNA_%s.mp4' % (OUT, tag)
    lufs = '-23' if FMT == 'H' else '-14'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                           '-i', '-', '-i', wav, '-af', 'loudnorm=I=%s:TP=-1.5:LRA=11' % lufs, '-ar', '48000',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k',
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
