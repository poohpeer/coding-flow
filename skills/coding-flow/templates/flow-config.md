# Flow config

Settings of the `coding-flow` skill for this repository. The flow reads this file before every run; change a value here,
not in the skill.

| Setting | Value | Notes |
|---|---|---|
| Reply language | English | The language of every reply and every sub-agent report. |
| Main branch | main | The branch PRs go into. |
| Task tracker | none | `jira`, `linear`, `github-issues`, `gitlab-issues`, another tracker the agent can reach, or `none` (local list `docs/tasks/BACKLOG.md`). |
| Tracker project | - | Project key or repository, for example `PROJ` or `owner/repo`. |
| Task key pattern | `T-<n>` | How a task key looks, for example `PROJ-123`. With `none`: `T-<n>` from `docs/tasks/BACKLOG.md`. |
| Statuses | In Progress / In Review / Done | The tracker's names for these three states. |
| Design tool | none | `penpot`, `figma`, another tool the agent can reach, or `none` (screens are described in the design file). |
| Strong tier | the most capable model the agent offers | Architect and reviewer on full, second tester on risky tasks. Example: a top reasoning model at high effort. |
| Standard tier | a fast, cheaper capable model | Main session, architect and reviewer on standard, implementer, CI checks, first tester. Example: a mid-size coding model at medium effort. |
| Task branch | `<KEY>-<slug>` | Always named after the task key. |
| PR title | `<KEY>: <what changed>` | |
| CI on pull requests | no | `no`: the local stage 4 is the only gate before the PR. `yes`: also wait for the remote CI after the PR opens. |
| Attribution | none | `none`: no AI co-author lines or "generated with" footers in commits and PRs. Or the line your team wants. |
| Automated CI runner | none | Optional project command that runs all applicable routine checks on the merged tree. Exit 0 for PASS, 1 for failed checks, 2 for invalid inputs, 3 to apply the full checklist through the CI role. |
| Pre-push checks | `docs/testing.md` | The table "Local pre-push checks" there decides what stage 4 runs. |
