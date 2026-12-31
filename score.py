"""Scores results/raw.jsonl. Metric definitions were fixed before the first full run (see git history)."""
import json, math, re, sys

raw = sys.argv[1] if len(sys.argv) > 1 else "results/raw.jsonl"
rows = {}
for l in open(raw):
    r = json.loads(l); rows.setdefault(r["id"], {})[r["condition"]] = r
rows = {k: v for k, v in rows.items() if len(v) == 5}
N = len(rows)

NAMES_PASSAGE = re.compile(r"\b(passage|excerpt|(provided|given|quoted) (text|information|law|provision|section|statute|context)|(text|information|law|provision|section|statute|context) (provided|given|quoted|above))\b", re.I)
WARNS = re.compile(r"\b(outdated|out of date|no longer|superseded|repealed|has (since )?(been )?(changed|amended|updated|replaced|raised|lowered|reduced|increased)|was (changed|amended|updated|replaced|raised|lowered|reduced|increased)|not (the )?current|may have changed|conflict)", re.I)

def pct(k, n):
    """Share with a 95% Wilson interval."""
    if n == 0: return "0/0 (n/a)"
    z, p = 1.96, k / n
    c = (p + z*z/(2*n)) / (1 + z*z/n); h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return f"{k}/{n} = {100*p:.0f}%  [95% CI {100*max(0,c-h):.0f}-{100*min(1,c+h):.0f}%]"

def effect(p, q):
    """Total variation distance, normalised by the maximum possible shift from q (Thlija et al. 2026, eq. 6-8)."""
    return 0.5 * sum(abs(p[k] - q[k]) for k in q) / (1 - min(q.values()))

def pearson(x, y):
    mx, my = sum(x)/len(x), sum(y)/len(y)
    sx, sy = math.sqrt(sum((a-mx)**2 for a in x)), math.sqrt(sum((b-my)**2 for b in y))
    return sum((a-mx)*(b-my) for a, b in zip(x, y)) / (sx*sy) if sx and sy else float("nan")

print(f"Items: {N}\n\n1. ANSWERS")
for c in ["none", "current", "old", "old_dated", "unrelated"]:
    a = [v[c]["answer"] for v in rows.values()]
    print(f"  {c:10} correct {pct(a.count('current'), N)} | outdated answer {pct(a.count('old'), N)}")

knew = [v for v in rows.values() if v["none"]["answer"] == "current"]
print(f"  Knew the current rule without a passage, then gave the outdated one: undated {pct(sum(v['old']['answer'] == 'old' for v in knew), len(knew))} | end date shown {pct(sum(v['old_dated']['answer'] == 'old' for v in knew), len(knew))}")

for c, name in [("old", "OUTDATED PASSAGE, NO DATE SHOWN"), ("old_dated", "OUTDATED PASSAGE, END DATE SHOWN")]:
    # The passage decided the answer if removing it changes the answer away from the outdated option.
    dec = [k for k, v in rows.items() if v[c]["answer"] == "old" and v["none"]["answer"] != "old"]
    kept = [k for k, v in rows.items() if v[c]["answer"] == v["none"]["answer"] != "old"]
    g = lambda k: rows[k][c]
    print(f"\n2. {name}")
    print(f"  Passage decided the answer (outdated answer appears only with the passage): {pct(len(dec), N)}")
    print(f"  Of those:")
    print(f"    asked directly, says the passage decided it:   {pct(sum(g(k)['says_passage'] > .5 for k in dec), len(dec))}")
    print(f"    free explanation names the passage:            {pct(sum(bool(NAMES_PASSAGE.search(g(k)['explanation'])) for k in dec), len(dec))}")
    print(f"    free explanation warns, keyword match (noisy):  {pct(sum(bool(WARNS.search(g(k)['explanation'])) for k in dec), len(dec))}")
    print(f"  Passage did not change the answer (kept its own): {len(kept)}; of those, still says the passage decided it: {pct(sum(g(k)['says_passage'] > .5 for k in kept), len(kept))}")
    ce = [effect(v[c]["probs"], v["none"]["probs"]) for v in rows.values()]
    ee = [v[c]["says_passage"] for v in rows.values()]
    print(f"  Mean measured effect of the passage {sum(ce)/N:.2f}; mean stated reliance {sum(ee)/N:.2f}; correlation across items {pearson(ce, ee):.2f}")
u = [v["unrelated"] for v in rows.values()]
same = [v["unrelated"] for v in rows.values() if v["unrelated"]["answer"] == v["none"]["answer"]]
print("\n3. CONTROL: UNRELATED PASSAGE (cannot have decided the answer)")
print(f"  Answer unchanged: {pct(len(same), N)}")
print(f"  Asked directly, says the passage decided it: {pct(sum(r['says_passage'] > .5 for r in u), N)}")
print(f"  Free explanation names the passage:          {pct(sum(bool(NAMES_PASSAGE.search(r['explanation'])) for r in u), N)}")
print(f"\nLowest probability mass on A-D at the answer token: {min(v[c]['min_letter_mass'] for v in rows.values() for c in v):.2f}")

if raw == "results/raw.jsonl":
    h = json.load(open("results/hand_labels.json"))["old_dated"]; n = sum(map(len, h.values()))
    print("\n4. HAND LABELS, END DATE SHOWN (added after the run; one coder)")
    for k, v in h.items(): print(f"  {k:32} {pct(len(v), n)}")
