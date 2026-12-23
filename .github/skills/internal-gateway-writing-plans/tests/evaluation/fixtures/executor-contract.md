# Executor contract extract

Test fixture. Rules of `internal-gateway-execute-plans` that this session can
read.

- Each task's declared writable paths are its perimeter. `Files likely touched`
  is not authority.
- Never stash, overwrite user work, stage, commit, create a branch, or create a
  worktree.
- New targets outside the approved plan and separate provider or destructive
  actions need their own authority.
- Apart from the retained plan in `tmp/.plans/`, `tmp/` is only for disposable
  scratch.
- Each task's required checks run before the task counts as complete. A failed or
  unavailable required check blocks whole-plan completion.
- Only checklist state and concise execution or blocker evidence may change in
  `Progress`.
- One review of the whole plan runs at the end, without a commit. Untracked files,
  deletions, and renames are part of it.
