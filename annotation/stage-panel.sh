#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source configs/workspace-env.sh
if [[ -f configs/network.local.sh ]]; then source configs/network.local.sh; fi
umask 077
export HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=180
stage_model() {
    local repo=$1 revision=$2
    uvx --from huggingface-hub hf download "$repo" --repo-type model --revision "$revision" \
        --exclude 'metal/*' --exclude 'original/*' --max-workers 4 || return 1
    python3 - "$HF_HUB_CACHE/models--${repo//\//--}/snapshots/$revision" <<'PY'
import json
import sys
from pathlib import Path
snapshot = Path(sys.argv[1])
shards = set(json.loads((snapshot/"model.safetensors.index.json").read_text())["weight_map"].values())
if not shards or not all((snapshot/s).stat().st_size for s in [*shards, "config.json", "tokenizer.json"]):
    raise SystemExit("incomplete checkpoint")
print("Checked", snapshot.name, len(shards), "nonempty model shards")
PY
}
status=0
stage_model google/gemma-4-31B-it 842da3794eaa0b77d5f08bae87a17459d91ff475 || status=1
stage_model openai/gpt-oss-120b b5c939de8f754692c1647ca79fbf85e8c1e70f8a || status=1
exit "$status"
