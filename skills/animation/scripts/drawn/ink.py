# Holds: the drawing tools both styles share: rough-edged flat shapes, short strokes, text, grain inside a colour, stippled shade.
# Needs: numpy, OpenCV, Pillow. Points are in 1920 x 1080; everything is drawn at 4K.
# Gives: a Page to draw on; the styles' own looks are in example_scribbly.py and example_storybook.py. Same seed, same picture.
import cv2, math, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
S, W, H = 2, 1920, 1080
FONTS = Path(__file__).parent / "fonts"
def sans():
    """the computer's own Arial: the scribbly style's plain letters, which handwriting.py's strokes are fitted to"""
    for f in ("C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"):
        if Path(f).exists(): return f
    raise SystemExit("Arial not found: give a plain sans font file instead")

def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
def spline(p, closed=True, n=14):
    p = np.array(p, float); k = len(p); out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = (p[(i + j) % k] if closed else p[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False): out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [p[-1]])
def oval(x, y, rx, ry, turn=0, n=60):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); q = math.radians(turn); u, v = rx * np.cos(a), ry * np.sin(a)
    return np.column_stack([x + u * math.cos(q) - v * math.sin(q), y + u * math.sin(q) + v * math.cos(q)])
def box(x, y, w, h, r=0, turn=0):
    if r: c = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]; p = np.array([(cx + r * math.cos(math.radians(a + d)), cy + r * math.sin(math.radians(a + d))) for cx, cy, a in c for d in range(0, 91, 15)])
    else: p = np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)
    return spin(p, turn, (x + w / 2, y + h / 2))
def spin(p, deg, about):
    q = math.radians(deg); p = np.asarray(p, float) - about; return p @ np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]]) + about


class Page:
    def __init__(s, ground, rough=1.0, seed=3):
        s.r = np.random.default_rng(seed); s.h, s.w = H * S, W * S; s.rough = rough; s.C = np.ones((s.h, s.w, 3), np.float32) * rgb(ground)
        n = lambda sig: s._unit(cv2.GaussianBlur(s.r.normal(0, 1, (s.h, s.w)).astype(np.float32), (0, 0), sig)); s.fine, s.mid, s.wide = n(0.95), n(2.3), n(16)
        s.dx, s.dy = n(9), n(9.5); s.dot = s._rank(n(1.25))
    @staticmethod
    def _unit(a): return (a - a.mean()) / a.std()
    @staticmethod
    def _rank(a): q = np.quantile(a[::7, ::7], np.linspace(0, 1, 257)); return np.interp(a, q, np.linspace(0, 1, 257)).astype(np.float32)
    def _soften(s, m, rough):
        """a crayon's edge: the outline wanders a little and crumbles"""
        rough *= s.rough; ys, xs = np.nonzero(m); 
        if not len(ys): return m.astype(np.float32), (slice(0, 1), slice(0, 1))
        p = 24; y0, y1, x0, x1 = max(ys.min() - p, 0), min(ys.max() + p, s.h), max(xs.min() - p, 0), min(xs.max() + p, s.w); b = (slice(y0, y1), slice(x0, x1)); gy, gx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
        a = cv2.remap(m[b].astype(np.float32) / 255, gx + s.dx[b] * 1.0 * rough, gy + s.dy[b] * 1.0 * rough, cv2.INTER_LINEAR); a = cv2.GaussianBlur(a, (0, 0), 2.0) + (s.mid[b] * 0.13 + s.fine[b] * 0.05) * rough * (0.2 + 4 * np.minimum(a, 1 - a).clip(0, 0.2))
        e = cv2.GaussianBlur(m[b].astype(np.float32) / 255, (0, 0), 3.2); a = np.where((e < 0.03), 0, np.where(e > 0.97, 1, a)); return np.clip((a - 0.5) * 4.5 + 0.5, 0, 1), b
    def mask(s, *polys):
        m = np.zeros((s.h, s.w), np.uint8)
        for p in polys: cv2.fillPoly(m, [np.round(np.asarray(p) * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return m
    def paint(s, m, color, grain=0.05, rough=1.0, inside=None, alpha=1.0):
        a, b = s._soften(m, rough); a = a * alpha
        if inside is not None: a = a * inside[b]
        c = rgb(color); g = (0.95 * s.fine[b] + 0.25 * s.mid[b]) * grain; s.C[b] = s.C[b] * (1 - a[..., None]) + np.clip(c + g[..., None] * (0.35 + 0.65 * c), 0, 1) * a[..., None]; return s
    def fill(s, pts, color, **k): return s.paint(s.mask(pts), color, **k)
    def full(s, pts, rough=1.0):
        a, b = s._soften(s.mask(pts), rough); f = np.zeros((s.h, s.w), np.float32); f[b] = a; return f
    def line(s, pts, width=6, color="#111111", curve=True, grain=0.02, rough=0.8, inside=None, taper=0.25, closed=False):
        p = spline(pts, closed, 18) if curve else np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(int(d[-1] * 1.2), 2); t = np.linspace(0, d[-1], n); x, y = np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]); m = np.zeros((s.h, s.w), np.uint8)
        wob = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 9), s.r.uniform(0.86, 1.12, 9))
        for i in range(n):
            end = min(i, n - 1 - i) / n; w = width * wob[i] * (1 if closed else (1 - taper) + taper * min(end * 9, 1)); cv2.circle(m, (int(x[i] * S * 16), int(y[i] * S * 16)), int(w * S * 8), 255, -1, cv2.LINE_AA, 4)
        return s.paint(m, color, grain, rough, inside)
    def text(s, words, x, y, size, font, color="#111111", turn=0, bold=0.0, rough=0.9, grain=0.02, anchor="mm", inside=None, gap=0):
        f = ImageFont.truetype(font, int(size * S)); im = Image.new("L", (s.w, s.h), 0); d = ImageDraw.Draw(im); 
        if gap:
            total = sum(f.getlength(c) + gap * S for c in words) - gap * S; cx = x * S - total / 2
            for c in words: d.text((cx, y * S), c, 255, f, "lm", stroke_width=int(round(bold * S))); cx += f.getlength(c) + gap * S
        else: d.text((x * S, y * S), words, 255, f, anchor, stroke_width=int(round(bold * S)))
        if turn: im = im.rotate(-turn, Image.BICUBIC, center=(x * S, y * S))
        return s.paint(np.asarray(im), color, grain, rough, inside)
    def stipple(s, shade, color, inside):
        """dots that thin out: shade is how dense they are, 0 to 1, over the whole page"""
        a = np.clip((shade - s.dot) * 9 + 0.5, 0, 1) * inside * (shade > 0.004); s.C[:] = s.C * (1 - a[..., None]) + rgb(color) * a[..., None]; return s
    def towards(s, a, b, power=1.5):
        """a ramp over the page: 1 at point a, 0 from point b on"""
        yy, xx = np.ogrid[0:s.h, 0:s.w]; a, b = np.array(a, float) * S, np.array(b, float) * S; d = b - a; t = ((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / (d @ d); return np.clip(1 - t, 0, 1).astype(np.float32) ** power
    def save(s, name):
        im = (np.clip(s.C, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8); cv2.imwrite(name + "_4k.png", im); cv2.imwrite(name + ".png", cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA))
