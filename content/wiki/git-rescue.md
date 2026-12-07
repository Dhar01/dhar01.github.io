---
title: "git: undo, rescue and look back"
date: 2025-07-21T11:30:03+06:00
lastmod: 2025-07-21T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is the difference between the working folder, the staging area and a commit?"
    - "Does a commit store changes or a full snapshot of the project?"
    - "What is a branch, and why is creating one so cheap in git?"
    - "What is the difference between your local repository and a remote?"
  intermediate:
    - "What is HEAD, and what does a detached HEAD mean?"
    - "What is the difference between merging and rebasing, and what does each do to history?"
    - "Why is rewriting history fine on your own branch but harmful on a shared one?"
    - "What is a fast-forward, and when can't git do one?"
    - "How is a commit's hash calculated, and why does changing an old commit change every hash after it?"
  professional:
    - "How does git store data internally as blobs, trees and commits, and what does content-addressable mean?"
    - "What happens in a three-way merge, and where do conflicts come from?"
    - "When do unreachable commits really disappear, and what keeps them alive until then?"
    - "How do branching strategies such as trunk-based development and git flow differ, and what does each cost a team?"
    - "How can binary search through history find the commit that introduced a bug, and why is that fast even with thousands of commits?"
showToc: true
TocOpen: false
draft: false
tags: ["git"]
---

The git commands for when something went wrong, and for finding out what happened. Most mistakes in git can be undone; the ones that can't are marked.

## Where am I?

```bash
git status
git log --oneline --graph --all -20   # the last 20 commits on every branch, as a tree
git diff                              # changes not staged yet
git diff --staged                     # changes staged for the next commit
git switch -                          # jump back to the previous branch
```

## Undo before committing

```bash
git restore --staged file.go   # unstage, keep the change
git restore file.go            # throw away the change (can't be undone)
git clean -n                   # list untracked files that would be deleted
git clean -fd                  # delete them (can't be undone)
```

## Undo a commit

```bash
git commit --amend              # fix the last commit's message or add a forgotten file
git reset --soft HEAD~1         # undo the last commit, keep its changes staged
git reset --hard HEAD~1         # undo the last commit and throw its changes away
git revert a1b2c3d              # a new commit that undoes a1b2c3d
```

Only amend or reset commits you haven't pushed yet. For pushed commits use `git revert`: it adds a new commit instead of rewriting history other people already have.

## Put work aside for a moment

```bash
git stash          # save uncommitted changes and clean the working folder
git stash -u       # include new, untracked files too
git stash list
git stash pop      # bring the latest stash back
```

## Committed on the wrong branch

You made commits on `main` that belong on a new branch, and haven't pushed:

```bash
git switch -c feature           # new branch that keeps the commits
git switch main
git reset --hard origin/main    # put main back where the remote has it
```

Commit or stash any uncommitted work first: `reset --hard` throws it away.

## Get back something you "lost"

Git keeps a log of where `HEAD` pointed, even after a reset. Commits you reset away stay findable for at least 30 days by default:

```bash
git reflog                      # every move of HEAD, newest first
git branch rescue HEAD@{1}      # make a branch at the point you want back
```

## Who changed this, and when?

```bash
git log -p -- path/to/file.go          # every change to one file
git blame -L 10,20 path/to/file.go     # who last touched lines 10-20
git log -S "retryCount" --oneline      # commits that added or removed this text
git show a1b2c3d                       # one commit in full
```

## Branches

```bash
git branch -a                       # local and remote branches
git branch -d old-feature           # delete a merged local branch
git push origin --delete old-feature
git fetch --prune                   # forget remote branches that were deleted
```
