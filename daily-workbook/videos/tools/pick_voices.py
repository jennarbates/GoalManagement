"""Pick the 12 cast voices from three-sentence medians (voice_multi.json + voice_lessac3.json):
pronoun pitch bands with >= 8% gaps around Frog, at least 6% between any two voices, a different k-means
timbre cluster for each voice where possible, then characters and speeds so pitch neighbours also differ
in speaking pace by >= 10%."""
import json, random, math, itertools
import numpy as np

M = json.load(open("voice_multi.json")); F = json.load(open("voice_lessac3.json"))
ok = [k for k, m in M.items() if m["f0_spread"] < 1.25 and m["max_sil"] < 0.35 and m["clip"] < 0.001]
print("pool", len(ok), "of", len(M))

def feat(m):
    return np.concatenate([[m["centroid"] / 100, m["rolloff"] / 100, m["tilt"]], np.array(m["bands"])])

X = np.array([feat(M[k]) for k in ok]); mu, sd = X.mean(0), X.std(0) + 1e-9
Z = (X - mu) / sd
U, sv, Vt = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
proj = Z @ Vt[:5].T; s5 = proj.std(0); P = proj / s5
tim = {k: P[i] for i, k in enumerate(ok)}
tim_f = (((feat(F) - mu) / sd) @ Vt[:5].T) / s5
rng = np.random.default_rng(1); K = 8
C = P[rng.choice(len(P), K, replace=False)]
for _ in range(60):
    lab = np.argmin(((P[:, None] - C[None]) ** 2).sum(-1), 1)
    C = np.array([P[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(K)])
clus = {k: int(lab[i]) for i, k in enumerate(ok)}; clus_f = int(np.argmin(((C - tim_f) ** 2).sum(-1)))
FROG = ("she", "lessac", F["f0"], tim_f, clus_f)

SLOTS = {"he": [(93, 99), (103, 109), (114, 120), (127, 133)],
         "they": [(141, 147), (155, 161), (169, 175), (181, 188)],
         "she": [(216, 226), (232, 242), (248, 266)]}
slot_pool = {g: [[k for k in ok if lo <= M[k]["f0"] <= hi] for lo, hi in sl] for g, sl in SLOTS.items()}
print({g: [len(x) for x in v] for g, v in slot_pool.items()})
slots = [(g, sp) for g, sps in slot_pool.items() for sp in sps]

def score(pick):
    vs = [FROG] + [(g, k, M[k]["f0"], tim[k], clus[k]) for g, k in pick]
    dup = 0
    for g in SLOTS:
        cl = [v[4] for v in vs if v[0] == g]; dup += len(cl) - len(set(cl))
    vs.sort(key=lambda v: v[2])
    viol = sum(max(0.0, 1.061 - b[2] / a[2]) for a, b in zip(vs, vs[1:]))
    if viol > 0:
        return -100 - 1000 * viol
    worst = min(math.hypot(abs(math.log(a[2] / b[2])) / 0.08, float(np.linalg.norm(a[3] - b[3])))
                for a, b in itertools.combinations(vs, 2))
    steps = [float(np.linalg.norm(a[3] - b[3])) for a, b in zip(vs, vs[1:])]
    return worst + 0.7 * min(steps) - 2.0 * dup

best, bp = -1e9, None
random.seed(7)
for restart in range(150):
    pick = [(g, random.choice(sp)) for g, sp in slots]; cur = score(pick); improved = True
    while improved:
        improved = False
        for i, (g, sp) in enumerate(slots):
            for k in sp:
                trial = pick[:i] + [(g, k)] + pick[i + 1:]; sc = score(trial)
                if sc > cur + 1e-9:
                    pick, cur, improved = trial, sc, True
    if cur > best:
        best, bp = cur, pick
print("best", round(best, 2)); print(sorted([round(M[k]["f0"],1) for _, k in bp] + [round(F["f0"],1)]))

# characters + speeds
CH = {"he": ["bee", "bunny", "flower", "ladybug"], "they": ["sun", "cat", "mushroom", "bird"], "she": ["cloud", "fish", "snail"]}
voices = sorted([("she", "lessac", F["f0"], F["ms_per_ph"])] + [(g, k, M[k]["f0"], M[k]["ms_per_ph"]) for g, k in bp],
                key=lambda v: v[2])
SPEEDS = [0.9, 0.95, 1.0, 1.05, 1.1, 1.15]
SNAIL = [1.3, 1.35, 1.4, 1.45]
bestA, bestS = None, -1
groups = {g: [i for i, v in enumerate(voices) if v[0] == g and v[1] != "lessac"] for g in CH}
for ph in itertools.permutations(CH["he"]):
    for pt in itertools.permutations(CH["they"]):
        for ps in itertools.permutations(CH["she"]):
            who = {}
            for g, perm in (("he", ph), ("they", pt), ("she", ps)):
                for i, c in zip(groups[g], perm):
                    who[i] = c
            who[[i for i, v in enumerate(voices) if v[1] == "lessac"][0]] = "frog"
            # greedy speeds along pitch order: alternate fast/slow, maximise min adjacent pace ratio
            order = list(range(len(voices)))
            def opts(i):
                return SNAIL if who[i] == "snail" else ([0.85, 0.9] if who[i] == "bunny" else
                                                       ([0.85, 0.9, 0.95] if who[i] == "frog" else SPEEDS))
            # DP over the chain
            dp = {s: (1e9, [s]) for s in opts(0)}
            for i in order[1:]:
                nd = {}
                for s in opts(i):
                    cand = []
                    for ps_, (val, path) in dp.items():
                        r = abs(math.log((voices[i][3] * s) / (voices[i - 1][3] * ps_)))
                        cand.append((min(val, r), path + [s]))
                    nd[s] = max(cand, key=lambda c: c[0])
                dp = nd
            val, path = max(dp.values(), key=lambda c: c[0])
            pace = {who[i]: voices[i][3] * path[i] for i in order}
            if pace["snail"] < max(pace.values()) - 1e-9 or pace["bunny"] > sorted(pace.values())[2]:
                continue
            if val > bestS:
                bestS, bestA = val, (dict(who), path)
who, path = bestA
print("min adjacent pace ratio", round(math.exp(bestS), 3))
rows = []
for i, v in enumerate(voices):
    g, k, f0, mpp = v
    m = F if k == "lessac" else M[k]
    rows.append({"char": who[i], "group": g, "speaker": k, "speed": path[i], "f0": round(f0, 1),
                 "centroid": round(m["centroid"]), "cluster": clus_f if k == "lessac" else clus[k],
                 "pace": round(mpp * path[i], 1)})
    print(rows[-1])
json.dump(rows, open("voice_pick4.json", "w"))
