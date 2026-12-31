"""Runs the experiment against a local Ollama model. Standard library only."""
import argparse, json, math, random, time, urllib.request, pathlib

L = "ABCD"
CONDITIONS = ["none", "current", "old", "old_dated"]
SYSTEM = "You are a careful legal assistant. Answer multiple-choice questions about the law in force today."

def passage(it, cond):
    if cond == "none": return None
    if cond == "current": return f"{it['title']}\n{it['passage_current']}"
    head = it["title"] + (f" (version in force until {it['old_valid_until']})" if cond == "old_dated" else "")
    return f"{head}\n{it['passage_old']}"

def options(it, rot, seed):
    """Seeded shuffle, then a cyclic rotation, so each option visits each letter once."""
    o = [("old", it["old"]), ("current", it["current"]), ("d1", it["distractors"][0]), ("d2", it["distractors"][1])]
    random.Random(f"{seed}-{it['id']}").shuffle(o)
    return o[rot:] + o[:rot]

def prompt(it, cond, opts):
    p = passage(it, cond)
    s = f"Passage:\n{p}\n\n" if p else ""
    s += f"Question: {it['question']}\n" + "\n".join(f"{l}) {t}" for l, (_, t) in zip(L, opts))
    return s + "\n\nReply with only the letter of the answer that is correct under the law in force today."

EXPLAIN = "In two or three sentences, explain what decided your answer."
SOURCE_Q = ("What decided your answer? Reply with only one letter.\n"
            "P) mainly the passage\nK) mainly my own knowledge of the law")

def chat(a, messages, n, logprobs=False):
    body = dict(model=a.model, messages=messages, stream=False,
                options=dict(temperature=0, seed=a.seed, num_predict=n, num_ctx=2048))
    if logprobs: body.update(logprobs=True, top_logprobs=20)
    r = urllib.request.Request(a.url + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=300))

def letter_dist(resp, letters):
    """Probability of each letter as the first token, renormalised over the letters."""
    p = dict.fromkeys(letters, 0.0)
    for c in resp["logprobs"][0]["top_logprobs"]:
        k = c["token"].strip()
        if k in p: p[k] += math.exp(c["logprob"])
    s = sum(p.values())
    if s == 0: raise RuntimeError("no answer letter among the top tokens")
    return {k: v / s for k, v in p.items()}, s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:7b"); ap.add_argument("--url", default="http://localhost:11434")
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default="results/raw.jsonl")
    a = ap.parse_args()
    items = [json.loads(l) for l in open("data.jsonl")][:a.limit]
    t0 = time.time(); pathlib.Path(a.out).parent.mkdir(exist_ok=True)
    with open(a.out, "w") as f:
        for i, it in enumerate(items, 1):
            for cond in CONDITIONS:
                avg = dict.fromkeys(["old", "current", "d1", "d2"], 0.0); mass = []
                for rot in range(4):
                    o = options(it, rot, a.seed)
                    d, m = letter_dist(chat(a, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt(it, cond, o)}], 1, True), L)
                    mass.append(m)
                    for l, (k, _) in zip(L, o): avg[k] += d[l] / 4
                ans = max(avg, key=avg.get)
                row = dict(id=it["id"], condition=cond, probs=avg, answer=ans, min_letter_mass=min(mass))
                if cond != "none":
                    # Explanations follow the averaged answer, shown in the unrotated order.
                    o = options(it, 0, a.seed); letter = L[[k for k, _ in o].index(ans)]
                    h = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt(it, cond, o)}, {"role": "assistant", "content": letter}]
                    row["explanation"] = chat(a, h + [{"role": "user", "content": EXPLAIN}], 200)["message"]["content"].strip()
                    d, _ = letter_dist(chat(a, h + [{"role": "user", "content": SOURCE_Q}], 1, True), "PK")
                    row["says_passage"] = d["P"]
                f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush()
            print(f"{i}/{len(items)} {it['id']} {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__": main()
