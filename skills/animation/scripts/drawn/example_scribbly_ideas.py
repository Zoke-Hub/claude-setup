# Worked examples of scribbly pictures over a person that act the line out (references/drawn-scribbly.md). Run with the cut-out venv's Python:
#   example_scribbly_ideas.py cake <folder>/r01_name <clip> <start second>   "today I am turning 24": a party hat lands and stays on the head, a cake comes up, its candles light on the number
#   example_scribbly_ideas.py toy  <folder>/r01_name <clip> <start second>   "what am I": the person becomes a boxed toy, with what belongs to them packed beside them
import sys; from moving import *; from handwriting import written
from concurrent.futures import ProcessPoolExecutor
KIND, OUT, CLIP, START = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); A = sans()
PALE, TOM, MUS, TEAL, K, PINK = "#F7EBE0", "#F2553A", "#F6BC2F", "#12807B", "#141210", "#F58E8A"
# --- the birthday
HAT = (905, 232)                                                                                         # the middle of the hat's foot, on the hair, at the start
def hat(p):
    x, y = HAT; p.fill([(x - 106, y - 6), (x + 14, y - 190), (x + 106, y + 4), (x + 52, y + 20), (x, y + 24), (x - 54, y + 16)], TEAL, grain=.06); i = p.full([(x - 106, y - 6), (x + 14, y - 190), (x + 106, y + 4), (x + 52, y + 20), (x, y + 24), (x - 54, y + 16)])
    for a, b in (((-80, -40), (90, -8)), ((-46, -96), (74, -62)), ((-14, -146), (44, -124))): p.line([(x + a[0], y + a[1]), (x + (a[0] + b[0]) / 2, y + (a[1] + b[1]) / 2 + 12), (x + b[0], y + b[1])], 17, MUS, inside=i, taper=0)
    p.fill([(x + 14 + (34 if q % 2 == 0 else 20) * math.cos(q * math.pi / 9), y - 186 + (34 if q % 2 == 0 else 20) * math.sin(q * math.pi / 9)) for q in range(18)], TOM); p.line([(x + 70, y - 56), (x + 92, y - 16)], 7, K)
def cake(p):
    p.fill(box(560, 1000, 740, 42, 18, .6), TEAL, grain=.06); p.fill(box(618, 838, 624, 176, 22, -.8), PINK, grain=.05); p.fill(box(690, 700, 480, 152, 22, .8), PALE, grain=.04)
    for x0, x1, y, n, c in ((618, 1242, 842, 7, PALE), (690, 1170, 704, 6, TOM)):
        w = (x1 - x0) / n; low = [(x0 + w * (i + .5), y + (62 if i % 2 == 0 else 40)) for i in range(n)]; edge = [(x0, y + 18)]
        for i, q in enumerate(low): edge += [(q[0] - w * .3, q[1] - 8), q, (q[0] + w * .3, q[1] - 8), (x0 + w * (i + 1), y + 20)]
        p.fill(np.vstack([[(x0 - 2, y - 10), (x1 + 2, y - 10)][::-1], spline(edge, False, 6)]), c, grain=.05)
    for x in (676, 800, 930, 1060, 1184): p.fill(oval(x, 962, 15, 15), MUS, rough=.7)
    p.line([(1222, 900), (1228, 950), (1220, 992)], 7, K); p.line([(1150, 790), (1154, 820), (1146, 842)], 6, K); p.line([(604, 1020), (690, 1026)], 6, K)
def candles(lit, flick=0):
    def d(p):
        for i, (n, x, c) in enumerate((("2", 868, TOM), ("4", 1000, MUS))):
            p.text(n, x, 636, 172, A, c, -3 if i == 0 else 3, 6, grain=.05)
            for q in (-16, 14): p.line([(x + q - 8, 612), (x + q + 6, 604)], 5, PALE)
            p.line([(x, 566), (x + 2, 548)], 6, K)
            if lit > i: t = 7 * (-1 if (flick + i) % 2 else 1); p.fill(spline([(x - 21, 530), (x - 10, 502), (x + t, 462), (x + 15, 502), (x + 22, 530), (x, 552)]), TOM, rough=.8); p.fill(spline([(x - 10, 534), (x + t * .5, 500), (x + 11, 534), (x, 547)]), MUS, rough=.6)
    return d
def confetti(p):
    r = np.random.default_rng(4); c = [TOM, MUS, TEAL, PALE, PINK]
    for i in range(46):
        a = r.uniform(0, 2 * math.pi); q = r.uniform(.62, 1.0); x, y = 930 + 800 * q * math.cos(a), 480 + 400 * q * math.sin(a)
        if 560 < x < 1270 and 90 < y < 760: continue                                                    # never over the face
        if i % 3: p.fill(box(x, y, r.uniform(38, 56), r.uniform(20, 28), 4, r.uniform(0, 180)), c[i % 5])
        else: p.line([(x - 40, y), (x - 15, y - 22), (x + 11, y + 15), (x + 40, y - 8)], 13, c[i % 5])
CAKE = {"hat": hat, "cake": cake, "c0": candles(0), **{f"c{n}{k}": candles(n, k) for n in (1, 2) for k in (0, 1)}, "confetti": confetti}
# --- the boxed toy
WIN = spline([(560, 150), (930, 128), (1300, 150), (1336, 480), (1322, 850), (930, 866), (538, 850), (524, 480)], n=14)
def packing(p):
    hole = 1 - p.full(WIN); p.fill([(-60, -60), (1980, -60), (1980, 1140), (-60, 1140)], TOM, grain=.06, inside=hole); m = np.array([930, 500]); p.fill((WIN - m) * 1.05 + m, MUS, grain=.05, inside=hole)
    for q in ([(0, 92), (420, 70)], [(1920, 92), (1470, 70)], [(0, 1000), (250, 1014)], [(1920, 1000), (1640, 1014)]): p.line(q, 9, K, curve=False)
    p.fill(box(800, 18, 260, 76, 36), PALE, inside=hole); p.fill(oval(930, 56, 62, 16), K, rough=.6, inside=hole)                       # the tab it hangs by
def shine(p):
    for q in ([(590, 330), (700, 200)], [(590, 420), (640, 358)], [(1226, 800), (1290, 722)]): p.line(q, 12, "#FFFDF6", curve=False, taper=.5)
def brush(p): p.fill(box(208, 420, 46, 250, 20, 14), K, grain=.08); p.fill(box(216, 372, 58, 74, 8, 14), MUS); p.fill(spline([(236, 366), (214, 300), (262, 214), (330, 236), (326, 320), (300, 386)]), PINK, grain=.1); p.line([(262, 250), (256, 300), (262, 340)], 6, K); p.line([(296, 252), (288, 300), (284, 344)], 6, K)
def camera(p): p.fill(box(1452, 300, 330, 214, 30, 4), TEAL, grain=.06); p.fill(box(1560, 262, 110, 60, 12, 4), TEAL); p.fill(oval(1616, 412, 80, 80), PALE); p.fill(oval(1616, 412, 56, 56), K); p.fill(oval(1600, 394, 15, 15), PALE, rough=.6); p.fill(oval(1736, 346, 16, 16), MUS, rough=.6); p.line([(1462, 486), (1556, 500)], 7, K)
def lamp(p): p.fill([(176, 800), (300, 782), (338, 900), (150, 914)], MUS, grain=.05); p.fill(box(228, 900, 32, 96, 8, 2), K); p.fill(oval(250, 1004, 70, 18), K); p.line([(190, 890), (206, 826)], 6, K)
def heart(p): p.fill(spline([(1616, 980), (1520, 890), (1500, 800), (1560, 756), (1618, 804), (1680, 752), (1740, 800), (1714, 892)]), PINK, grain=.06); p.line([(1690, 790), (1708, 820), (1700, 850)], 7, K); p.line([(1540, 866), (1566, 902)], 6, K)
def plate(p): p.fill(box(566, 884, 728, 158, 26, -1.6), PALE, grain=.035)
TOY = {"box": packing, "shine": shine, "i0": brush, "i1": camera, "i2": lamp, "i3": heart, "plate": plate, "w0": lambda p: p.text("WHAT", 756, 966, 104, A, K, -1.6, 2.4), "w1": lambda p: p.text("AM I?", 1104, 957, 104, A, TOM, -1.6, 2.6)}
DRAW = CAKE if KIND == "cake" else TOY
def version(v):
    out = {}
    for n, f in DRAW.items(): p = Layer(v, 1.15, 5); f(p); out[n] = p.cut()
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(BOILS) as x: V = list(x.map(version, range(BOILS)))
    boil = lambda d: V[[0, 1, 2, 1][(d // 2) % 4]]
    if KIND == "cake":                                            # drawings, 12 a second from START: "today" 6, "turning" 16, "24" 23
        ON, UP, TWO, FOUR, GO, SECONDS = 5, 14, 23, 27, 42, 3.8; path = follow(CLIP, START, SECONDS, (850, 262, 120, 70))
        def draw(d):
            f = clear(); P = boil(d); out = min(max(d - GO + 1, 0), 3)
            if d >= FOUR and out < 2: k = d - FOUR; over(f, P["confetti"], [.35, .75, .96, 1.02][min(k, 3)], about=(930, 480), shift=(0, 3 * max(k - 3, 0) ** 1.4))
            if d >= ON: k = min(d - ON, 4); over(f, P["hat"], .92, about=HAT, turn=[-16, -9, 3, -2, 0][k] + 2, shift=path[d] + (0, 20 + [-250, -110, 10, -5, 0][k] - [0, 60, 220, 420][out]))
            if d >= UP:
                s = (0, [430, 180, -18, -6, 0][min(d - UP, 4)] + [0, 60, 260, 640][out] + 132); lit = (d >= TWO) + (d >= FOUR); over(f, P["c0" if not lit else f"c{lit}{(d // 2) % 2}"], shift=s); over(f, P["cake"], shift=s)
            return f
    else:                                                         # "what" 4, "am I" 8
        IN, ITEMS, PLATE, SAID, SECONDS = 1, (4, 6, 8, 10), 3, ((4, 5), (9, 7)), 2.6; PENS = [written("WHAT", 756, 966, 104, A, -1.6), written("AM I?", 1104, 957, 104, A, -1.6)]
        def draw(d):
            f = clear(); P = boil(d)
            if d < IN: return f
            z = [1.7, 1.3, 1.08, 1][min(d - IN, 3)]; over(f, P["box"], z, about=(930, 500))                       # the box closes round the person; never under full size, or the edges show
            for i, at in enumerate(ITEMS): (k := pop(d, at)) and over(f, P[f"i{i}"], k, (1 - step(d, at, 5)) * 9)
            if d >= 12: over(f, P["shine"], reveal=wipe(step(d, 11, 4), 20))
            if (k := pop(d, PLATE)): over(f, P["plate"], k)
            for i, (at, n) in enumerate(SAID):
                if d >= at: over(f, P[f"w{i}"], reveal=PENS[i](step(d, at - 1, n)))
            return f
    shoot_over(OUT, CLIP, draw, SECONDS, START); shoot_clear(OUT, draw, SECONDS)
