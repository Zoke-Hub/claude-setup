# Worked example of the storybook style (references/drawn-storybook.md). Run with the cut-out venv's Python: example_storybook.py <folder>/r01_name
# What happens: a closed book opens through drawn angles, its ornament and words write themselves on, the bed stands up from the fold, then the yawn.
# The drawings change 12 times a second, the paper under them about 6.
import sys; from moving import *
from concurrent.futures import ProcessPoolExecutor
OUT = sys.argv[1]; F = str(FONTS / "Almendra-Regular.ttf"); X = 960
G, DARK, CREAM, OCH, RED, EDGE = "#1F6F73", "#3B2233", "#F2E8C9", "#E0A03C", "#EE6A4A", "#B9A877"; SKIN, WHITE = "#E3A072", "#FBF6E4"
def mirror(pts): return [(2 * X - x, y) for x, y in pts]
L = np.vstack([spline([(372, 330), (520, 302), (700, 300), (860, 326), (X, 372)], False), spline([(X, 884), (850, 850), (690, 832), (520, 838), (372, 862)], False)]); R_ = np.array(mirror(L))

def turned(deg):
    """a point on the cover (u from the spine out, v down) as seen when the cover has turned by deg: real perspective, seen from above"""
    a = math.radians(deg); D = 2300
    def at(u, v): x, z = u * math.cos(a), u * math.sin(a); k = D / (D - z); return (X + x * k, 640 + (v - 640) * k - z * .24)
    return at
def half(p, side):                                       # one half of the open cover with its block and page
    m = (lambda q: q) if side == "L" else mirror
    edge = np.vstack([spline([(350, 378), (354, 364), (372, 356)], False), spline([(372, 356), (660, 340), (X, 384)], False), spline([(X, 954), (660, 916), (368, 930)], False), spline([(368, 930), (354, 924), (350, 908)], False)]); p.fill(m(edge), DARK, rough=.8)
    p.fill(spline(m([(372, 860), (660, 838), (X, 884), (X, 932), (660, 892), (374, 904)]), False), EDGE, rough=.7)
    for k in range(5): p.line(m([(378, 868 + k * 8), (660, 848 + k * 9), (954, 890 + k * 9)]), 2.2, "#8E7F57", taper=.1)
    pg = L if side == "L" else R_; p.fill(pg, CREAM, grain=.03, rough=.7); i = p.full(pg)
    if side == "L": p.stipple(p.towards((X, 600), (800, 600), 1.3) * .5, EDGE, i); p.stipple(p.towards((372, 600), (480, 600), 1.5) * .5, EDGE, i)
    else: p.stipple(p.towards((X, 600), (1060, 600), 1.6) * .4, EDGE, i); p.stipple(p.towards((1548, 600), (1470, 600), 1.6) * .32, EDGE, i)
def only_right(p):
    half(p, "R"); c = int((X - 4) * S); p.C[:, :c] = 0; p.A[:, :c] = 0        # nothing past the spine while the left half isn't there
def opened(p): half(p, "L"); half(p, "R")
def cover(deg):
    def d(p):
        at = turned(deg); Q = lambda pts: [at(u, v) for u, v in pts]; n = lambda a, b: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 12)]
        top = 290 if deg < 90 else 362; foot, root = (958, 958) if deg < 90 else (926, 954); p.fill(Q(n((-6, top), (612, top)) + n((612, top), (612, foot)) + n((612, foot), (-6, root))), DARK, rough=.8)      # the front cover hides the pages behind it
        if deg < 90:                                      # the front: a moon, a few stars, one frame line
            fr = [(70, 360), (70, 335), (540, 335), (540, 360), (565, 360), (565, 866), (540, 866), (540, 891), (70, 891), (70, 866), (45, 866), (45, 360), (70, 360)]; p.line([q for a, b in zip(fr, fr[1:]) for q in Q(n(a, b)[:-1])], 5, OCH, curve=False, taper=0)
            out = oval(305, 613, 112, 112, n=90); inn = oval(352, 578, 90, 90, n=90); m = p.full(Q(out), .6) * (1 - p.full(Q(inn), .6)); p.paint(p.mask(Q(out)), OCH, .05, .6, m)
            for u, v, z in ((170, 460, 13), (450, 720, 15), (440, 440, 10), (160, 760, 11), (300, 425, 7), (315, 800, 8)): p.fill(Q([(u + z * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), v - z * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)]), OCH, rough=.5)
        else: pg = Q(n((6, 372), (588, 338)) + n((588, 338), (588, 872)) + n((588, 872), (6, 886))); p.fill(pg, CREAM, grain=.03, rough=.7); p.stipple(p.towards(at(0, 640), at(260, 640), 1.2) * .6, EDGE, p.full(pg))
    return d
def orn(side):
    m = (lambda a: a) if side == "L" else mirror; d = 0 if side == "L" else 3
    def go(p):
        ln = lambda pts, w=4.5: p.line(m(pts), w, DARK, taper=.15)
        ln([(770, 372 + d), (690, 352), (560, 350), (462, 360)], 5); ln([(462, 360), (460, 388), (436, 404), (412, 406)], 5); ln([(412, 406), (408, 520), (410, 640 + d), (412, 730)], 5); p.fill(oval(*m([(412, 736)])[0], 8, 8), DARK)
        for q in ([(600, 352), (566, 366), (540, 384), (576, 388), (600, 352)], [(600, 352), (634, 366), (662, 384), (626, 390), (600, 352)], [(600, 352), (586, 388), (601, 416), (614, 388), (600, 352)]): ln(q, 4)
        ln([(470, 788), (560, 770), (650, 765), (738, 774)]); sp = [(470 + 34 * math.cos(a) * (1 - i / 26), 742 + 34 * math.sin(a) * (1 - i / 26)) for i, a in enumerate(np.linspace(1.6, 9.2, 22))]; ln([(470, 786)] + sp); p.fill(oval(*m([sp[-1]])[0], 6, 6), DARK)
        p.fill(oval(*m([(742, 775)])[0], 7, 7), DARK); p.fill(oval(*m([(772, 373 + d)])[0], 7, 7), DARK)
        for dx, h, wd in ((-46, 26, 15), (0, 48, 15), (46, 26, 15)): p.fill(spline(m([(620 + dx * .35, 760), (620 + dx - wd, 760 - h * .7), (620 + dx, 760 - h - 14), (620 + dx + wd, 760 - h * .7)])), DARK, rough=.7)
    return go
def word(w, x, y, t): return lambda p: p.text(w, x, y, 92, F, DARK, t, 1.3, rough=.8)
def bed(m):
    """m: 0 asleep, then the arms come up and the mouth opens, 1 as in the still"""
    def d(p):
        bd = spline([(800, 660), (800, 420), (842, 352), (960, 318), (1078, 352), (1120, 420), (1120, 660)], n=10); p.fill(bd, OCH, rough=.8); p.stipple(p.towards((800, 560), (900, 560), 1.2) * .6, "#A8662A", p.full(bd))
        p.fill(oval(960, 372, 21, 21), DARK, rough=.6); p.fill(oval(969, 366, 18, 18), OCH, rough=.5); pw = spline([(842, 560), (850, 496), (900, 474), (1020, 474), (1070, 496), (1078, 560), (1040, 598), (880, 598)]); p.fill(pw, WHITE, rough=.8); p.stipple(p.towards((960, 606), (960, 540), 1.2) * .55, EDGE, p.full(pw))
        dy = -10 * (1 - m); hd = spline([(906, 500), (924, 452), (960, 438), (998, 454), (1014, 502), (1006, 560 + dy * .6), (962, 592 + dy), (916, 562 + dy * .6)]); p.fill(oval(903, 520, 13, 18), SKIN, rough=.6); p.fill(oval(1017, 520, 13, 18), SKIN, rough=.6); p.fill(hd, SKIN, rough=.7); p.stipple(p.towards((904, 530), (946, 524), 1.3) * .55, "#B96F48", p.full(hd))
        p.fill(spline([(900, 496), (908, 448), (950, 418), (1000, 430), (1022, 478), (1014, 500), (988, 470), (950, 476), (924, 470)]), DARK, rough=.9)
        for q in ([(924, 508), (936, 514), (948, 508)], [(974, 508), (986, 514), (998, 507)]): p.line(q, 4, DARK)
        if m < .2: p.line([(948, 552), (961, 557), (975, 551)], 4, DARK)
        else: mp = spline([(961 + (x - 961) * (.55 + .45 * m), 548 + (y - 550) * m) for x, y in [(940, 548), (961, 530), (983, 547), (980, 572), (961, 582), (943, 572)]]); p.fill(mp, DARK, rough=.6); (m > .6 and p.fill(oval(961, mp[:, 1].max() - 8, 12, 6), RED, rough=.5))
        p.line([(960, 512), (956, 524), (963, 526)], 3, "#9A5837"); g = np.array([0, 250 * (1 - m)]); up = p.full(box(700, 300, 520, 400), 0)
        al = spline([(884, 628), (858, 590), (826, 536), (812, 474), (806, 426), (836, 420), (850, 470), (868, 524), (902, 568), (926, 604)]); ar = spline([(1036, 628), (1066, 586), (1092, 534), (1118, 484), (1142, 440), (1116, 424), (1084, 470), (1056, 522), (1020, 566), (994, 604)]); side = np.array([46 * (1 - m), 0])
        if m > 0:
            for q, c, s in ((al, (806, 500), 1), (ar, (1128, 500), -1)): p.fill(q + g + side * s, RED, rough=.7, inside=up); p.stipple(p.towards(np.array(c) + g, (c[0] + 60 * s, 520 + g[1]), 1.2) * .45, "#A93E2C", p.full(q + g + side * s) * up)
            p.fill(spline([(800, 430), (794, 400), (804, 374), (826, 370), (842, 386), (842, 426), (822, 436)]) + g + side, SKIN, rough=.6, inside=up); p.fill(spline([(1108, 432), (1114, 402), (1134, 384), (1156, 392), (1162, 416), (1148, 444), (1126, 448)]) + g - side, SKIN, rough=.6, inside=up)
            for q, s in (([(806, 388), (808, 402)], 1), ([(820, 380), (821, 396)], 1), ([(1136, 396), (1131, 410)], -1), ([(1150, 404), (1144, 417)], -1)): p.line(np.array(q) + g + side * s, 3, "#9A5837", curve=False, inside=up)
        bl = np.vstack([spline([(776, 640), (840, 612), (X, 600), (1080, 612), (1144, 640)], False), spline([(1152, 760), (1060, 786), (X, 800), (860, 786), (768, 760)], False)]); p.fill(bl, RED, rough=.8); p.stipple(p.towards((X, 806), (X, 690), 1.3) * .6, "#A93E2C", p.full(bl))
        p.fill(np.vstack([spline([(774, 642), (840, 613), (X, 600), (1080, 613), (1146, 642)], False), spline([(1148, 676), (1080, 650), (X, 636), (840, 650), (772, 676)], False)]), WHITE, rough=.7)
        for x, y, z in ((842, 712, 11), (906, 744, 9), (958, 690, 11), (1014, 748, 10), (1078, 706, 11), (880, 676, 7), (1030, 680, 8), (1112, 752, 8), (806, 756, 7)): p.fill([(x + z * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), y - z * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)], "#F6C95A", rough=.5)
    return d
TURN = [0, 24, 55, 82, 112, 142, 166]; BED = [0, .35, .7, 1]
DRAW = {"right": only_right, "open": opened, **{f"cover{a}": cover(a) for a in TURN}, "ornL": orn("L"), "ornR": orn("R"), "w0": word("Why", 590, 478, -2), "w1": word("do we", 600, 592, 1.2), "w2": word("yawn", 1326, 478, 1.5), "w3": word("at all?", 1326, 592, -1), **{f"bed{i}": bed(m) for i, m in enumerate(BED)}}
def version(v):
    out = {}
    for n, f in DRAW.items(): p = Layer(v, 1.0, 11); f(p); out[n] = p.cut()
    p = Layer(0, 1.0, 11); r = np.random.default_rng(40 + v); n = lambda sig: p._unit(cv2.GaussianBlur(r.normal(0, 1, (p.h, p.w)).astype(np.float32), (0, 0), sig)); g1, g2, g3 = n(1.5), n(3.4), n(60); emb = np.roll(g1, 2, 0) - g1; small = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    for i in range(70):
        x, y, z = r.uniform(0, W), r.uniform(0, H), r.choice([2, 3, 4, 7], p=[.45, .3, .18, .07]); a = np.sort(r.uniform(0, 2 * math.pi, 7)); p.fill(np.column_stack([x + z * np.cos(a), y + z * np.sin(a)]), r.choice(["#F0B43C", "#F0B43C", "#12454A", "#EE6A4A"]), rough=.4, alpha=.8)
    return out, (small(.05 * g1 + .032 * g2 + .05 * emb), small(.016 * g3), small(.012 * emb), small(p.C), small(p.A))

if __name__ == "__main__":
    with ProcessPoolExecutor(BOILS) as x: V = list(x.map(version, range(BOILS)))
    ground = np.ones((H, W, 3), np.float32) * rgb(G); OPEN, ORN, WORDS, UP, YAWN = 8, 15, (19, 22, 26, 29), 33, 40
    far = lambda cx, cy, t: (lambda x, y, w, h: np.clip((t * 560 - np.hypot(np.arange(w)[None] + x - cx, np.arange(h)[:, None] + y - cy)) / 16 + .5, 0, 1).astype(np.float32))
    def draw(d):
        f = ground.copy(); P = V[[0, 1, 2, 1][(d // 2) % 4] if d < 59 else 0][0]; k = (d - OPEN) // 1; slide = np.array([-305 * (1 - ease(step(d, OPEN, 8))), 0]); drop = np.array([0, [-250, -80, 10, 0][min(d, 3)]]); s = slide + drop
        if k < len(TURN): over(f, P["right"], shift=s); over(f, P[f"cover{TURN[max(k, 0)]}"], shift=s)
        else: over(f, P["open"], shift=s)
        if d >= ORN:
            for n, cx in (("ornL", 601), ("ornR", 2 * X - 601)): over(f, P[n], reveal=far(cx, 352, step(d, ORN - 1, 11)))
        for i, at in enumerate(WORDS):
            if d >= at: over(f, P[f"w{i}"], reveal=wipe(step(d, at - 1, 5), 12))
        if d >= UP: over(f, P["bed" + str(min(max((d - YAWN) // 2 + 1, 0), 3) if d >= YAWN else 0)], about=(X, 800), tall=[.16, .5, .84, 1.05, 1.0][min(d - UP, 4)])
        g, wide, em, fc, fa = V[(d // 2) % 3 if d < 59 else 0][1]; lum = f @ np.array([.299, .587, .114], np.float32); q = 1 - .62 * np.clip((lum - .5) / .35, 0, 1)
        f = f * (1 + q * g + wide)[..., None] + (q * em)[..., None]; return f * (1 - fa[..., None]) + fc
    shoot(OUT, draw)
