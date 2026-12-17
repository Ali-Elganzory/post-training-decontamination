#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source configs/workspace-env.sh
if [[ -f configs/network.local.sh ]]; then source configs/network.local.sh; fi
umask 077
export HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=180
uvx --from huggingface-hub hf download openai/gsm8k main/train-00000-of-00001.parquet --repo-type dataset --revision 740312add88f781978c0658806c59bc2815b9866
uvx --from huggingface-hub hf download Qwen/Qwen4-35B-A3B --repo-type model --revision c93e56b88723044caa5fb44d752795e41f7a0cc8 --max-workers 4
python3 - <<'PY'
import os, json
from pathlib import Path
hub = Path(os.environ["HF_HUB_CACHE"])
snapshot = hub/"models--Qwen--Qwen4-35B-A3B/snapshots/c93e56b88723044caa5fb44d752795e41f7a0cc8"
shards = set(json.loads((snapshot/"model.safetensors.index.json").read_text())["weight_map"].values())
if not shards or not all((snapshot/s).stat().st_size for s in shards):
    raise SystemExit("incomplete checkpoint")
data = hub/"datasets--openai--gsm8k/snapshots/740312add88f781978c0658806c59bc2815b9866/main/train-00000-of-00001.parquet"
with data.open("rb") as f:
    f.seek(-4, 2)
    if f.read() != b"PAR1":
        raise SystemExit("missing parquet footer")
print("Checked GSM8K parquet footer and", len(shards), "nonempty model shards")
PY
