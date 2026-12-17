#!/usr/bin/env bash
# Remove merged, clean worktrees under .claude/worktrees/ and their branches,
# delete other local branches already merged into origin/main, and
# fast-forward main. Prints keep / remove / delete for every item.
#
# Usage: scripts/clean_worktrees.sh [--dry-run]
#
# A worktree is removed only if ALL hold:
#   - its branch is an ancestor of origin/main (merged)
#   - `git status --porcelain` in it is empty
#   - its folder exists on this machine (never pruned: paths are Mac paths
#     and look missing from sandboxes)
#   - it is not locked by a live process (lock reason "pid N": if N is dead
#     the lock is removed; a lock with no pid is left alone)
#
# Written for bash 3.2 (macOS default): no associative arrays or mapfile.

set -u

DRY=0
case "${1:-}" in
  --dry-run|-n) DRY=1 ;;
  "") ;;
  -h|--help) sed -n '2,17p' "$0"; exit 0 ;;
  *) echo "usage: $0 [--dry-run]" >&2; exit 2 ;;
esac

say() { printf '%-8s %s\n' "$1" "$2"; }
run() {
  # run a mutating command, or show it in dry-run mode
  if [ "$DRY" = 1 ]; then return 0; fi
  "$@"
}

# The checkout we were started from: never remove it from under the caller.
START_TOP=$(git rev-parse --show-toplevel 2>/dev/null) || {
  echo "not inside a git repository" >&2; exit 1; }

MAIN=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
[ -n "$MAIN" ] && cd "$MAIN" || { echo "cannot find main checkout" >&2; exit 1; }
[ "$DRY" = 1 ] && echo "(dry run: nothing will be changed)"
echo "main checkout: $MAIN"

if ! git fetch --prune -q origin; then
  echo "git fetch --prune origin failed; stopping" >&2
  exit 1
fi
git rev-parse -q --verify refs/remotes/origin/main >/dev/null || {
  echo "origin/main not found" >&2; exit 1; }

PREFIX="$MAIN/.claude/worktrees/"
TMP=$(mktemp -d "${TMPDIR:-/tmp}/clean_worktrees.XXXXXX")
trap 'rm -rf "$TMP"' EXIT

# Branches removed (or that would be) in the worktree pass, one per line.
: > "$TMP/handled"

merged() { git merge-base --is-ancestor "refs/heads/$1" refs/remotes/origin/main 2>/dev/null; }

# Echo the pid in a lock reason, or nothing.
lock_pid() { printf '%s\n' "$1" | sed -n 's/.*pid[ :=]*\([0-9][0-9]*\).*/\1/p' | head -n 1; }

pid_alive() {
  kill -0 "$1" 2>/dev/null && return 0
  # kill -0 also fails with EPERM for another user's live process
  ps -p "$1" >/dev/null 2>&1
}

handle_worktree() {
  # $1 path, $2 branch (empty if detached), $3 locked (0/1), $4 lock reason
  wt=$1; br=$2; locked=$3; reason=$4
  name=${wt#"$PREFIX"}

  if [ "$wt" = "$START_TOP" ]; then
    say keep "$name: this script is running in it"; return; fi
  if [ ! -d "$wt" ]; then
    say keep "$name: folder not on this machine (not pruned)"; return; fi
  if [ -z "$br" ]; then
    say keep "$name: detached HEAD, no branch"; return; fi
  if ! merged "$br"; then
    say keep "$name: $br not merged into origin/main"; return; fi
  if [ -n "$(git -C "$wt" status --porcelain 2>/dev/null)" ]; then
    say keep "$name: uncommitted changes"; return; fi

  if [ "$locked" = 1 ]; then
    pid=$(lock_pid "$reason")
    if [ -z "$pid" ]; then
      say keep "$name: locked, no pid in reason (${reason:-none})"; return; fi
    if pid_alive "$pid"; then
      say keep "$name: locked by live pid $pid"; return; fi
    say unlock "$name: lock pid $pid is dead"
    run git worktree unlock "$wt" || { say keep "$name: unlock failed"; return; }
  fi

  say remove "$name (branch $br merged, clean)"
  if ! run git worktree remove "$wt"; then
    say keep "$name: git worktree remove failed"; return; fi
  say delete "branch $br"
  run git branch -D -q "$br" || say keep "branch $br: delete failed"
  echo "$br" >> "$TMP/handled"
}

# Pass 1: worktrees under .claude/worktrees/
git worktree list --porcelain > "$TMP/list"
echo >> "$TMP/list"   # make sure the last record ends with a blank line
wt=""; br=""; locked=0; reason=""
while IFS= read -r line; do
  case "$line" in
    "worktree "*) wt=${line#worktree }; br=""; locked=0; reason="" ;;
    "branch refs/heads/"*) br=${line#branch refs/heads/} ;;
    "locked") locked=1 ;;
    "locked "*) locked=1; reason=${line#locked } ;;
    "")
      if [ -n "$wt" ]; then
        case "$wt" in "$PREFIX"*) handle_worktree "$wt" "$br" "$locked" "$reason" ;; esac
      fi
      wt="" ;;
  esac
done < "$TMP/list"

# Pass 2: local branches merged into origin/main with no worktree.
git worktree list --porcelain | sed -n 's/^branch refs\/heads\///p' > "$TMP/checked_out"
git for-each-ref --format='%(refname:short)' refs/heads > "$TMP/branches"
while IFS= read -r b; do
  [ "$b" = main ] && continue
  grep -qxF "$b" "$TMP/handled" && continue
  grep -qxF "$b" "$TMP/checked_out" && continue
  if merged "$b"; then
    say delete "branch $b (merged, no worktree)"
    run git branch -D -q "$b" || say keep "branch $b: delete failed"
  else
    say keep "branch $b: not merged into origin/main"
  fi
done < "$TMP/branches"

# Pass 3: fast-forward main if the main checkout is on it.
if [ "$(git symbolic-ref -q --short HEAD)" = main ]; then
  if [ "$(git rev-parse HEAD)" = "$(git rev-parse refs/remotes/origin/main)" ]; then
    say keep "main: already at origin/main"
  elif [ "$DRY" = 1 ]; then
    if git merge-base --is-ancestor HEAD refs/remotes/origin/main; then
      say ff "main -> origin/main (would fast-forward)"
    else
      say keep "main: diverged from origin/main, cannot fast-forward"
    fi
  elif git merge --ff-only -q refs/remotes/origin/main; then
    say ff "main -> origin/main"
  else
    say keep "main: fast-forward failed (diverged or local changes)"
  fi
else
  say keep "main checkout is not on main; not fast-forwarded"
fi
