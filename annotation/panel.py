"""Reproduce exp-002 from private reviews. Run from the project root."""
import json
import os
from pathlib import Path

from study import LABELS, POS, SEEDS, evaluate, external, majority

RUNS = {"qwen": "exp-001-run-04", "gemma": "exp-002-run-03", "gptoss": "exp-002-run-04"}


def compare(rows, runs):
    expected = {(r["pair_id"], s) for r in rows for s in SEEDS}
    models, seconds = {}, {}
    for family, run in RUNS.items():
        folder = runs / run[:7] / run / "results"
        with (folder / "reviews.jsonl").open() as f:
            records = [json.loads(line) for line in f]
        votes = {(x["pair_id"], x["seed"]): x["label"] for x in records}
        if (len(records) != len(expected) or votes.keys() != expected
                or set(votes.values()) - set(LABELS) - {"invalid"}):
            raise ValueError(f"Invalid or incomplete {family} reviews")
        metrics = json.loads((folder / "metrics.json").read_text())
        if evaluate(rows, votes) != metrics["external"]["all"]:
            raise ValueError(f"Score mismatch for {family}")
        seconds[family] = 4 * metrics["seconds"]
        models[family] = votes

    # Use the three slots of the existing scorer for three distinct families.
    models["panel"] = {(p, slot): votes[p, 51] for slot, votes in zip(SEEDS, models.values())
                       for p, seed in expected if seed == 51}
    seconds["panel"] = sum(seconds.values()) / 3
    result = {}
    groups = {"all": rows}
    for split in sorted({r["split"] for r in rows}):
        groups[split] = [r for r in rows if r["split"] == split]
    for split, group in groups.items():
        truth = {r["pair_id"]: r["final_label"] in POS for r in group
                 if r["final_label"] != "uncertain"}
        scores, errors = {}, {}
        for family, votes in models.items():
            report = evaluate(group, votes)
            for mode in (["majority"] if family == "panel" else ["single", "majority"]):
                name = f"{family}_{mode}"
                predicted = {p: (votes[p, 51] if mode == "single" else
                                 majority([votes[p, s] for s in SEEDS])) in POS for p in truth}
                errors[name] = {p for p in truth if truth[p] != predicted[p]}
                score = report[mode]
                score["fn"] = len(errors[name]) - score["fp"]
                score["tp"] = sum(truth.values()) - score["fn"]
                if mode == "majority":
                    for k in ("pairwise_agreement", "valid_triplets", "unanimous"):
                        score[k] = report[k]
                if split == "all":
                    score["estimated_gpu_seconds"] = seconds[family] / (3 if mode == "single" else 1)
                scores[name] = score
        q, panel = errors["qwen_majority"], errors["panel_majority"]
        result[split] = dict(scores=scores, corrected=len(q - panel), introduced=len(panel - q))
    return result


if __name__ == "__main__":
    print(json.dumps(compare(external("rlvr-reviewed-pairs.csv"), Path(os.environ["HIWI_RUNS"])),
                     indent=2))
