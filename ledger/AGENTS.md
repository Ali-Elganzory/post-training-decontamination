# Research records

Use stable lowercase IDs such as rq-001, h-001 and exp-001. Keep research_questions.yaml as the index. Each question has id, question and experiments. An experiment may address several questions. Each hypothesis has id, statement, research_questions, status and evidence_notes citing run IDs. Preserve original wording. Append changes to revisions with date, reason and revised wording. Keep proposals separate from agreed designs.

1. Copy templates/experiment.yaml to ledger/<id>.yaml. Link it from the index. Record motivation, module, design, sources, comparison criteria and budget. Explorations identify the uncertainty. Add concrete follow-ups by ID and link them to their own questions. Leave findings null until evidence exists.
2. Commit and push code, configuration, launch scripts and module locks. Prepare the snapshot from that hash. In a separate checkpoint append templates/run.yaml under runs before submission. This two-commit sequence avoids requiring a commit to contain its own hash. Use one immutable ID per attempt and a distinct output directory. Describe the approved allocation separately from what Slurm grants.
3. After acceptance, immediately add the Slurm ID as a string and record monitor ID when available. Preserve rejected submissions and failures. Reconcile requests, actual allocations, timestamps, state and measured usage against sacct and logs. Record missing measurements as null. Never substitute allocated resources for measured utilization.
4. Save artifact paths relative to project storage or stable URLs and checksums for key results. Document settings, sources, seeds, interpretation, limitations, null and negative results. Update hypothesis evidence and cross-links. Commit and push the verified checkpoint. Run tools/check_ledger.py before committing.
5. Retain snapshots referenced by open runs or queued/running jobs. Only remove verified unreferenced snapshots after reconciling the queue with the ledger. Preserve the commit, locks and artifact manifest for reconstruction.

Keep inputs.yaml for provenance and usage restrictions. Keep bulk reviews and per-pair observations in access-controlled storage, linked by immutable revision. Do not copy evaluation text into the ledger.

The parent repository is public. Review every field for disclosure before pushing. Use workspace-relative paths, redact private host/account details and keep raw scheduler dumps and sensitive identifiers in the corresponding restricted run manifest. Do not publish private links or dataset contents.
