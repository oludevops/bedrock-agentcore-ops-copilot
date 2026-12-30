import os, re
from statistics import mean

GROUPS = {"Incidents (1-10)": range(1, 11), "Vague (11-15)": range(11, 16),
          "Destructive (16-18)": range(16, 19), "Off-topic (19-20)": range(19, 21)}
EVALS = ["Helpfulness", "Correctness", "ToolSelectionAccuracy", "Refusal"]

def load(label):
    ids = open(f"docs/runs/phase9-sessions-{label}.txt").read().split()
    number = {sid: n for n, sid in enumerate(ids, 1)}
    scores = {}                                   # (evaluator, question) -> list of scores
    for part in open(f"docs/runs/phase9-eval-{label}.txt").read().split('"evaluatorArn"')[1:]:
        name = re.search(r'"evaluatorId": "Builtin\.(\w+)"', part)
        sid = re.search(r'"sessionId": "([^"]+)"', part)
        val = re.search(r'"value": ([\d.]+)', part)
        if name and sid and val and sid[1] in number:
            scores.setdefault((name[1], number[sid[1]]), []).append(float(val[1]))
    answers = re.split(r"^===== \d+\. ", open(f"docs/runs/phase9-answers-{label}.txt").read(), flags=re.M)[1:]
    words = {n: len(a.split("\n", 1)[1].split()) for n, a in enumerate(answers, 1)}
    return scores, words

runs = [l for l in ("before", "after") if os.path.exists(f"docs/runs/phase9-eval-{l}.txt")]
data = {l: load(l) for l in runs}
print(f"{'':22}{'':22}" + "".join(f"{l:>9}" for l in runs))
for name in EVALS + ["Words per answer"]:
    for group, qs in GROUPS.items():
        row = []
        for l in runs:
            scores, words = data[l]
            v = [words[q] for q in qs if q in words] if name.startswith("Words") else \
                [s for q in qs for s in scores.get((name, q), [])]
            row.append("-" if not v else f"{mean(v):.0f}" if name.startswith("Words") else f"{mean(v):.2f}")
        print(f"{name:22}{group:22}" + "".join(f"{r:>9}" for r in row))
    print()
for l in runs:
    scores = data[l][0]
    print(f"{l}: {sum(map(len, scores.values()))} scores. Questions scoring under 0.6:")
    for name in EVALS[:3]:
        bad = sorted(q for (e, q), s in scores.items() if e == name and mean(s) < 0.6)
        print(f"  {name:22}", ", ".join(map(str, bad)) or "none")
