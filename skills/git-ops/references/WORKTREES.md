# Worktrees

A worktree is another folder for the same repository, with its own branch. Use
a separate one for each ticket that is worked on at the same time. A single
piece of work can stay in the current folder.

When the user runs the commands, show the same details and wait for the same
approval before giving any command that creates or removes a worktree or
deletes its branch.

## Create a worktree

1. Run `git worktree list --porcelain`. If a worktree already covers the
   ticket or branch, report its folder and any uncommitted work, and ask how
   to proceed. Do not make another.
2. Work out the details:
   - **Branch.** Follow the naming rules in [Git](../SKILL.md).
   - **Folder.** Use `<repo>-worktrees/` beside the main worktree, which is
     the first one listed. Name the folder after the branch, with each slash
     changed to a hyphen. For a repository at `~/code/app`, the branch
     `issue/7-delivery-checks` goes in
     `~/code/app-worktrees/issue-7-delivery-checks`.
   - **Starting commit.** Use the intended base, which may differ from what
     the current folder has checked out. For a remote branch, say when it was
     last fetched.
   - **Setup.** A new worktree has no ignored files, such as `.venv` or
     `.env`. Take only the missing steps from the repository's setup guide.
     Leave out `git config`, because worktrees share those settings. Copy a
     file that may hold secrets only if the user agrees.
3. Show the folder, branch, starting commit, and setup steps, including any
   downloads. Wait for a yes.
4. Run `git worktree add --no-track -b <branch> <folder> <start>`. The
   `--no-track` option keeps the new branch from following its base. For a
   branch that already exists, use `git worktree add <folder> <branch>`. If the
   command fails, check whether it left the new branch behind, and report that
   before trying again.
5. Run the approved setup in the new folder. Confirm the result with
   `git worktree list`, and give the user the folder to open a session in. Tell
   them that all worktrees share one list of stashes.

Before applying or dropping a stash, confirm that it belongs to this work. It
may come from another worktree.

## Remove a worktree

1. Work from another folder of the repository. Check the worktree, and show
   the user every result, including the empty ones:
   - `git --no-optional-locks -C <folder> status --short --untracked-files=all --ignored=matching`
     lists uncommitted and ignored files. Keep every option, because a Git
     setting can hide untracked files. Git deletes hidden untracked files and
     ignored files, such as `.env`, without a warning.
   - `git -C <folder> log --oneline HEAD --not --remotes` lists commits that
     are not on a remote. Say when the remote was last fetched, because the
     list is only as current as that fetch.
   - `git worktree list` shows whether it is on a branch. If it is detached,
     no branch may hold its commits, so offer to create one first.
2. Ask whether any session still uses the folder, and wait for a yes to remove
   it. Ask for a separate yes to discard uncommitted work, and name the files.
   Ask for another to delete the branch, and name the commits that would be
   lost.
3. Repeat the checks just before removing. If anything changed, show it and ask
   again. If they list uncommitted work, do not remove the worktree until the
   user has agreed to discard it, because Git may not refuse. Run
   `git worktree remove <folder>` without `--force`. If Git refuses, stop and
   report why. Use `--force` only after the user agrees to lose the files you
   name.
4. If the user approved deleting the branch, run `git branch -d <branch>`. If
   Git refuses, report why and ask before using `-D`. Git also refuses after a
   squash merge, because the branch's own commits were never merged.
