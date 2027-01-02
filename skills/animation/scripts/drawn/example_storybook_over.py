# Worked example of three storybook pieces over a person (references/drawn-storybook.md). Run with the cut-out venv's Python:
#   example_storybook_over.py loop  <folder>/r01_name <clip> <start second>               two phrases on paper strips, joined by two arrows; the ring turns half way
#   example_storybook_over.py marks <folder>/r01_name <clip> <start second> <masks.npz>   question marks burst out from behind the head while the picture punches in
#   example_storybook_over.py cards <folder>/r01_name <clip> <start second>               three old picture cards are dealt, one per phrase, then all turn over to a question mark
# masks.npz holds m: one 0 to 255 picture of the person per frame, 1920 x 1080, from the start second on (the object-separation skill), solid inside: a hole lets a mark show on the face. Both also write the drawings alone (.mov).
import sys; from moving import *
from concurrent.futures import ProcessPoolExecutor
KIND, OUT, CLIP, START = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); F, FB = str(FONTS / "Almendra-Regular.ttf"), str(FONTS / "Almendra-Bold.ttf")
DARK, CREAM, OCH, RED, EDGE, TEAL = "#3B2233", "#F2E8C9", "#E0A03C", "#EE6A4A", "#B9A877", "#1F6F73"
C = np.array([930., 838.]); RX, RY = 452, 128                                                            # the ring: its middle, under the chin, and its size
def strip(x0, x1, paper, shade, seed):
    def d(p):
        r = np.random.default_rng(seed); n = 9; top = [(x, -58 + r.uniform(-5, 5)) for x in np.linspace(x0, x1, n)]; low = [(x, 58 + r.uniform(-5, 5)) for x in np.linspace(x1, x0, n)]
        q = np.array(top + [(x1 + 9, 0)] + low + [(x0 - 9, 0)]) + C; p.fill(q, paper, grain=.07, rough=1.1); i = p.full(q)
        p.stipple(p.towards(C + (x0, 0), C + (x0 + 120, 0), 1.3) * .55, shade, i); p.stipple(p.towards(C + (0, 62), C + (0, 8), 1.4) * .4, shade, i)
    return d
def line(words, size, gap=.3):
    """where each word's middle goes on a strip, and half the strip's width"""
    f = ImageFont.truetype(FB, size * S); ws = [f.getlength(w) / S for w in words]; g = size * gap; full = sum(ws) + g * (len(ws) - 1); x = -full / 2; out = []
    for w in ws: out.append(x + w / 2); x += w + g
    return out, full / 2 + 44
def word(w, x, size, color, font=FB): return lambda p: p.text(w, C[0] + x, C[1] - 2, size, font, color, 0, .6, rough=.8)
def arrow(turn, share=1.0):
    """one side of the ring, from just under the upper strip round to the lower one, ending in a pointing hand; drawn afresh at each turn"""
    def d(p):
        at = lambda a: C + (RX * math.sin(math.radians(a)), -RY * math.cos(math.radians(a)))
        for side in (0, 180):
            a0 = 62 + turn + side; e = a0 + 44 * share; p.line([at(a) for a in np.linspace(a0, e, 9)], 30, CREAM, taper=0); p.line([at(a) for a in np.linspace(a0, e, 9)], 14, DARK, taper=.2)
            if share == 1:
                u = at(e + 2) - at(e - 2); u = u / np.linalg.norm(u); v = np.array([-u[1], u[0]]); g = lambda a, b: at(e) + (u * a + v * b) * 1.4
                hand = [g(-10, -20), g(16, -24), g(28, -12), g(66, -11), g(70, -3), g(66, 4), g(34, 6), g(34, 20), g(14, 26), g(-10, 20)]; p.fill(spline(hand, n=6), CREAM, rough=.6); p.line(spline(hand, n=6), 4, DARK, closed=True, curve=False)
                for b in (6, 14): p.line([g(14, b), g(30, b + 1)], 3, DARK, curve=False)
                p.fill([g(-26, -22), g(-10, -24), g(-10, 24), g(-26, 22)], RED, rough=.6)
    return d
TURNS = [0, 14, 38, 62, 118, 146, 170, 184, 180]                                                        # it jumps the middle, where the strips would lie over each other
T, B = ("haven't", "figured", "out"), ("what", "am I?"); (TX, TW), (BX, BW) = line(T, 80), line(B, 92)
MARKS = {"q1": ("?", 560, 330, 300, -20, OCH), "q2": ("?", 742, 138, 236, -9, CREAM), "q3": ("?", 1090, 142, 236, 11, RED), "q4": ("?", 1262, 322, 300, 21, OCH), "s1": (None, 640, 560, 44, 0, CREAM), "s2": (None, 916, 62, 40, 10, OCH), "s3": (None, 1210, 556, 46, 20, CREAM), "s4": (None, 1400, 190, 34, 0, RED)}
def mark(w, x, y, size, turn, color):
    def d(p):
        if w: p.text(w, x, y, size, FB, DARK, turn, 15, rough=.9); p.text(w, x, y, size, FB, color, turn, 5, grain=.06, rough=.8)
        else:
            star = lambda k: spin([(x + k * size * (1 if i % 2 == 0 else .44) * math.sin(i * math.pi / 5), y - k * size * (1 if i % 2 == 0 else .44) * math.cos(i * math.pi / 5)) for i in range(10)], turn, (x, y)); p.fill(star(1.38), DARK, rough=.8); p.fill(star(1), color, grain=.06, rough=.7)
    return d
LOOP = {"dark": strip(-TW, TW, DARK, "#1E0F1A", 2), "pale": strip(-BW, BW, CREAM, EDGE, 5), **{f"a{i}": word(w, TX[i], 80, CREAM) for i, w in enumerate(T)}, "b0": word(B[0], BX[0], 92, DARK), "b1": word(B[1], BX[1], 92, "#C9432A"),
        **{f"go{i}": arrow(0, s) for i, s in enumerate((.3, .65))}, **{f"turn{i}": arrow(t) for i, t in enumerate(TURNS)}}
# --- the cards: real perspective at every angle, never squeezed
SPOTS, LEAN, FLIP = (575, 930, 1285), (-5, 2, 6), [0, 28, 62, 118, 152, 180]
def card(n, deg):
    """card n turned by deg about its upright middle: its picture up to 90, its back after that"""
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); back = ca < 0; mid = np.array([SPOTS[n], 812.])
    def m(pts): q = np.asarray(pts, float); u = q[:, 0] * (-1 if back else 1); k = 1500 / (1500 - u * sa); return spin(np.column_stack([u * ca * k, q[:, 1] * k]) + mid, LEAN[n], mid)
    def d(p):
        F_ = lambda pts, c, **k: p.fill(m(pts), c, **{"rough": .7, **k}); L_ = lambda pts, w, c, **k: p.line(m(spline(pts, False)), w, c, curve=False, **k); O = lambda *q: oval(*q, n=40)
        F_(box(-138, -192, 276, 384, 20), DARK); paper = m(box(-126, -180, 252, 360, 14)); p.fill(paper, TEAL if back else CREAM, grain=.06, rough=.6); i = p.full(paper, .6); ink = CREAM if back else DARK
        p.stipple(p.towards(m([(0, 186)])[0], m([(0, 60)])[0], 1.3) * .5, "#12454A" if back else EDGE, i)
        L_([(-104, -150), (0, -160), (104, -150)], 5, ink); L_([(-104, 150), (0, 160), (104, 150)], 5, ink); L_([(-108, -140), (-112, 0), (-108, 140)], 5, ink); L_([(108, -140), (112, 0), (108, 140)], 5, ink)
        for x in (-106, 106):
            for y in (-148, 148): F_(O(x, y, 9, 9), RED if not back else OCH)
        if back:
            L_([(-46, -48), (-34, -88), (4, -102), (44, -84), (50, -44), (24, -12), (2, 10), (0, 40)], 27, CREAM, taper=.1); F_(O(0, 84, 18, 18), OCH)
            for x in (-78, 78): F_([(x, -24), (x + 13, 0), (x, 24), (x - 13, 0)], RED)
        elif n == 0:                                             # the painter
            pal = spline([(-82, 10), (-66, -58), (6, -84), (78, -50), (86, 22), (40, 40), (30, 78), (-30, 92), (-76, 62)]); F_(pal, OCH); p.stipple(p.towards(m([(-20, 96)])[0], m([(0, 10)])[0], 1.2) * .6, "#A8662A", p.full(m(pal))); F_(O(44, 58, 15, 12), CREAM)
            for x, y, c in ((-46, -18, RED), (-10, -50, TEAL), (36, -38, CREAM), (-44, 34, DARK)): F_(O(x, y, 17, 15), c)
            L_([(-64, 118), (20, 10), (78, -96)], 10, DARK, taper=.1); F_(spline([(70, -84), (78, -122), (100, -134), (96, -100), (86, -78)]), RED)
        elif n == 1:                                             # the cook
            sky = O(0, -34, 104, 100); F_(sky, OCH); p.stipple(p.towards(m([(0, 70)])[0], m([(0, -20)])[0], 1.2) * .5, "#A8662A", p.full(m(sky)))
            hat = spline([(-52, 6), (-86, -32), (-72, -82), (-34, -84), (0, -112), (36, -84), (76, -80), (86, -30), (52, 6)]); F_(hat, WHITE); p.stipple(p.towards(m([(84, 0)])[0], m([(20, -30)])[0], 1.2) * .6, EDGE, p.full(m(hat))); F_(box(-54, 2, 108, 38, 6), RED)
            L_([(-24, -4), (-28, -40)], 5, DARK); L_([(20, -4), (24, -38)], 5, DARK); F_(box(-72, 76, 96, 46, 12), DARK); L_([(22, 90), (62, 84), (96, 82)], 11, DARK, taper=.1)
            for x in (-50, -22, 6): L_([(x, 68), (x + 7, 60), (x, 52)], 4, RED)
        else:                                                    # the sailor
            F_([(-4, -116), (-4, 26), (-80, 26)], RED); F_([(10, -96), (10, 26), (74, 26)], OCH); L_([(3, -126), (3, 44)], 7, DARK, taper=.1); hull = spline([(-92, 42), (0, 50), (92, 40), (60, 88), (-58, 90)]); F_(hull, DARK); p.stipple(p.towards(m([(-60, 30)])[0], m([(-20, 10)])[0], 1.2) * .5, "#A93E2C", p.full(m([(-4, -116), (-4, 26), (-80, 26)])))
            L_([(-98, 108), (-60, 96), (-26, 110), (12, 97), (50, 110), (96, 98)], 7, TEAL); L_([(-70, 130), (-34, 120), (4, 131), (44, 120), (76, 130)], 6, TEAL)
    return d
WHITE = "#FBF6E4"; CARDS = {f"c{n}{i}": card(n, a) for n in range(3) for i, a in enumerate(FLIP)}
DRAW = CARDS if KIND == "cards" else LOOP if KIND == "loop" else {n: mark(*m) for n, m in MARKS.items()}
def version(v):
    out = {}
    for n, f in DRAW.items(): p = Layer(v, 1.0, 11); f(p); out[n] = p.cut()
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(BOILS) as x: V = list(x.map(version, range(BOILS)))
    boil = lambda d: V[[0, 1, 2, 1][(d // 2) % 4]]; GROW = [.6, .9, 1.04, 1]
    if KIND == "loop":                                            # drawings, 12 a second from START: when each word is said
        TOP, SAID, ARR, LOW, TURN, GO, SECONDS = 9, {"a0": (11, 5), "a1": (17, 5), "a2": (24, 3), "b0": (32, 4), "b1": (36, 5)}, 28, 31, 46, 62, 5.6
        def draw(d):
            f = clear(); P = boil(d); away = [1, .8, .45, 0][min(max(d - GO + 1, 0), 3)]; i = min(max(d - TURN + 1, 0), len(TURNS) - 1); a = math.radians(TURNS[i])
            if d < TOP or not away: return f
            spot = lambda q: np.array([RX * .62 * math.sin(q), -RY * math.cos(q)]) * away                       # the strips stay level and only change places
            if d >= ARR: over(f, P[f"go{d - ARR}"] if d < ARR + 2 else P[f"turn{i}"], away, about=C)
            for name, at, q, words in (("dark", TOP, a, ("a0", "a1", "a2")), ("pale", LOW, a + math.pi, ("b0", "b1"))):
                if d < at: continue
                over(f, P[name], GROW[min(d - at, 3)] * away, about=C, shift=spot(q))
                for n in words:
                    if d >= SAID[n][0]: over(f, P[n], away, about=C, shift=spot(q), reveal=wipe(step(d, SAID[n][0] - 1, SAID[n][1]), 10))
            return f
        shoot_over(OUT, CLIP, draw, SECONDS, START); shoot_clear(OUT, draw, SECONDS)
    elif KIND == "cards":                                         # "haven't" 11, "figured" 17, "out" 24, "what" 32, "am I" 36
        DEAL, TURN, GO, SECONDS = (11, 17, 24), (34, 36, 38), 56, 5.1
        def draw(d):
            f = clear(); P = boil(d); out = min(max(d - GO + 1, 0), 3)
            for n, at in enumerate(DEAL):
                if d < at or out == 3: continue
                k = min(d - at, 4); drop = [520, 210, -22, -8, 0][k] + [0, 70, 300, 0][out]; i = min(max(d - TURN[n] + 1, 0), 5); lift = [0, -18, -40, -40, -18, 0][i]
                over(f, P[f"c{n}{i}"], turn=[14, 7, -2, 1, 0][k], shift=(0, drop + lift))
            return f
        shoot_over(OUT, CLIP, draw, SECONDS, START); shoot_clear(OUT, draw, SECONDS)
    else:
        masks = np.load(sys.argv[5])["m"]; HEAD = np.array([905., 360.]); AT, GO, SECONDS = 8, 27, 2.6; LATE = {n: i % 3 for i, n in enumerate(MARKS)}
        def burst(d):
            f = clear(); P = boil(d)
            for n, (w, x, y, *_r) in MARKS.items():
                k = d - AT - LATE[n]; s = ([.35, .75, 1.04, 1.0][min(k, 3)] if d < GO else [.8, .45, 0][min(d - GO, 2)]) if k >= 0 else 0
                if s: over(f, P[n], s, about=(x, y), shift=(HEAD - (x, y)) * (1 - min(s, 1.02)))                # out from behind the head, and back
            return f
        punch = lambda f: 1 + .1 * (ease(step(f, AT * 25 / 12, 6)) - ease(step(f, GO * 25 / 12, 6)))
        shoot_over(OUT, CLIP, lambda d: clear(), SECONDS, START, behind=burst, masks=masks, zoom=punch, about=tuple(HEAD)); shoot_clear(OUT, burst, SECONDS)
