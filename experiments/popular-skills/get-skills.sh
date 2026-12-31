#!/bin/sh
# Downloads the exact versions that are tested here into ./skills.
set -eu
cd "$(dirname "$0")"
if [ -e skills ]; then
  echo "skills/ already exists, nothing to do"
  exit 0
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

get() { # repo commit
  git init -q "$tmp/repo"
  git -C "$tmp/repo" fetch -q --depth 1 "https://github.com/$1" "$2"
  git -C "$tmp/repo" checkout -q FETCH_HEAD
}

mkdir "$tmp/skills"
get vercel-labs/agent-skills 18e8440f8e9eebe072fe1617bf19af957e942a97
cp -R "$tmp/repo/skills/react-best-practices" "$tmp/repo/skills/web-design-guidelines" "$tmp/skills/"
rm -rf "$tmp/repo"
get mattpocock/skills 558baad362af1352fb24c7998d758ba15ed8d581
cp -R "$tmp/repo/skills/engineering/codebase-design" "$tmp/skills/"

mv "$tmp/skills" skills
echo "Downloaded: $(ls skills | tr '\n' ' ')"
