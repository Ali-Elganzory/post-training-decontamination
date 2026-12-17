#!/usr/bin/env bash
# Export committed bytes only, including locally available pinned Git submodules.
set -euo pipefail
umask 077
source "$(dirname -- "$0")/../configs/workspace-env.sh"
cd "$HIWI_ROOT"
sha=$(git rev-parse --verify --end-of-options "${1:-HEAD}^{commit}")
mkdir -p "$HIWI_SNAPSHOTS"
dest="$HIWI_SNAPSHOTS/$sha"
exec 9>"$HIWI_SNAPSHOTS/.lock"
flock 9
if [[ -d "$dest" && ! -L "$dest" && -f "$dest/.snapshot-commit" && $(<"$dest/.snapshot-commit") == "$sha" ]]; then
    printf '%s\n' "$dest"
    exit 0
fi
[[ ! -e "$dest" && ! -L "$dest" ]] || { echo "Unexpected snapshot destination" >&2; exit 1; }
tmp=$(mktemp -d "$HIWI_SNAPSHOTS/.build-XXXXXXXX")
trap 'if [[ -d $tmp ]]; then chmod -R u+w "$tmp"; rm -rf -- "$tmp"; fi' EXIT
python3 - "$sha" "$tmp" <<'PY'
from pathlib import Path
import os, subprocess as sp, sys

def git(repo, *args):
    return sp.check_output(["git", "-C", repo, *args])

def export(repo, revision, dest):
    if Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").strip())).resolve() != repo.resolve():
        raise SystemExit(f"Initialize pinned submodule at {repo} before staging")
    entries = git(repo, "ls-tree", "-rz", revision)
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = os.fsdecode(name)
        path = dest/name
        path.parent.mkdir(parents=True, exist_ok=True)
        if kind == "commit":
            path.mkdir()
            export(repo/name, oid, path)
        elif mode == "120000":
            target = Path(os.fsdecode(git(repo, "cat-file", "blob", oid)))
            if target.is_absolute():
                raise SystemExit(f"Absolute link in snapshot: {name}")
            path.symlink_to(target)
        else:
            with path.open("xb") as out:
                sp.run(["git", "-C", repo, "cat-file", "blob", oid], stdout=out, check=True)
            path.chmod(0o700 if mode == "100755" else 0o600)

root = Path(sys.argv[2]).resolve()
export(Path.cwd(), sys.argv[1], root)
for path in root.rglob("*"):
    if path.is_symlink() and not path.resolve(strict=True).is_relative_to(root):
        raise SystemExit(f"Link escapes snapshot: {path}")
with (root/".snapshot-commit").open("x") as marker:
    marker.write(sys.argv[1]+"\n")
PY
chmod -R a-w "$tmp"
mv -T -- "$tmp" "$dest"
printf '%s\n' "$dest"
