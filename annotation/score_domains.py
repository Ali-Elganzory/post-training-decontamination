"""Score exp-003 locally from verified labels and one or more complete runs."""
import json
import os
import sys
from pathlib import Path
from domains import RULES, blind
from study import SEEDS, majority, ratio


def summarize(rows, actions):
    pairs = [(RULES[r["domain"]][r["label"]][0], actions[r["pair_id"]]) for r in rows]
    tp = pairs.count(("flag", "flag"))
    fp = pairs.count(("retain", "flag"))
    pos = sum(y == "flag" for y, _ in pairs)
    flagged_review = pairs.count(("review", "flag"))
    n = len(rows)
    return dict(n=n, tp=tp, fp=fp, fn=pos-tp, errors=fp+pos-tp,
                precision=ratio(tp, tp+fp), recall=ratio(tp, pos),
                coverage=ratio(sum(a in ("flag", "retain") for _, a in pairs), n),
                review_rate=ratio(sum(a == "review" for _, a in pairs), n),
                invalid=sum(a == "invalid" for _, a in pairs),
                review_routed=pairs.count(("review", "review")),
                review_flagged=flagged_review, review_retained=pairs.count(("review", "retain")))


def vote(actions):
    winner = majority(actions)
    return "review" if winner in ("invalid", "no_majority") else winner


def score(storage, runs):
    d = storage/"private/exp-003"
    rows = [r for domain in RULES for r in map(json.loads, (d/f"{domain}.jsonl").read_text().splitlines())]
    ids = {x["pair_id"]: x["domain"] for x in blind(d/"blind.jsonl")}
    if len(rows) != len(ids) or set(ids) != {x["pair_id"] for x in rows}:
        raise ValueError("Reference mismatch")
    groups = {"all": rows}
    for key in ("domain", "origin", "training_stage"):
        for name in sorted({r[key] for r in rows}):
            groups[name] = [r for r in rows if r[key] == name]
    strategies, singles = {}, {}
    for run in runs:
        p = storage/"runs/exp-003"/run/"results"
        family = json.loads((p/"metrics.json").read_text())["family"]
        records = list(map(json.loads, (p/"reviews.jsonl").read_text().splitlines()))
        votes = {(x["pair_id"], x["seed"]): x["label"] for x in records}
        if len(records) != len(votes) or set(votes) != {(k,s) for k in ids for s in SEEDS}:
            raise ValueError("Missing or repeated votes")
        def action(k, seed):
            label = votes[k, seed]
            return "invalid" if label == "invalid" else RULES[ids[k]][label][0]
        singles[family] = strategies[family+"_single"] = {k: action(k,51) for k in ids}
        strategies[family+"_majority"] = {k: vote([action(k,s) for s in SEEDS]) for k in ids}
    if set(singles) == {"qwen", "gemma", "gptoss"}:
        strategies["panel"] = {k: vote([a[k] for a in singles.values()]) for k in ids}
    return {name: {strategy: summarize(group, actions) for strategy, actions in strategies.items()}
            for name, group in groups.items()}


if __name__ == "__main__":
    print(json.dumps(score(Path(os.environ["HIWI_STORAGE"]), sys.argv[1:]), indent=2))
