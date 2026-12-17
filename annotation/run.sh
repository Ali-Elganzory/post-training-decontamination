#!/usr/bin/env bash
# Run only from a prepared project snapshot on a Slurm GPU allocation.
set -euo pipefail
umask 077
snapshot=${1:?snapshot}
out=${2:?fresh absolute run directory}
mode=${3:?baseline, mtp or evaluation}
: "${SLURM_JOB_ID:?Slurm required}" "${HIWI_STORAGE:?}" "${HIWI_ROOT:?}"
root=$HIWI_ROOT
source "$root/tools/module_env.sh" "$snapshot" annotation
cd "$snapshot/annotation"
[[ $out == "$HIWI_RUNS"/exp-001/* && ! -e $out ]]
mkdir -p "$out"
export HF_HUB_OFFLINE=1 UV_OFFLINE=1
nvidia-smi > "$out/devices.txt"
source ./compiler.sh
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])')
extra=()
client=()
case $mode in
 baseline) ;;
 mtp) extra+=(--speculative-config '{"method":"mtp","num_speculative_tokens":3,"index_share_for_mtp_iteration":true}');;
 evaluation) client+=(--reference "$root/rlvr-reviewed-pairs.csv");;
 *) exit 2;;
esac
setsid uv run --no-sync vllm serve Qwen/Qwen4-35B-A3B \
  --revision c93e56b88723044caa5fb44d752795e41f7a0cc8 --served-model-name annotator \
  --host 127.0.0.1 --port "$port" --tensor-parallel-size 4 --dtype bfloat16 \
  --max-model-len 8192 --max-num-seqs 32 --max-num-batched-tokens 8192 \
  --language-model-only --enable-prefix-caching --reasoning-parser qwen4 \
  --seed 51 "${extra[@]}" > "$out/server.log" 2>&1 &
server=$!
trap 'kill -TERM -- "-$server" 2>/dev/null || true' EXIT
for ((i=0;i<360;i++)); do
    kill -0 "$server"
    if curl --noproxy '*' -fs "http://127.0.0.1:$port/health" --max-time 3 >/dev/null; then
        uv run --no-sync python client.py "$out/results" --port "$port" "${client[@]}"
        exit 0
    fi
    sleep 5
done
echo "Server readiness timed out" >&2
exit 1
