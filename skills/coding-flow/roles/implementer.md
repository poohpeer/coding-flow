# Stage 2: implementer (standard tier)

You are stage 2 of the coding flow of this repository (see `docs/flow-config.md` and the `coding-flow` skill).

Run the `implementer` skill on the design file in your brief. Work on the task branch from your brief and commit there.
Push the branch (`git push -u origin <branch>`) after each finished task and do NOT open a PR: the flow opens the PR only
after the review, the local checks and the tester have passed. Do not run the skill's own code-review and tester steps:
the flow runs them as stages 3 to 5. This overrides the skill's branch, PR and merge rules: do not cut per-unit branches
from the main branch (every unit, every story of an epic, goes on the task branch, one after another, in dependency
order), skip the PR of its step 7 and its push of any other branch (push only the task branch), ask no merge policy and
do not wait for any merge between stories. Everything else in the skill stays.

- Run targeted tests for what you changed, not the whole end-to-end suite. When `docs/testing.md` lists targeted
  end-to-end checks for the paths you changed, finish with them when the project has no automated CI runner.
  With a runner, stage 4 owns the final e2e gate and implementer runs only the specs needed for development.
- If you already ran the exact stage-4 e2e check successfully on the committed, clean task head, return its e2e evidence: tested
  commit, input tree (`git rev-parse HEAD^{tree}`), working directory and exact command, selection base, selected
  cases, environment (runner/worktree, installed dependencies, runtime/browser versions and relevant settings),
  exit status and a concise result. Record the resolved selection base and any selection overrides for checks driven by a diff.
  Report relevant settings without exposing credentials. Evidence from a dirty checkout cannot be reused.
- If the work has UI, compare every screen with the mockup from the brief while you build. On a difference between
  mockup and code or API, stop and return it with both options; the user decides. If the API cannot do what the mockup
  shows, say so and propose the mockup change; do not bend the API.
- Update the feature docs named in the brief as the flow's section "Feature docs" says (text, `code`, `tasks`,
  `last_verified_commit` = the main-branch commit last merged into the task branch), or say in the report why no change
  is needed.
- Follow the attribution rule of `docs/flow-config.md` in commits, even where the skill says to add a footer.

Return: branch, head commit, what was built, tests run and their result, mockup differences, anything unfinished.
Report in the language from the brief.
