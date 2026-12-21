#!/usr/bin/env sh
# List what an orchestrated run may have left behind in a git repository.
# Read-only: this script deletes nothing and stops nothing.
#
# Usage: sh leftovers.sh [repo-path] [base-branch]
#   repo-path    defaults to the current directory
#   base-branch  defaults to the current branch of the main worktree

repo="${1:-.}"
cd "$repo" 2>/dev/null || { echo "error: cannot open $repo" >&2; exit 1; }
git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository: $repo" >&2; exit 1; }

top="$(git rev-parse --show-toplevel)"
base="${2:-$(git rev-parse --abbrev-ref HEAD)}"
git rev-parse --verify --quiet "$base" >/dev/null || { echo "error: no such branch: $base" >&2; exit 1; }

echo "repository: $top"
echo "base branch: $base"

echo
echo "== worktrees (path | branch | uncommitted files | commits not in $base | size) =="
git worktree list --porcelain | awk '/^worktree /{print substr($0,10)}' | while IFS= read -r wt; do
  [ -d "$wt" ] || { echo "$wt | (missing on disk: run 'git worktree prune' after checking)"; continue; }
  br="$(git -C "$wt" rev-parse --abbrev-ref HEAD 2>/dev/null)"
  dirty="$(git -C "$wt" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
  ahead="$(git -C "$wt" rev-list --count "$base..HEAD" 2>/dev/null || echo '?')"
  size="$(du -sh "$wt" 2>/dev/null | cut -f1)"
  echo "$wt | $br | $dirty | $ahead | $size"
done

echo
echo "== local branches already merged into $base (candidates for removal) =="
git branch --merged "$base" --format='%(refname:short)' | grep -v -x "$base" || echo "(none)"

echo
echo "== local branches NOT merged into $base (keep; report to the user) =="
git branch --no-merged "$base" --format='%(refname:short) | last commit %(committerdate:short) | %(subject)' || true
[ -z "$(git branch --no-merged "$base" --format='%(refname:short)')" ] && echo "(none)"

echo
echo "== local branches with no upstream (exist only on this machine) =="
git for-each-ref refs/heads --format='%(refname:short) %(upstream:short)' | awk 'NF==1{print $1; n++} END{if(!n) print "(none)"}'

echo
echo "== processes whose command line mentions this repository =="
ps -eo pid,etime,command 2>/dev/null | grep -F "$top" | grep -v -e 'grep -F' -e 'leftovers.sh' || echo "(none found)"
echo "note: only processes that name the repository path are listed. Also check dev servers,"
echo "watchers, test loops and headless browsers this run started from a relative path."

echo
echo "Nothing was changed. Remove a worktree or branch only when it shows 0 uncommitted files"
echo "and 0 commits not in $base, and follow the host's rule on asking before deleting."
