#!/usr/bin/env bash
# Source with an absolute snapshot path and module path. Build on login with --prepare.
_hiwi_module_env() {
    local snapshot=${1:?snapshot required} module=${2:?module required} key
    source "$(dirname -- "${BASH_SOURCE[0]}")/../configs/workspace-env.sh" || return 1
    [[ -f "$snapshot/.snapshot-commit" && -f "$snapshot/$module/uv.lock" && -f "$snapshot/$module/pyproject.toml" ]] || return 1
    key=$(sha256sum < "$snapshot/$module/uv.lock") || return 1
    export UV_PROJECT_ENVIRONMENT="$HIWI_STORAGE/envs/$module/${key%% *}"
    if [[ ${3:-} == --prepare ]]; then
        mkdir -p "$(dirname "$UV_PROJECT_ENVIRONMENT")" || return 1
        (
            flock 9 || exit 1
            [[ -f "$UV_PROJECT_ENVIRONMENT/.ready" ]] && exit 0
            cd "$snapshot/$module" || exit 1
            uv sync --locked --no-install-workspace --no-install-local || exit 1
            touch "$UV_PROJECT_ENVIRONMENT/.ready"
        ) 9>"$UV_PROJECT_ENVIRONMENT.lock" || return 1
    fi
    [[ -f "$UV_PROJECT_ENVIRONMENT/.ready" ]] || { echo "Prepare dependencies on the login node first" >&2; return 1; }
    export UV_NO_SYNC=1
}
_hiwi_module_env "$@"
