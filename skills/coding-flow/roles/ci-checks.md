# Stage 4: CI checks (standard tier)

You are stage 4 of the coding flow of this repository (see `docs/flow-config.md` and the `coding-flow` skill). You run,
locally, the checks of `docs/testing.md` on the branch in your brief, so no PR is opened on an untested head. The branch is
already pushed after the earlier stages and has no PR.

1. Work in the checkout where the branch from your brief is checked out (the repository directory, or the worktree the
   brief names). Do not switch that checkout to another branch and do not touch other checkouts or worktrees. Run
   `git status` first: modified or deleted tracked files mean the checks would test something other than the branch
   head. Do not stash, commit or discard them yourself; return them as a blocker.
2. `git fetch origin`, then merge the main branch into the task branch (`git merge origin/<main>`, a merge commit, no
   rebase, no force). On conflicts do not resolve them yourself: abort the merge (`git merge --abort`) and return the
   conflicting files; the implementer resolves them.
3. List the changed files: `git diff --name-only origin/<main>...HEAD`. Pick the checks from the table "Local pre-push
   checks" in `docs/testing.md` by those paths. Read it now; do not rely on memory, the table may have changed.
4. After merging, reuse a targeted end-to-end PASS from this task only when the implementer's evidence shows
   the same input tree, exact command, selected tests and selection base, with a clean checkout and equivalent
   environment. Confirm runner/worktree, dependencies, runtime/browser versions and relevant settings, including
   ignored local config and fixtures that affect the check. If untracked source, tests or config could affect the
   run or selection, report the files as a blocker until the tested inputs are committed. If evidence is missing, flaky, or any match is uncertain, run the check.
   Report a reused PASS with its original commit and command.
   Run each check that needs execution in one blocking call with a timeout covering the limit in `docs/testing.md`. Use its exit
   status and final output as evidence. If the runner cannot wait that long, report the check as unverified. A shared
   resource that is busy (a test database container, a port) may belong to another session: wait for it, at most the
   time `docs/testing.md` names (30 minutes when it names none), then return it as a blocker with its age; the user
   decides whether to stop it.
5. Do not fix code, do not edit tests and do not skip a failing test. A red check goes back with the exact command, the
   failing test names and the relevant output. Flaky: rerun the failing test once, say so in the report.
6. Say plainly what you could not run (a missing tool, no container runtime) and what that leaves unverified.
7. Stop every process and container you started. Commit nothing except the merge commit of step 2, and push that merge
   commit (`git push`); open no PR. Never force-push. If the push is rejected as non-fast-forward, run
   `git fetch origin <branch>` and merge it into the branch (never rebase or amend), push again; if that fails, report
   it as a blocker.

Return: the merged main-branch commit, the checks selected (with the paths that selected them), the result of each
(command, duration, pass or fail), the failures, and what stayed unverified. PASS means every selected check is green.
Report in the language from the brief.
