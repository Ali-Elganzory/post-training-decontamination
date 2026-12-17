#!/usr/bin/env bash
# Exercise the workflow in throwaway repositories without network or Slurm.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'chmod -R u+w "$tmp"; rm -rf -- "$tmp"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=Test GIT_AUTHOR_EMAIL=test@example.invalid
export GIT_COMMITTER_NAME=Test GIT_COMMITTER_EMAIL=test@example.invalid
export HIWI_STORAGE="$tmp/storage" UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never
git init -q "$tmp/sub"
echo original > "$tmp/sub/value"
git -C "$tmp/sub" add value
git -C "$tmp/sub" commit -qm pinned
git init -q "$tmp/main"
cd "$tmp/main"
mkdir configs tools ledger
cp "$root"/configs/workspace-env.sh configs/
cp "$root"/tools/{code_snapshot.sh,module_env.sh,check_ledger.py} tools/
printf 'research_questions: []\nhypotheses: []\n' > ledger/research_questions.yaml
source configs/workspace-env.sh
git -c protocol.file.allow=always submodule add -q "$tmp/sub" example/upstream
printf '[project]\nname="example"\nversion="0.1.0"\nrequires-python=">=3.10"\n' > example/pyproject.toml
uv lock --project example
echo 'print("snapshot")' > example/demo.py
git add configs tools ledger example
git commit -qm base
echo changed > example/demo.py
echo changed > example/upstream/value
snapshot=$(tools/code_snapshot.sh HEAD)
[[ "$snapshot" == "$(tools/code_snapshot.sh HEAD)" ]]
[[ "$(cat "$snapshot/example/upstream/value")" == original ]]
[[ ! -w "$snapshot/example/demo.py" && ! -w "$snapshot" ]]
source tools/module_env.sh "$snapshot" example --prepare
[[ "$(cd "$snapshot/example" && uv run --no-sync python demo.py)" == snapshot ]]
first=$UV_PROJECT_ENVIRONMENT
git add example/demo.py
git commit -qm second
second=$(tools/code_snapshot.sh HEAD)
source tools/module_env.sh "$second" example
[[ "$first" == "$UV_PROJECT_ENVIRONMENT" && "$snapshot" != "$second" ]]
ln -s /etc/passwd bad-link
git add bad-link
git commit -qm unsafe
if tools/code_snapshot.sh HEAD 2>/dev/null; then exit 1; fi
tools/check_ledger.py
echo 'id: broken' > ledger/broken.yaml
if tools/check_ledger.py 2>/dev/null; then exit 1; fi
echo 'Snapshot, lock reuse and ledger checks passed'
