#!/usr/bin/env python3
"""Check ledger structure and references without accessing data or the scheduler."""
from pathlib import Path
import re
import sys
import yaml

root = Path(__file__).resolve().parents[1] / "ledger"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, names, context):
    require(isinstance(obj, dict), f"{context} needs a mapping")
    for name in names.split():
        require(name in obj, f"{context} missing {name}")


def index(items, names, kind):
    result = {}
    require(isinstance(items, list), f"{kind} must be a list")
    for item in items:
        fields(item, names, kind)
        key = item["id"]
        require(isinstance(key, str) and re.fullmatch("[a-z0-9][a-z0-9-]*",key), f"Invalid {kind} ID")
        require(key not in result, f"Duplicate {key}")
        result[key] = item
    return result


def refs(values, targets, context):
    require(isinstance(values, list), f"{context} needs a list")
    for value in values:
        require(value in targets, f"{context} references unknown {value}")
    require(len(set(values)) == len(values), f"Duplicate reference in {context}")


def check(folder):
    data = yaml.safe_load((folder / "research_questions.yaml").read_text())
    fields(data, "research_questions hypotheses", "index")
    questions = index(data["research_questions"], "id question experiments", "questions")
    hypotheses = index(data["hypotheses"], "id statement research_questions status evidence_notes", "hypotheses")
    for key, h in hypotheses.items():
        refs(h["research_questions"], questions, key)
    experiments = {}
    attempts = []
    for path in sorted(folder.glob("*.yaml")):
        if path.stem in ("research_questions", "inputs"):
            continue
        e = yaml.safe_load(path.read_text())
        fields(e, "id title status module motivation design artifacts findings runs", path.name)
        require(e["id"] == path.stem, f"Wrong ID in {path}")
        require(all(e[k] for k in ("title", "module", "motivation")), f"Incomplete {path.name}")
        fields(e["design"], "protocol baselines metrics seeds", path.name)
        if e.get("kind") == "exploratory":
            require(e.get("uncertainty"), f"Missing uncertainty in {path}")
        require(isinstance(e["runs"], list), f"Invalid runs in {path}")
        attempts.extend(e["runs"])
        experiments[path.stem] = e
    linked = set()
    for key, q in questions.items():
        refs(q["experiments"], experiments, key)
        linked.update(q["experiments"])
    for key, e in experiments.items():
        require(key in linked, f"Unindexed experiment {key}")
        refs(e.get("follow_up_experiments", []), experiments, key)
    runs = index(attempts, "id status seed code_commit code_snapshot slurm_job_id resource_request gpu_allocation measured_usage metrics_artifact", "runs")
    for key, r in runs.items():
        sha = r["code_commit"]
        require(re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", str(sha)), f"Invalid commit in {key}")
        require(Path(str(r["code_snapshot"])).name == sha, f"Snapshot mismatch in {key}")
        if r["status"] not in ("prepared", "rejected", "withdrawn"):
            require(r["slurm_job_id"], f"Missing job ID in {key}")
    print(f"{len(questions)} questions, {len(hypotheses)} hypotheses, {len(experiments)} experiments, {len(runs)} runs")


if __name__ == "__main__":
    try:
        check(root)
    except (ValueError, TypeError, OSError, yaml.YAMLError) as exc:
        sys.exit(str(exc))
