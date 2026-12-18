# Mathematics benchmark contamination research

Read README.md and the relevant scoped instructions before changing a study. Keep durable preferences, decisions and cluster quirks in the narrowest applicable AGENTS.md or configuration. Keep research evidence in ledger/ and methodology in docs/. Tell the user when the study design, compute plan or cluster facts change.

## Research

- Record motivation before work. For a concrete study agree on the question, hypotheses where relevant, baselines, metrics and resource budget with the user before compute. Explorations need an explicit uncertainty and a linked follow-up proposal.
- Use established methods and definitions with citations. Obtain agreement before trying a labeled variation. Use invented methods or approximations only on explicit request. Preserve negative results, uncertainty, limitations and failed attempts.
- The draft annotation and audit documents are proposals. All 594 imported pairs are available for project use, including development, training, tuning and evaluation. Record reuse and keep original labels separate from project reviews. Disclose overlap when interpreting evaluation results.
- Start new experiments at seed 51. Increment for independent repeats. Preserve actual seeds and distinguish retries from repeats.
- Use the global codex-monitor skill for nonblocking jobs and automatic continuation. Save the experiment and run IDs and expected artifacts in the task. Reconcile scheduler records and outputs on completion. A notification alone is insufficient evidence of success. Maintain reusable skills for repeated work and suggest integrations when useful.

## Implementation and execution

Create a top-level module per approach or reproduction using templates/module.md as its AGENTS.md. Reuse existing code. Keep pyproject.toml and uv.lock tracked and .venv ignored in each module. Source configs/workspace-env.sh before uv or Hugging Face commands. Use uv sync --locked for development and uv run from the module or with --project. See configs/AGENTS.md and ledger/AGENTS.md before staging or submitting work.

Use FlashAttention 2 on L40S and torch.compile where supported. Record fallback reasons for SDPA, eager or disabled compilation. Record mixed settings as a comparison limitation. Resolve each inference setting from explicit user overrides, then the model card for the selected thinking mode, then the paper or report, generation_config.json, then workload defaults. Record effective values and sources. Size vLLM for lengths, layout, maximum sequences and batched tokens. Tune client concurrency using sampled running and waiting requests and recorded preemptions.

## Version control

Commit complete checkpoints with explicit pathspecs after inspecting the staged diff. Never use git commit -a, sweep in unrelated changes or force-push shared history. The public origin is Ali-Elganzory/post-training-decontamination. Check identity, visibility and the complete outgoing diff before pushing. Keep site configuration, node names, private URLs, user paths, raw logs, job identifiers that are sensitive and unpublished data out of public commits. Use a private local manifest for restricted details. Fetch first, inspect divergence and verify the remote commit after each push. Keep secrets, evaluation data, caches and heavy outputs out of Git. Do not publish or upload to another destination without authorization.

Use private copies under Ali-Elganzory for external Git submodules, including standalone upstream trials. Confirm redistribution permissions. Set origin to the private copy and upstream to the original. Record original URL and pinned revision. Push customizations to the private copy before committing the new gitlink. Commit module setup, .gitmodules and the pin together. Git submodule clones need their upstream remote restored locally.
