#!/bin/bash

trap popd EXIT
pushd $PWD
cd $(dirname "$0")

# Remove any local branches that are ancestors of main (redundant numbered branches)
# This must happen before git stash to ensure a clean working tree
for branch in $(git branch --list '[0-9]*' | tr -d '* '); do
    if git merge-base --is-ancestor "$branch" main 2>/dev/null; then
        echo "Removing redundant branch: $branch"
        git branch -D "$branch"
    fi
done

git stash
git checkout -b $(date +%s)

