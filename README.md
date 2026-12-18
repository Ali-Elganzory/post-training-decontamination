# Post-training decontamination

How can we tell when a mathematics post-training record exposes a benchmark task, answer or solution? Two problems can share a technique without exposing the same instance. A response can also reveal a protected answer even when its prompt looks unrelated.

This project studies that distinction and how to audit decisions to remove training records. The initial scope is mathematics. The annotation rubric and audit plan are drafts. The [first Qwen4 study](ledger/exp-001.yaml) reports single versus majority annotation results on the external mathematics pairs.

## Start here

| To understand | Read |
| --- | --- |
| What reviewers label and how they handle ambiguity | [Annotation guidelines](docs/annotation-guidelines.md) |
| Proposed domain policies and evaluation benchmarks | [Four-domain proposal](docs/domain-policies.md) |
| How to reuse reviews and sample an audit | [Pair reuse and corpus audits](docs/audit-and-reuse.md) |
| Proposed questions, hypotheses and links to experiments | [Research index](ledger/research_questions.yaml) |
| Evaluation data provenance and restrictions | [Input manifest](ledger/inputs.yaml) |
| Collaboration and version control | [Project conventions](AGENTS.md) |

The 594 imported RLVR pairs are reserved for external evaluation, including the original calibration split. The public repository contains a checksum and counts. Keep the underlying CSV, review text, caches and raw outputs in restricted storage.

## Record a study

1. Draft a question and its motivation in the research index. Agree on a concrete study's design and budget before using compute. For exploration, identify the uncertainty and link the next question afterward.
2. Create a module for the approach and use the [module template](templates/module.md) for its instructions. Commit the implementation, launch scripts, public settings and uv lockfile.
3. Copy the [experiment template](templates/experiment.yaml) into the ledger, link it from the index, and append a [run record](templates/run.yaml) before each attempt. Pin the earlier implementation commit. This keeps the code hash stable as the ledger changes.
4. Record the scheduler ID after acceptance, then reconcile metrics, measured costs, failures and limitations with artifacts. Update the [ledger](ledger/AGENTS.md) and push a reviewed checkpoint.

## Local setup

Use Linux with Bash, Git, Python 3.10+, PyYAML, flock and uv. Validate the ledger and exercise snapshot creation offline without cluster access.

```bash
source configs/workspace-env.sh
tools/check_ledger.py
tools/test_workflow.sh
```

Storage defaults to `.storage/` in this checkout. Set `HIWI_STORAGE` to an absolute directory before sourcing to override it. Follow the [cluster instructions](configs/AGENTS.md) to create the two untracked site files from the examples. No partition is authorized by default.

## Reproduce committed code

From the checkout on the login node, substitute the actual module name and full commit. Stage data separately and check the storage budget first.

```bash
source configs/workspace-env.sh
snapshot=$(tools/code_snapshot.sh "$commit")
source tools/module_env.sh "$snapshot" "$module" --prepare
```

Pass the resolved snapshot path, module and storage location to the job. Source the environment helper from the original checkout or source the pinned helper with `HIWI_STORAGE` already set. Launch the module from the snapshot with `uv run --no-sync`. The shared environment contains locked dependencies only. Load project and local dependency code from the snapshot, using the module's documented source paths. Modules with compiled local packages need their own pinned build step.

The snapshot tool reads committed Git blobs including initialized submodule pins, rejects links outside the snapshot, and makes the result read-only. Private submodules require separate access. Keep outputs in `$HIWI_RUNS/<experiment-id>/<run-id>/`. Keep snapshots while any open run or queued job refers to them.

## Public checkpoints

Inspect staged files and outgoing commits before publication. Use explicit paths, check the destination, and push without rewriting shared history. Private upstream copies remain private. A public submodule pin can reveal its URL and revision, so review those before adding one.
