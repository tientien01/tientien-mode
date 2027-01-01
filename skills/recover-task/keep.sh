#!/bin/sh
# keep: put work that is not committed on a branch of its own.
#   sh keep.sh [PATH...]     PATH, from the top of the project, is left out
# The files, the index and the current branch stay as they are; nothing is pushed.
# Exit 0: kept, or nothing to keep. Exit 1: NOT kept, copy the folder instead.
# What the branch does not hold is listed: read it.

die() {
  printf 'keep: NOT kept: %s\nkeep: copy the whole folder beside itself before you go on\n' "$1" >&2
  exit 1
}

unset GIT_INDEX_FILE
top=$(git rev-parse --show-toplevel 2>/dev/null) || die "no git project here"
# Paths are read by this shell, so the folder is entered, not named.
cd "$top" || die "cannot enter the project folder"
git rev-parse -q --verify HEAD >/dev/null || die "the project has no commit yet"

n=$#
while [ "$n" -gt 0 ]; do
  set -- "$@" ":(exclude,top,literal)$1"
  shift
  n=$((n - 1))
done
for name in '.env*' '*.pem' '*.key' '*.pfx' 'id_rsa*' 'id_ed25519*' '*password*' '*passwd*' '*secret*' '*credential*'; do
  set -- "$@" ":(exclude,top,icase,glob)**/$name" ":(exclude,top,icase,glob)**/$name/**"
done
set -- "$@" ':(exclude,top,glob)**/__pycache__/**'

tmp=$(mktemp -d) || die "no temporary folder"
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
g() { git -c core.safecrlf=false -c user.name=rescue -c user.email=rescue@localhost "$@"; }

# What is staged can differ from the files: it gets a commit of its own.
parent=$(git rev-parse HEAD) || die "cannot read HEAD"
if ! git diff --cached --quiet; then
  real=$(git rev-parse --git-path index)
  GIT_INDEX_FILE=$tmp/staged
  export GIT_INDEX_FILE
  cp "$real" "$GIT_INDEX_FILE" || die "cannot copy the index"
  git diff --cached --name-only -z >"$tmp/all" || die "cannot list what is staged"
  git diff --cached --name-only -z -- . "$@" >"$tmp/fine" || die "cannot list what is staged"
  if ! cmp -s "$tmp/all" "$tmp/fine"; then
    echo 'keep: a file left out is staged too; its staged version stays in the index only'
  elif tree=$(g write-tree 2>/dev/null); then
    parent=$(g commit-tree "$tree" -p "$parent" -m 'rescue: what was staged') || die "cannot write the staged part"
  else
    echo 'keep: an open merge: the files are kept as they are, the sides of the conflict are not'
  fi
fi

GIT_INDEX_FILE=$tmp/files
export GIT_INDEX_FILE
g read-tree HEAD || die "cannot read HEAD"
g add -A -- . "$@" 2>"$tmp/error" || {
  grep -E '^(fatal|error):' "$tmp/error" >&2
  die "git could not read every file"
}
tree=$(g write-tree) || die "cannot write the files"
if [ "$tree" = "$(git rev-parse 'HEAD^{tree}')" ] && [ "$parent" = "$(git rev-parse HEAD)" ]; then
  kept=
else
  kept=$(g commit-tree "$tree" -p "$parent" -m 'rescue: work that was not committed') || die "cannot write the commit"
  branch=rescue-$(date +%Y%m%d-%H%M%S)
  git branch "$branch" "$kept" || die "cannot make the branch $branch"
fi

# The proof: what still differs between that commit and the folder is not kept.
git -c core.quotePath=false ls-files -m -d -o --exclude-standard | sort -u | grep -v '__pycache__/' >"$tmp/left"
git ls-files -s | sed -n 's/^160000 [0-9a-f]* [0-9]*	/a git project of its own, only its commit is noted: /p' >>"$tmp/left"
if [ -n "$kept" ]; then
  echo "keep: kept on branch $branch:"
  git -c core.quotePath=false diff --name-status HEAD "$kept" | sed 's/^/  /'
else
  echo 'keep: nothing to keep'
fi
if [ -s "$tmp/left" ]; then
  echo 'keep: NOT on a branch, look at each:'
  sed 's/^/  /' "$tmp/left"
fi
if [ -n "$(git ls-files -o -i --exclude-standard --directory | grep -v '__pycache__/' | head -n 1)" ]; then
  echo 'keep: files that git ignores are not kept either (git status --ignored)'
fi
