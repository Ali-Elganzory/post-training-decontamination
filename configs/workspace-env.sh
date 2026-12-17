# Source from Bash. Set HIWI_STORAGE explicitly to override the workspace.
export HIWI_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
export HIWI_STORAGE="${HIWI_STORAGE:-$HIWI_ROOT/.storage}"
if [[ $HIWI_STORAGE != /* || $HIWI_STORAGE == / ]]; then
    echo "HIWI_STORAGE must be an absolute workspace directory" >&2
    return 1
fi
export UV_CACHE_DIR="$HIWI_STORAGE/cache/uv"
export UV_PYTHON_INSTALL_DIR="$HIWI_STORAGE/python"
export PYTHONPYCACHEPREFIX="$HIWI_STORAGE/cache/pycache"
export XDG_CACHE_HOME="$HIWI_STORAGE/cache"
export HF_HOME="$HIWI_STORAGE/cache/huggingface"
export HF_HUB_CACHE="$HF_HOME/hub"
export HF_DATASETS_CACHE="$HF_HOME/datasets"
export HF_ASSETS_CACHE="$HF_HOME/assets"
export TORCH_HOME="$HIWI_STORAGE/cache/torch"
export HIWI_RUNS="$HIWI_STORAGE/runs"
export HIWI_ASSETS="$HIWI_STORAGE/assets"
export HIWI_SNAPSHOTS="$HIWI_STORAGE/snapshots"
