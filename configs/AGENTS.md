# Cluster operations

Read clusters.yaml before each submission. Recheck mutable facts with sinfo, scontrol show partition and sacctmgr show assoc/qos, update verification dates and tell the user about changes. Null means unknown unless the user explicitly approves an uncapped partition. No partition is available to this project without approval and a cap decision.

Use job names beginning with the exact prefix in clusters.yaml. Check squeue --me -r -h -o '%j|%P|%T|%D|%b|%R' and filter the first field by prefix. Account for all project allocations and queued requests that can overlap, including arrays. Serialize submissions and use dependencies or array throttles to prevent races. Do not charge unrelated jobs to project caps. Scheduler association and QoS limits apply across projects. Report scheduler blocks without lowering the approved project budget.

Before staging, source configs/workspace-env.sh and check workspace usage and quota with du or the cluster quota tools. Do not infer the available budget from df. Stage dependencies and assets on the login node. Use uvx --from huggingface-hub hf download with --revision set to a full commit and the correct repository type. Use HF_HUB_CACHE without --local-dir, load by ID and revision, and record type, ID, revision and location. Keep tokens out of Git, logs and records. Confirm upload destination and visibility unless already authorized.

Pilot where runtime, memory, throughput or I/O measurements will inform sizing. Minimize CPU and host memory with headroom for peaks. Use node-local scratch for heavy I/O when useful and copy durable outputs back before allocation ends. Log hardware evidence in hardware-incidents.yaml, distinguishing single observations from recurring issues. Never infer node internet access from login node connectivity.

The live clusters.yaml and hardware-incidents.yaml are local and ignored by Git. Never overwrite them with examples. For a fresh clone copy the example files and populate verified values. Archive the exact site settings used by each job in its private run directory, keeping the portable experiment configuration in Git. Missing site configuration means no submission.

For authorized model, dataset and dependency downloads, fix routine script or connectivity failures and resume or restart without asking again. Check for an active transfer and reuse the pinned cache first. Preserve failed attempts and avoid repeating an unchanged failure. This does not authorize new destinations, changed inputs or additional GPU allocations.
