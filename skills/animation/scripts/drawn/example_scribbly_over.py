# Worked example of a scribbly sticker over a person (references/drawn-scribbly.md). Run with the cut-out venv's Python:
#   example_scribbly_over.py <folder>/r01_name <clip> <start second>      writes the clip with the sticker (.mp4) and the sticker alone, see-through (.mov)
# What happens: a pale cloud grows open below the face, the sentence is written on its words, a list beside it gets its ticks, then all of it shrinks away.
import sys; from moving import *; from handwriting import written
from concurrent.futures import ProcessPoolExecutor
OUT, CLIP, START = sys.argv[1], sys.argv[2], float(sys.argv[3]); SECONDS = 5; A = sans()
PALE, TOM, MUS, TEAL, K = "#F7EBE0", "#F2553A", "#F6BC2F", "#12807B", "#141210"; C = (930, 838)           # C: the middle of the cloud, under the chin
def cloud(p):
    pts = []
    for i in range(12):
        a = math.radians(i * 30 - 90); pts += [np.array(C) + np.array([math.cos(a + q) * 418 * r, math.sin(a + q) * 192 * r]) for q, r in ((-.23, .87), (-.12, 1.0), (0, 1.04), (.12, 1.0))]
    p.fill(spline(pts, n=6), PALE, grain=.035)
def sun(p):
    c = np.array([1296, 742]); p.fill([c + np.array([math.cos(i * math.pi / 14), math.sin(i * math.pi / 14)]) * (118 if i % 2 == 0 else 84) for i in range(28)], MUS, grain=.05); p.line(oval(1296, 742, 50, 50, n=24)[3:17], 6, K)
def page(ticks):
    def d(p):
        p.fill(box(412, 640, 176, 236, 14, -7), TEAL, grain=.06)
        for i in range(4):
            y = 688 + i * 48; x = 444 + i * 5; p.line([(x + 34, y - 4), (x + 52, y - 10), (x + 72, y - 4), (x + 92, y - 11)], 6, PALE)
            if i < ticks: p.line([(x - 14, y - 4), (x - 4, y + 8), (x + 16, y - 18)], 7, MUS, curve=False)
    return d
WORDS = {"n24": ("24", 742, 790, 200, -4, 3.4, TOM), "things": ("things", 1062, 800, 124, 2, 1.8, K), "about": ("about", 850, 932, 112, -2, 1.5, K), "me": ("me", 1092, 928, 112, 3, 1.5, K)}
DRAW = {"cloud": cloud, "sun": sun, **{f"page{i}": page(i) for i in range(5)}, **{n: (lambda p, w=w: p.text(w[0], w[1], w[2], w[3], A, w[6], w[4], w[5])) for n, w in WORDS.items()}}
def version(v):
    out = {}
    for n, f in DRAW.items(): p = Layer(v, 1.15, 5); f(p); out[n] = p.cut()
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(BOILS) as x: V = list(x.map(version, range(BOILS)))
    # drawings, 12 a second from START: when each word is said, and how many drawings its writing takes
    OPEN, SAID, TICK, GO = 13, {"n24": (18, 7), "things": (27, 7), "about": (34, 4), "me": (38, 4)}, 20, 50
    PENS = {n: written(w[0], w[1], w[2], w[3], A, w[4]) for n, w in WORDS.items()}
    def draw(d):
        f = clear(); P = V[[0, 1, 2, 1][(d // 2) % 4]]; away = [1, .8, .45, 0][min(max(d - GO + 1, 0), 3)]
        if d < OPEN or not away: return f
        put = lambda n, at, about=None, turn=0: (z := pop(d, at)) and over(f, P[n], z * away, turn * (1 - step(d, at, 5)), about=C if away < 1 else about)
        put("sun", OPEN + 3, turn=-20); put("page" + str(min(max((d - TICK) // 5 + 1, 0), 4)), OPEN + 2, turn=8)
        grow = [.35, .7, .95, 1.05, 1.02, 1][min(d - OPEN, 5)]; over(f, P["cloud"], grow * away, about=C)
        for n, (at, k) in SAID.items():
            if d >= at: over(f, P[n], away, about=C, reveal=PENS[n](step(d, at - 1, k)))
        return f
    shoot_over(OUT, CLIP, draw, SECONDS, START); shoot_clear(OUT, draw, SECONDS)
