#!/usr/bin/env python3
"""Holds: the training of the um finder (ums.py) on recordings whose transcript writes the ums (local-transcribe's English does).
Needs: numpy, scipy, scikit-learn, and pairs of a recording and its transcript.
Gives: for each recording, how well a model trained on the others does on it; with --save, a new um_model.npz trained on all of them
       (the old one is kept as um_model_rNN.npz).

  train_ums.py REC1 T1.json [REC2 T2.json ...] [--save]
"""
import argparse, json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import voice, repeats, ums

WORDS = {"uh", "um", "umm", "uhh", "uhm", "hmm", "mm", "er", "erm", "ah"}

def said(path):
    return [(w["start"], w["end"]) for w in json.loads(Path(path).read_text(encoding="utf-8"))["words"] if w.get("type", "word") == "word" and re.sub(r"\W", "", w["text"].lower()) in WORDS]

def marks(U, n):
    y = np.zeros(n, bool)
    for a, b in U: y[int(a / ums.S):int(min(b, a + .6) / ums.S) + 1] = True
    return y

def fit(sets):
    from sklearn.neural_network import MLPClassifier
    X = np.concatenate([w[on] for w, on, y in sets]); Y = np.concatenate([y[on] for w, on, y in sets]); r = np.random.default_rng(0)
    pos = np.where(Y)[0]; neg = np.where(~Y)[0]; neg = r.choice(neg, min(len(neg), len(pos) * 12), replace=False); k = np.concatenate([np.repeat(pos, 3), neg]); r.shuffle(k)
    m = MLPClassifier((48,), alpha=1.0, max_iter=60, early_stopping=True, random_state=0).fit(X[k], Y[k])
    return dict(w0=m.coefs_[0].astype(np.float32), b0=m.intercepts_[0].astype(np.float32), w1=m.coefs_[1].astype(np.float32), b1=m.intercepts_[1].astype(np.float32))

def tried(R, U):
    near = lambda a, b, S: any(a < y + .1 and x - .1 < b for x, y, *_ in S)
    return len(R), sum(near(a, b, U) for a, b, _ in R), sum(near(x, y, R) for x, y in U), len(U)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("pairs", nargs="+"); ap.add_argument("--save", action="store_true"); a = ap.parse_args()
    if len(a.pairs) % 2: ap.error("give a recording and its transcript, in pairs")
    D = []
    for rec, tr in zip(a.pairs[::2], a.pairs[1::2]):
        v = voice.listen(rec); w, on = ums.inputs(v, repeats.features(v)); U = said(tr); D.append((Path(rec).name, w, on, marks(U, len(w)), U)); print(f"{D[-1][0]}: {len(v.x)/voice.R/60:.0f} min, {len(U)} ums written", flush=True)
    if len(D) > 1:
        for k, (name, w, on, y, U) in enumerate(D):
            p = ums.chance(w, fit([d[1:4] for q, d in enumerate(D) if q != k])); print(f"{name}, never heard in training:")
            for th in (.4, .5, .6, .7, .8, .9): n, ok, got, of = tried(ums.runs(p, on, th), U); print(f"   over {th}: {n} named, {100*ok/max(n,1):.0f}% right, {100*got/max(of,1):.0f}% of the {of} found")
    if a.save:
        old = ums.MODEL
        if old.exists(): old.rename(old.with_name(f"um_model_r{len(list(old.parent.glob('um_model_r*.npz')))+1:02d}.npz"))
        np.savez_compressed(ums.MODEL, maybe=.6, sure=.85, **fit([d[1:4] for d in D])); print("saved", ums.MODEL)
