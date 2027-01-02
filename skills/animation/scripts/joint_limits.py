# Holds: how far each joint of a person can go, and a check that reads a puppet's pose on every frame against it.
# Needs: Python 3.10+ with numpy, OpenCV and Pillow (the cut-out venv), puppet.py beside it, a side-view rig (rig.json) and its pose.
# Gives: one line per problem (joint, how far past, from when to when); with --marks, a still of each at its worst frame.
"""joint_limits.py <rig folder> <pose.py> --frames N [--fps 25] [--faces right|left] [--in-place] [--allow elbowF,neck] [--marks folder]

pose.py has pose(f) -> {piece: 3x3 matrix} (the one the render uses). It only points things out: a comic pose may stay (--allow).
Exit code: 0 nothing found, 1 something to look at, 2 it could not run.

Limits are for a figure seen from the SIDE. Front and three-quarter views foreshorten: an arm can look too bent and be right, so
don't run it on those. Joint names as in puppet.py (shoulderF/B, elbowF/B, hip, kneeF/B, ankleF/B, neck, and wristF/B if there is one)."""
import argparse, importlib.util, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import cv2
    import numpy as np
    from puppet import Puppet, T, ang, composite
except ImportError as e: sys.exit(f"{e.name} is missing here; run this with the cut-out venv's Python.")

# degrees from straight (elbow, knee, wrist), from hanging down (shoulder, hip), from a right angle (ankle), from the drawing (neck):
# (furthest back, furthest forward, slack in a fast move, what "forward" is). Elbows and knees give least. Ordinary adult ranges.
LIMITS = {
    "shoulder": (-60, 180, 20, "arm raised forward"),
    "elbow": (0, 148, 8, "bent"),
    "wrist": (-70, 75, 20, "hand to the palm side"),
    "hip": (-30, 130, 20, "thigh raised forward"),
    "knee": (0, 152, 8, "bent"),
    "ankle": (-62, 38, 20, "toes up"),
    "neck": (-65, 60, 20, "chin down"),
}
PLAIN = {"F": "front ", "B": "back "}


def wrap(a): return (a + 180) % 360 - 180


def plain(joint): return PLAIN.get(joint[-1], "") + (joint[:-1] if joint[-1] in "FB" else joint)


class Reader:
    """every joint's angle on a frame, in the terms of LIMITS"""
    def __init__(self, rigdir, faces="right", scale=0.25):
        self.P = Puppet(str(rigdir), scale); self.J, self.pieces = self.P.J, self.P.rig["pieces"]; self.faces = 1 if faces == "right" else -1
        self.by_joint = {}
        for k, p in self.pieces.items():
            if p.get("joint"): self.by_joint.setdefault(p["joint"], []).append(k)
        self.end = {}
        for s in "FB":                                       # the hand: a wrist joint, or the forearm's far end
            k = next(iter(self.by_joint.get("elbow" + s, [])), None)
            if k: self.end[s] = self.J["wrist" + s] if "wrist" + s in self.J else self.far(k, self.J["elbow" + s])
        for s in "FB":
            k = next(iter(self.by_joint.get("wrist" + s, [])), None)
            if k: self.end["hand" + s] = self.far(k, self.J["wrist" + s])

    def far(self, k, pivot):
        pc = self.P.pieces[k]; ys, xs = np.nonzero(pc["img"][..., 3] > 0.5)
        pts = np.column_stack([xs, ys]) / self.P.S + [pc["x"], pc["y"]]; d = np.linalg.norm(pts - pivot, axis=1)
        return pts[d > 0.9 * d.max()].mean(0)

    def piece(self, joint, s):
        found = self.by_joint.get(joint, []); return next((k for k in found if k.endswith(s)), found[0] if found else None)

    def angles(self, M):
        J, out = self.J, {}
        side = self.faces * (1 if np.linalg.det(M["body"][:2, :2]) > 0 else -1)      # a flipped figure faces the other way
        def way(k, a, b):                                    # the direction of a bone on screen, as if the figure faced right
            d = (M[k] @ [*b, 1.0])[:2] - (M[k] @ [*a, 1.0])[:2]; return ang((d[0] * side, d[1]))
        top = J.get("neck", J.get("shoulderF")); down = way("body", top, J["hip"]) if top is not None and "hip" in J else 90.0
        for s in "FB":
            arm, fore, hand = (self.piece(j + s, s) for j in ("shoulder", "elbow", "wrist"))
            if arm and "elbow" + s in J:
                up = way(arm, J["shoulder" + s], J["elbow" + s]); out["shoulder" + s] = wrap(down - up)
                if out["shoulder" + s] < -120: out["shoulder" + s] += 360             # straight up overhead is 180, not -180
                if fore:
                    low = way(fore, J["elbow" + s], self.end[s]); out["elbow" + s] = wrap(up - low)
                    if hand: out["wrist" + s] = wrap(low - way(hand, J["wrist" + s], self.end["hand" + s]))
            thigh, shin, foot = self.piece("hip", s), self.piece("knee" + s, s), self.piece("ankle" + s, s)
            if thigh and thigh.endswith(s) and "knee" + s in J:
                th = way(thigh, J["hip"], J["knee" + s]); out["hip" + s] = wrap(down - th)
                if shin and "ankle" + s in J:
                    sh = way(shin, J["knee" + s], J["ankle" + s]); out["knee" + s] = wrap(sh - th)
                    feet = self.P.rig.get("feet")
                    if foot and feet: out["ankle" + s] = wrap(sh - 90 - way(foot, *feet[s]))
        head = self.piece("neck", "")
        if head: out["neck"] = wrap(way(head, (0, 0), (1, 0)) - way("body", (0, 0), (1, 0)))
        return out

    def soles(self, M): return {s + end: (M[self.piece("ankle" + s, s)] @ [*p, 1.0])[:2] for s, pair in (self.P.rig.get("feet") or {}).items()
                                if self.piece("ankle" + s, s) for end, p in zip(("heel", "toe"), pair)}


def runs(mask):
    """[(first, last)] of each stretch of True"""
    edge = np.flatnonzero(np.diff(np.r_[0, np.asarray(mask, int), 0])); return [(int(a), int(b) - 1) for a, b in zip(edge[::2], edge[1::2])]


def over_limit(tracks, allow=()):
    found = []
    for j, a in tracks.items():
        kind = j.rstrip("FB"); low, high, slack, word = LIMITS[kind]
        if j in allow or kind in allow: continue
        past = np.maximum(a - high, low - a)
        for f0, f1 in runs(past > 2):                        # 2: what measuring on a drawing can be off by
            w = f0 + int(np.argmax(past[f0:f1 + 1])); p = past[w]; forward = a[w] > high
            what = {"elbow": "bends backwards", "knee": "bends forwards"}.get(kind, "goes too far back") if not forward else f"too far {word}"
            found.append(dict(joint=j, f0=f0, f1=f1, worst=w, level="broken" if p > slack else "a little", text=f"{what}, {p:.0f} past"))
    return found


def jumps(tracks, least=6.0):
    """a joint that leaves its path for a moment: its bend in speed stands far above its own usual"""
    found = []
    for j, a in tracks.items():
        if len(a) < 7: continue
        a = np.degrees(np.unwrap(np.radians(a))); d2 = np.abs(a[2:] - 2 * a[1:-1] + a[:-2]); usual = np.median(d2)
        for f0, f1 in runs(d2 > max(least, 5 * usual)):
            w = f0 + int(np.argmax(d2[f0:f1 + 1])); found.append(dict(joint=j, f0=f0 + 1, f1=f1 + 1, worst=w + 1, level="jump", text=f"jumps {d2[w]:.0f} degrees off its path"))
    return found


def slides(soles, leg, in_place=False):
    """a heel or toe that is on the ground and moves along it"""
    if not soles: return []
    ground = max(p[:, 1].max() for p in soles.values()); found = []; speeds = []
    down = {k: p[:, 1] > ground - 0.006 * leg for k, p in soles.items()}
    if in_place:
        for k, p in soles.items(): v = np.diff(p[:, 0]); speeds += list(v[down[k][1:] & down[k][:-1]])
    belt = float(np.median(speeds)) if speeds else 0.0       # the ground's own speed under a figure that stays in place
    for k, p in soles.items():
        x = p[:, 0] - belt * np.arange(len(p))
        for f0, f1 in runs(down[k]):
            if f1 - f0 < 2: continue
            far = x[f0:f1 + 1].max() - x[f0:f1 + 1].min()
            if far > 0.02 * leg: found.append(dict(joint="ankle" + k[0], f0=f0, f1=f1, worst=f1, level="slides", text=f"{k[1:]} slides {100 * far / leg:.0f}% of the leg's length while it is down"))
    return found


def read(rigdir, pose, frames, faces="right", in_place=False, allow=()):
    R = Reader(rigdir, faces); Ms = [pose(f) for f in range(frames)]; rows = [R.angles(M) for M in Ms]
    if not rows[0]: sys.exit("This rig has no joints the check knows (see the names at the top of this file).")
    tracks = {j: np.array([r[j] for r in rows]) for j in rows[0]}; feet = [R.soles(M) for M in Ms]
    soles = {k: np.array([s[k] for s in feet]) for k in feet[0]}; J = R.J
    leg = float(np.linalg.norm(J["kneeF"] - J["hip"]) + np.linalg.norm(J["ankleF"] - J["kneeF"])) if {"hip", "kneeF", "ankleF"} <= set(J) else R.P.rig["size"][1] / 2
    past = over_limit(tracks, allow); near = lambda x: any(x["joint"] == p["joint"] and p["f0"] - 4 <= x["worst"] <= p["f1"] + 4 for p in past)
    found = past + [x for x in jumps(tracks) if not near(x)] + slides(soles, leg, in_place)      # a broken bend is told once, not also as its jumps
    return R, tracks, sorted(found, key=lambda x: x["f0"])


def marks(rigdir, pose, found, folder, size=(900, 900)):
    """a still per problem, the joint ringed"""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); P = Puppet(str(rigdir), 0.5); made = []
    for n, x in enumerate(found, 1):
        M = pose(x["worst"]); cs = np.hstack([m @ np.array([[p["x"], p["x"] + p["w"]] * 2, [p["y"]] * 2 + [p["y"] + p["h"]] * 2, [1] * 4], float) for k, m in M.items() if (p := P.rig["pieces"].get(k))])
        lo, hi = cs[:2].min(1), cs[:2].max(1); z = 0.86 * min(size[0] / (hi - lo)[0], size[1] / (hi - lo)[1]); mid = (lo + hi) / 2
        W = T(size[0] / 2, size[1] / 2) @ np.diag([z, z, 1]) @ T(*-mid); Q = Puppet(str(rigdir), min(z, 1.0))
        img = composite(Q, Q.layer(M, W, size), np.full((size[1], size[0], 3), (0.93, 0.90, 0.84), np.float32))
        j = "hip" if x["joint"].startswith("hip") else x["joint"]; k = next(k for k, p in P.rig["pieces"].items() if p.get("joint") == j)
        c = (W @ M[k] @ [*P.J[j], 1.0])[:2]; img = (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy()
        cv2.circle(img, tuple(int(v) for v in c), 46, (40, 40, 220), 5, cv2.LINE_AA); out = folder / f"{n:02d}_{x['joint']}_frame{x['worst']}.png"
        cv2.imwrite(str(out), img); made.append(out)
    return made


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rig"); ap.add_argument("pose"); ap.add_argument("--frames", type=int, required=True); ap.add_argument("--fps", type=float, default=25)
    ap.add_argument("--faces", choices=("right", "left"), default="right"); ap.add_argument("--in-place", action="store_true")
    ap.add_argument("--allow", default=""); ap.add_argument("--marks"); a = ap.parse_args()
    if not (Path(a.rig) / "rig.json").is_file() or not Path(a.pose).is_file(): print("No rig.json or no pose file there."); return 2
    sys.path.insert(0, str(Path(a.pose).resolve().parent)); spec = importlib.util.spec_from_file_location("the_pose", a.pose)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    R, tracks, found = read(a.rig, mod.pose, a.frames, a.faces, a.in_place, [x for x in a.allow.split(",") if x])
    for j, t in tracks.items(): print(f"  {plain(j):15s} {t.min():5.0f} to {t.max():4.0f}   (can go {LIMITS[j.rstrip('FB')][0]} to {LIMITS[j.rstrip('FB')][1]})")
    for x in found: print(f"{x['level'].upper():9s} {plain(x['joint'])}: {x['text']}, {x['f0'] / a.fps:.2f} to {x['f1'] / a.fps:.2f} s (worst at frame {x['worst']})")
    if a.marks and found: print("stills:", *marks(a.rig, mod.pose, found, a.marks), sep="\n  ")
    print(f"{len(found)} to look at" if found else "every joint stays within what a person can do; no jumps, no sliding feet")
    return 1 if found else 0


if __name__ == "__main__": sys.exit(main())
