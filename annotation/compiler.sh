# Source before vLLM starts. CUDA JIT needs a working C++ frontend.
export FLASHINFER_WORKSPACE_BASE="$HIWI_STORAGE/cache/flashinfer"
if [[ -z ${NVCC_CCBIN:-} ]]; then
    NVCC_CCBIN=$(command -v "${CXX:-g++}")
    export NVCC_CCBIN
fi
export CXX="${CXX:-$NVCC_CCBIN}"
compiler_probe() (
    set -eu
    local dir nvcc
    dir=$(mktemp -d)
    trap 'rm -f "$dir/check.cu" "$dir/check.o"; rmdir "$dir"' EXIT
    nvcc=${FLASHINFER_NVCC:-${CUDA_HOME:-/usr/local/cuda}/bin/nvcc}
    if [[ ! -x "$nvcc" ]]; then nvcc=$(command -v nvcc); fi
    printf '#include <vector>\n__global__ void check() {}\n' > "$dir/check.cu"
    echo "CUDA host compiler: $NVCC_CCBIN"
    "$nvcc" -arch=sm_89 -c "$dir/check.cu" -o "$dir/check.o"
)
compiler_probe
