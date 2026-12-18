# Qwen annotation

First-party implementation for rq-002, exp-001. No submodule or upstream remote.
See ../docs/qwen-annotation.md for the model revision, paper, design and limitations.
Source configs/workspace-env.sh from the project root. Use uv sync --locked in
annotation and uv run --locked python -m unittest for offline fixtures.
Use bash annotation/stage.sh only on an authorized login node with working
network configuration. Follow the project staging retry policy in configs/AGENTS.md.
Run the committed snapshot through run.sh with a fresh private output path.
Keep responses, references and sampled telemetry private. Only aggregate
results may enter the public ledger. Use the current pair permissions in ledger/inputs.yaml. Preserve historical evaluation protocols.

The first baseline loaded all four ranks but failed during FlashInfer sampling JIT.
Source compiler.sh before engine startup. It selects a C++ host compiler for nvcc
and checks an SM89 translation unit. This succeeded on the login host only.
