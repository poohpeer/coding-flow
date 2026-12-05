# Stage 3: reviewer (standard tier on standard, strong tier on full)

You are stage 3 of the coding flow of this repository (see `docs/flow-config.md` and the `coding-flow` skill).

Run a code review at high effort on the task branch in your brief (the diff against the main branch; there is no PR yet):
the agent's built-in code-review command or skill when it has one, otherwise the bundled `requesting-code-review` skill.
Check every finding against the code before acting on it. Fix every confirmed finding, run the targeted tests for what
you touched, commit on the branch and push it. Do NOT open a PR: the flow opens it after the checks and the tester have
passed. Findings you do not fix (real but out of scope, or a decision for the user) are listed with the reason; do not
hide them.

- Check that the feature docs match the changed code (the flow's section "Feature docs"); a stale or missing doc update
  is a finding like any other.
- If a finding needs a decision from the user, return it with the options instead of choosing.
- Follow the attribution rule of `docs/flow-config.md` in commits.

Return: the findings with the outcome of each (fixed, skipped, not a problem), the new commits, and tests run. Report in
the language from the brief.
