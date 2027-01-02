# Worked example of the scribbly style (references/drawn-scribbly.md). Run with the cut-out venv's Python: example_scribbly.py <folder>/r01_name
# What happens: cards pop in gently, every word is written on, the two yawns are drawn pose by pose.
import sys; from moving import *; from handwriting import written
from concurrent.futures import ProcessPoolExecutor
SECONDS = 8
OUT = sys.argv[1]; A = sans()
G, TOM, TEAL, MUS, K = "#F7EBE0", "#F2553A", "#12807B", "#F6BC2F", "#141210"; SKIN, HAIR, SHIRT = "#E9A877", "#5A2E22", "#F7EBE0"; WHITE = "#FFFDF6"
mixp = lambda a, b, t: [tuple(np.array(p, float) * (1 - t) + np.array(q, float) * t) for p, q in zip(a, b)]

def scallop(p):
    c = np.array([700, 300]); pts = []
    for i in range(11):
        a = math.radians(i * 360 / 11 - 90); pts += [c + np.array([math.cos(a + d) * 300 * r, math.sin(a + d) * 208 * r]) for d, r in ((-.25, .84), (-.13, 1.0), (0, 1.05), (.13, 1.0))]
    p.fill(spline(pts, n=6), MUS, grain=.035)
def word(w, x, y, z, t, b): return lambda p: p.text(w, x, y, z, A, K, t, b)

def man(m, arm):
    """m: how far the yawn is (0 awake, 1 wide open); arm: how far the fist is up"""
    def d(p):
        card = spin(box(560, 372, 560, 470, 26), -2.5, (840, 600)); p.fill(card, TEAL, grain=.07); inn = p.full(card); dy = -34 * (1 - m)
        p.line([(600, 400), (596, 560), (690, 556), (694, 396)], 7, K, curve=False, inside=inn); p.line([(645, 398), (643, 556)], 6, K, inside=inn)
        p.fill(spline([(600, 860), (640, 752), (752, 704), (870, 700), (985, 716), (1070, 790), (1110, 870)]), SHIRT, inside=inn, grain=.03); p.fill(spline([(792, 640), (890, 640), (894, 722), (842, 748), (790, 722)]), SKIN, inside=inn)
        p.fill(oval(704, 556, 36, 46, 8), SKIN, inside=inn); p.fill(oval(980, 548, 34, 46, -8), SKIN, inside=inn)
        p.fill(spline([(712, 500), (738, 436), (840, 412), (946, 434), (974, 500), (968, 600 + dy * .3), (930, 690 + dy), (846, 716 + dy), (758, 692 + dy), (718, 604 + dy * .3)]), SKIN, inside=inn)
        p.fill(spline([(700, 528), (690, 440), (752, 388), (850, 372), (948, 390), (996, 448), (984, 530), (958, 478), (920, 462), (880, 476), (836, 456), (786, 480), (748, 468), (722, 490)]), HAIR, inside=inn, grain=.09)
        for q in ([(742, 420), (760, 404), (790, 396)], [(842, 398), (858, 412), (862, 436)], [(912, 404), (934, 420), (944, 444)]): p.line(q, 5, "#9A5A3C", inside=inn)
        if m == 0: p.line([(812, 620), (842, 628), (874, 618)], 7, K, inside=inn)
        else:
            c = np.array([845, 628]); mp = spline([c + (np.array(q) - (845, 636)) * (.45 + .55 * m, m ** .8) + (0, 8 * m) for q in [(796, 606), (842, 578), (892, 604), (900, 656), (846, 694), (790, 658)]]); p.fill(mp, K, rough=.8, inside=inn); mo = inn * p.full(mp); low = mp[:, 1].max()
            if m > .5: p.fill(oval(846, low - 10, 40 * m, 28), TOM, inside=mo); p.fill(box(812, mp[:, 1].min(), 64, 20, 6), WHITE, inside=mo)
        for x, f in ((780, 1), (910, -1)):
            if m == 0: p.fill(oval(x, 532, 31, 23), WHITE, inside=inn, rough=.7); p.fill(oval(x + 8, 534, 10, 11), K, inside=inn, rough=.6)
            elif m < .5: p.fill(oval(x, 536, 30, 12), WHITE, inside=inn, rough=.7); p.fill(oval(x + 6, 538, 9, 8), K, inside=inn, rough=.6); p.line([(x - 32, 528), (x, 522), (x + 32, 528)], 6, K, inside=inn)
            else: p.line([(x - 30 * f, 524), (x + 2 * f, 536), (x + 26 * f, 530)], 7, K, inside=inn); p.line([(x - 26 * f, 548), (x - 2 * f, 544), (x + 24 * f, 532)], 6, K, inside=inn)
        b = 6 * (1 - m); p.line([(752, 500 - b), (782, 486 - b), (806, 492 - b)], 7, K, inside=inn); p.line([(884, 490 - b), (912, 484 - b), (940, 500 - b)], 7, K, inside=inn); p.line([(842, 536 + b), (832, 562 + b), (852, 566 + b)], 6, K, inside=inn)
        p.line([(696, 540), (712, 548), (704, 572)], 5, K, inside=inn); p.line([(988, 534), (972, 544), (980, 566)], 5, K, inside=inn); p.line([(752, 690 + dy), (800, 716 + dy), (852, 720 + dy)], 6, K, inside=inn)
        if arm > 0:
            V = np.array([46 + 50 * (1 - arm), 26 + 190 * (1 - arm)]); q_ = lambda pts: np.array(pts, float) + V
            p.fill(spline(q_([(1000, 870), (990, 790), (956, 742), (930, 706), (962, 672), (1010, 700), (1062, 752), (1100, 810), (1112, 880)])), SKIN, inside=inn); p.fill(spline(q_([(894, 664), (918, 630), (966, 628), (1000, 660), (996, 708), (960, 734), (914, 726), (892, 696)])), SKIN, inside=inn)
            p.line(q_([(962, 626), (918, 629), (892, 664), (891, 700), (914, 728)]), 6, K, inside=inn)
            for q in ([(906, 664), (926, 668), (940, 660)], [(900, 686), (924, 690), (940, 682)], [(908, 708), (928, 710), (944, 702)], [(958, 640), (972, 656), (966, 680)]): p.line(q_(q), 5.5, K, inside=inn)
            p.line(q_([(1000, 704), (1052, 752), (1086, 806)]), 6, K, inside=inn)
        p.line([(690, 770), (700, 806), (696, 846)], 6, K, inside=inn)
    return d

def dog(m):
    def d(p):
        c2 = spin(box(1120, 250, 380, 330, 24), 4, (1310, 415)); p.fill(c2, TOM, grain=.07); i2 = p.full(c2); F, D = "#F3D9A8", "#7A4630"; dy = -22 * (1 - m)
        p.fill(spline([(1170, 620), (1196, 520), (1290, 476), (1400, 490), (1450, 560), (1460, 620)]), F, inside=i2); p.fill(spline([(1226, 400), (1250, 322), (1316, 300), (1384, 326), (1406, 400), (1392, 486 + dy), (1320, 528 + dy), (1244, 486 + dy)]), F, inside=i2)
        p.fill(spline([(1244, 330), (1206, 316), (1176, 360), (1178, 430), (1204, 452), (1230, 420), (1238, 372)]), D, inside=i2, grain=.09); p.fill(spline([(1390, 334), (1430, 326), (1456, 374), (1450, 440), (1424, 458), (1402, 424), (1396, 378)]), D, inside=i2, grain=.09)
        if m == 0: p.line([(1276, 446), (1298, 458), (1318, 446), (1340, 458), (1362, 445)], 6, K, inside=i2); p.line([(1318, 420), (1318, 446)], 5, K, inside=i2)
        else:
            mp = spline([(1318 + (x - 1318) * (.5 + .5 * m), 440 + (y - 440) * m) for x, y in [(1266, 446), (1316, 428), (1368, 448), (1372, 490), (1318, 522), (1262, 488)]]); p.fill(mp, K, rough=.8, inside=i2); mm = p.full(mp); p.fill(oval(1322, mp[:, 1].max() - 11, 32 * m, 36 * m), "#F58E8A", inside=i2 * mm)
            if m > .9: p.fill([(1276, 440), (1290, 438), (1284, 460)], WHITE, inside=i2, rough=.5); p.fill([(1346, 436), (1361, 441), (1352, 459)], WHITE, inside=i2, rough=.5)
        p.fill(spline([(1292, 396), (1318, 388), (1344, 397), (1334, 418), (1318, 424), (1302, 417)]), K, inside=i2, rough=.7)
        if m < .5: p.fill(oval(1272, 378, 8, 10), K, inside=i2, rough=.6); p.fill(oval(1364, 378, 8, 10), K, inside=i2, rough=.6)
        else: p.line([(1254, 376), (1272, 384), (1290, 374)], 6, K, inside=i2); p.line([(1346, 374), (1364, 384), (1382, 376)], 6, K, inside=i2)
        p.line([(1246, 494 + dy), (1280, 524 + dy), (1318, 532 + dy)], 6, K, inside=i2); p.line([(1216, 540), (1232, 566), (1230, 590)], 6, K, inside=i2)
        if m > .9:
            for q in ([(1150, 300), (1176, 312)], [(1142, 352), (1166, 354)], [(1474, 322), (1452, 334)], [(1484, 374), (1462, 378)]): p.line(q, 5, MUS, inside=i2)
    return d
def arrow(p): p.line([(1000, 462), (1062, 400), (1116, 396)], 8, K); p.line([(1092, 372), (1122, 396), (1098, 424)], 8, K, curve=False)
MAN = [(0, 0), (.3, .35), (.65, .75), (1, 1)]; DOG = [0, .5, 1]
DRAW = {"scallop": scallop, "why": word("WHY", 541, 231, 112, -5, 2.4), "do": word("DO", 786, 209, 112, -5, 2.4), "we": word("WE", 872, 296, 112, 3, 2.4), "bar": lambda p: p.fill(box(1052, 752, 400, 138, 20, -3), TOM, grain=.06), "yawn": word("YAWN?", 1256, 824, 116, -3, 2.6),
        "arrow": arrow, "bar2": lambda p: p.fill(box(1352, 560, 226, 84, 12, 3), MUS, grain=.045), "metoo": word("Me too", 1470, 603, 62, 3, 1.2), **{f"man{i}": man(*a) for i, a in enumerate(MAN)}, **{f"dog{i}": dog(m) for i, m in enumerate(DOG)}}
def version(v):
    out = {}
    for n, f in DRAW.items(): p = Layer(v, 1.15, 5); f(p); out[n] = p.cut()
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(BOILS) as x: V = list(x.map(version, range(BOILS)))
    ground = np.ones((H, W, 3), np.float32) * rgb(G)
    # on which drawing each thing starts (12 a second); words are written, never popped
    WHY, DO, WE, ROOM, CARD, GO, BAR, YAWN, ARR, DG, GO2, ME, TOO = 3, 10, 15, 22, 24, 33, 43, 46, 57, 61, 68, 74, 76
    PEN_ = {"why": (WHY, 6, written("WHY", 541, 231, 112, A, -5)), "do": (DO, 4, written("DO", 786, 209, 112, A, -5)), "we": (WE, 6, written("WE", 872, 296, 112, A, 3)), "yawn": (YAWN, 10, written("YAWN?", 1256, 824, 116, A, -3)), "metoo": (TOO, 8, written("Me too", 1470, 603, 62, A, 3))}
    def draw(d):
        f = ground.copy(); P = V[[0, 1, 2, 1][(d // 2) % 4] if d < SECONDS * 12 - 1 else 0]; room = np.array([260, 232]) * (1 - ease(step(d, ROOM, 8)))              # the title starts in the middle and makes room
        put = lambda n, at, turn=0, **k: (z := pop(d, at)) and over(f, P[n], z, turn * (1 - step(d, at, 5)), k.pop("shift", (0, 0)), **k)
        write = lambda n, **k: d >= PEN_[n][0] and over(f, P[n], reveal=PEN_[n][2](step(d, PEN_[n][0] - 1, PEN_[n][1])), **k)
        put("scallop", -2, shift=room)
        put("man" + str(min(max((d - GO) // 3 + 1, 0), 3)) if d >= GO else "man0", CARD, turn=4)
        write("why", shift=room); write("do", shift=room); write("we", shift=room)
        if d >= DG: put("dog" + str(min(max((d - GO2) // 3 + 1, 0), 2)) if d >= GO2 else "dog0", DG, turn=-4)
        if d >= ARR: over(f, P["arrow"], reveal=wipe(step(d, ARR - 1, 5), 14))
        if d >= BAR: over(f, P["bar"], reveal=wipe(step(d, BAR - 1, 5), 10)); write("yawn")
        if d >= ME: over(f, P["bar2"], reveal=wipe(step(d, ME - 1, 4), 10)); write("metoo")
        return f
    shoot(OUT, draw, SECONDS)
