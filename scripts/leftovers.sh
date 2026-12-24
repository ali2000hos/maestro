#!/usr/bin/env sh
# Read-only inventory. Usage: sh leftovers.sh [repo-path] [base-branch]
# Default to the invoking worktree's HEAD, resolved once for all comparisons.
set -eu
export GIT_OPTIONAL_LOCKS=0
CDPATH=''
repo=${1:-.}
cd -- "$repo" || exit 1
top=$(git rev-parse --show-toplevel)
base=${2:-$(git symbolic-ref --quiet --short HEAD || echo HEAD)}
case "$base" in
  HEAD) ref=HEAD ;;
  *) ref="refs/heads/$base"
     if ! git show-ref --verify --quiet "$ref"; then ref="refs/remotes/$base"; fi ;;
esac
oid=$(git rev-parse --verify --quiet "$ref^{commit}") || {
  echo "error: no committed base branch: $base" >&2
  exit 1
}
printf 'repository: %s\nbase: %s (%s)\n' "$top" "$base" "$oid"
echo "== worktrees (path | branch | status | commits not in base | size) =="
trees=$(git -c core.quotePath=false worktree list --porcelain)
printf '%s\n' "$trees" | while IFS= read -r line; do
  case "$line" in 'worktree '*) wt=${line#worktree } ;; *) continue ;; esac
  if [ ! -d "$wt" ] || [ ! -e "$wt/.git" ]; then
    printf '%s | unknown (missing or inaccessible worktree)\n' "$wt"
    continue
  fi
  br=$(git -C "$wt" rev-parse --abbrev-ref HEAD 2>/dev/null || echo unknown)
  if changes=$(git -C "$wt" status --porcelain --untracked-files=normal 2>/dev/null); then
    if [ -n "$changes" ]; then state=dirty; else state=clean; fi
  else
    state=unknown
  fi
  ahead=$(git -C "$wt" rev-list --count "$oid..HEAD" 2>/dev/null || echo unknown)
  size=$(du -sh "$wt" 2>/dev/null || echo unknown)
  printf '%s | %s | %s | %s | %s\n' "$wt" "$br" "$state" "$ahead" "${size%%[[:space:]]*}"
done

echo "== merged local branches (excluding base and checked-out branches) =="
merged=$(git for-each-ref --merged="$oid" --format='%(refname) %(worktreepath)' refs/heads)
printf '%s\n' "$merged" | awk -v base="$ref" 'NF==1 && $1!=base {print substr($1,12); n++} END{if(!n) print "(none)"}'
echo "== unmerged local branches (keep) =="
git for-each-ref --no-merged="$oid" --format='%(refname:short) | %(committerdate:short)' refs/heads
echo "== local branches without a configured upstream =="
git for-each-ref refs/heads --format='%(refname:short) %(upstream:short)' | awk 'NF==1{print $1; n++} END{if(!n) print "(none)"}'

echo "== possible related processes (PID | elapsed | program, arguments omitted) =="
# Match internally. Arguments may contain credentials, so only the program name is printed.
# The path counts when it ends there or continues with "/", so /repo-old does not match /repo.
pids=$(ps -eo pid,command 2>/dev/null | REPO_PATH="$top" awk '
  /leftovers[.]sh/ {next}
  { p = ENVIRON["REPO_PATH"]; s = $0
    while ((i = index(s, p)) > 0) {
      c = substr(s, i + length(p), 1)
      if (c == "/" || c == " " || c == "") { print $1; break }
      s = substr(s, i + length(p))
    } }')
shown=0
for pid in $pids; do
  info=$(ps -o etime=,comm= -p "$pid" 2>/dev/null) || continue
  [ -n "$info" ] || continue
  set -- $info
  etime=$1; shift
  printf '%s | %s | %s\n' "$pid" "$etime" "$*"
  shown=1
done
[ "$shown" -eq 1 ] || echo "(none detected or process list unavailable)"
echo "Matches do not establish ownership. Relative paths may be missed."
echo "Check ignored files, locks, ownership and authorization before any cleanup."
