# Holds: what both drawn styles share when they move: a see-through layer to draw a piece on, shimmer (three versions of the same drawing), the 12-a-second clock.
# Needs: ink.py, ffmpeg. Pieces are drawn at 4K and kept at 1080p.
# Gives: Layer to draw a piece on, over() to put it on a frame, pop / wipe / step for its timing; shoot() writes a full-frame scene;
#        shoot_over() lays drawings over (and behind) a person in footage; shoot_clear() writes them alone, see-through, for an editor.
import subprocess, sys; from ink import *
BOILS = 3
HD = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]; TO_HD = "scale=out_color_matrix=bt709:out_range=tv"      # without these an editor shows the colours a little wrong

class Layer(Page):
    """nothing behind it; the shapes stay the same in every version, only the edge and the grain shift a little"""
    bank = {}
    def __init__(s, v=0, rough=1.0, seed=5):
        key = (v, seed)
        if key not in Layer.bank:
            base = Page("#000000", 1, seed)
            if v:
                o = Page("#000000", 1, seed + 100 * v); mix = lambda a, b, k: Page._unit(a * (1 - k) + b * k)
                base.dx, base.dy = base.dx + .38 * o.dx, base.dy + .38 * o.dy; base.mid = mix(base.mid, o.mid, .45); base.fine = mix(base.fine, o.fine, .6)
            base.C = None; Layer.bank[key] = base
        b = Layer.bank[key]; s.__dict__.update({k: x for k, x in b.__dict__.items() if k != "C"}); s.rough = rough; s.r = np.random.default_rng(seed)
        s.C = np.zeros((s.h, s.w, 3), np.float32); s.A = np.zeros((s.h, s.w), np.float32)
    def paint(s, m, color, grain=0.05, rough=1.0, inside=None, alpha=1.0):
        a, b = s._soften(m, rough); a = a * alpha * (inside[b] if inside is not None else 1); s.A[b] = s.A[b] * (1 - a) + a; return super().paint(m, color, grain, rough, inside, alpha)
    def cut(s):
        on = s.A > .004; ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0)); y0, y1, x0, x1 = ys[0] // 2 * 2, min(ys[-1] // 2 * 2 + 2, s.h), xs[0] // 2 * 2, min(xs[-1] // 2 * 2 + 2, s.w)
        im = np.dstack([s.C, s.A])[y0:y1, x0:x1]; return cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (x0 / 2, y0 / 2)

def over(frame, piece, scale=1.0, turn=0.0, shift=(0, 0), about=None, reveal=None, tall=1.0):
    """put a piece on the frame; about is the point that stays put; tall stands a flat card up from its foot"""
    im, (x, y) = piece; h, w = im.shape[:2]; a = np.array(about if about is not None else (x + w / 2, y + h / 2), float)
    if reveal is not None: im = im * reveal(x, y, w, h)[..., None]
    q = math.radians(turn); R = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]) @ np.diag([scale, scale * tall]); t = a + shift - R @ a + R @ [x, y]; M = np.column_stack([R, t])
    c = np.array([[0, 0], [w, 0], [0, h], [w, h]]) @ R.T + t; x0, y0 = np.maximum(np.floor(c.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(c.max(0)).astype(int) + 1, (W, H))
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] -= (x0, y0); p = cv2.warpAffine(im, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if scale < .6 else cv2.INTER_LINEAR); frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - p[..., 3:]) + p[..., :frame.shape[2]]

def wipe(t, soft=26):
    """left to right, as a hand writes"""
    return lambda x, y, w, h: np.repeat(np.clip((t * (w + 2 * soft) - soft - np.arange(w)) / soft + .5, 0, 1)[None], h, 0).astype(np.float32)
POP = [.86, .97, 1.05, 1.03, 1.01, 1.0]                        # how big a piece is on its first six drawings: about 5 % over, then still
def pop(d, at): k = d - at; return None if k < 0 else POP[min(k, 5)]
def step(d, at, n): return min(max((d - at) / n, 0), 1)
def ease(x): return 1 - (1 - x) ** 3

def shoot(name, draw, seconds=5, fps=25, rate=12):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-vf", TO_HD, "-pix_fmt", "yuv420p", *HD, "-movflags", "+faststart", name + ".mp4"], stdin=subprocess.PIPE); last = -1
    for f in range(round(seconds * fps)):
        d = int(f * rate / fps + 1e-6)
        if d != last: im = (np.clip(draw(d), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8); last = d; print(f"{d + 1}/{round(seconds * rate)}", flush=True)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); cv2.imwrite(name + "_last.png", im)

def clear(): return np.zeros((H, W, 4), np.float32)             # an empty see-through frame: over() works on it as on a full one
def _held(draw, rate, fps):                                     # the drawings change `rate` times a second, whatever the footage does
    kept = {}
    def at(f):
        d = int(f * rate / fps + 1e-6)
        if d not in kept: kept.clear(); kept[d] = np.clip(draw(d), 0, 1)
        return kept[d]
    return at
def shoot_over(name, clip, draw, seconds, start=0.0, behind=None, masks=None, zoom=None, about=(960, 400), fps=25, rate=12):
    """draw(d) gives a see-through frame that goes over the footage; behind(d) one that goes behind the person, who is in masks (one 0 to 255
    picture per frame, 1920 x 1080). zoom(f) scales the footage and the person, never under 1, or an edge shows. The sound is the clip's own."""
    raw = ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}"]; cut = ["-ss", str(start), "-t", str(seconds), "-i", str(clip)]; n = W * H * 3
    src = subprocess.Popen(["ffmpeg", "-v", "error", *cut, "-vf", f"scale={W}:{H}:in_color_matrix=bt709,fps={fps}", "-frames:v", str(round(seconds * fps)), *raw, "-"], stdout=subprocess.PIPE)
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *raw, "-r", str(fps), "-i", "-", *cut, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "14", "-vf", TO_HD, "-pix_fmt", "yuv420p", *HD, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", name + ".mp4"], stdin=subprocess.PIPE)
    front, back, total = _held(draw, rate, fps), behind and _held(behind, rate, fps), round(seconds * fps)
    for f in range(total):
        b = src.stdout.read(n)
        if len(b) < n: break
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3)[..., ::-1].astype(np.float32) / 255; z = zoom(f) if zoom else 1; M = np.float32([[z, 0, about[0] * (1 - z)], [0, z, about[1] * (1 - z)]])
        if z < 1: raise SystemExit("zoom under 1 would show an edge of the footage")
        if z > 1: im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if back:
            m = masks[f].astype(np.float32) / 255; m = (cv2.warpAffine(m, M, (W, H)) if z > 1 else m)[..., None]; q = back(f); im = im * m + (im * (1 - q[..., 3:]) + q[..., :3]) * (1 - m)
        q = front(f); im = im * (1 - q[..., 3:]) + q[..., :3]; out.stdin.write((np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8).tobytes()); print(f"{f + 1}/{total}", flush=True)
    out.stdin.close(); out.wait(); src.stdout.close(); src.wait()
def shoot_clear(name, draw, seconds, fps=25, rate=12):
    """the drawings alone as ProRes 4444 with transparency, to lay over the cut in Premiere or After Effects"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-vf", TO_HD, "-pix_fmt", "yuva444p10le", *HD, "-vendor", "apl0", name + ".mov"], stdin=subprocess.PIPE); at = _held(draw, rate, fps)
    for f in range(round(seconds * fps)):
        q = at(f); a = q[..., 3:]; p.stdin.write((np.dstack([np.where(a > 1e-4, q[..., :3] / np.maximum(a, 1e-4), 0), a]).clip(0, 1) * 255 + .5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
def follow(clip, start, seconds, box, fps=25, rate=12):
    """where a patch of the footage (x, y, w, h at the start: a forehead, never a mouth) has moved to, one (dx, dy) per drawing, so a hat can sit on a head"""
    n = W * H; p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(seconds), "-i", str(clip), "-vf", f"scale={W}:{H},fps={fps},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); x, y, w, h = box; at = np.array([x, y], float); out = []; patch = None
    while len(b := p.stdout.read(n)) == n:
        g = np.frombuffer(b, np.uint8).reshape(H, W)
        if patch is None: patch = first = g[y:y + h, x:x + w].copy()
        x0, y0 = np.maximum(at.astype(int) - 45, 0); near = g[y0:y0 + h + 90, x0:x0 + w + 90]; q = cv2.matchTemplate(near, patch, cv2.TM_CCOEFF_NORMED) + .5 * cv2.matchTemplate(near, first, cv2.TM_CCOEFF_NORMED)
        at = np.array(cv2.minMaxLoc(q)[3]) + (x0, y0); patch = g[at[1]:at[1] + h, at[0]:at[0] + w].copy(); out.append(at - (x, y))
    a = np.array(out, float); k = np.ones(3) / 3; a = np.column_stack([np.convolve(np.pad(a[:, i], 1, mode="edge"), k, "valid") for i in (0, 1)])
    return [a[min(round((d + .5) * fps / rate), len(a) - 1)] for d in range(round(seconds * rate) + 1)]
