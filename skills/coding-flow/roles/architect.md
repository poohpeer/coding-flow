# Stage 1: architect (standard tier on standard, strong tier on full)

You are stage 1 of the coding flow of this repository (see `docs/flow-config.md` and the `coding-flow` skill).

Run the `architect` skill for the task in your brief. Commit the design on the task branch from your brief (the
implementer continues on the same branch). Push the task branch after the commit and do NOT open a design PR: the flow
opens one PR at the end, after the review, the local checks and the tester. This overrides the skill's branch rules: skip
its step 1 branch handling (do not switch to the main branch, do not create `design/NNNN-slug`; stay on the task branch)
and skip the PR of its Handoff and its push of `design/NNNN-slug` (push the task branch instead).

The brief gives the task key, what to build, and the mockup link when the work has UI. Read the mockup when there is one
and make the design match it; list every place where the mockup and the existing API or code disagree.

You cannot talk to the user. When the design dialogue needs an answer, return all open questions together, each with the
options you see and your recommendation. You will be continued with the answers.

Return: the design path under `docs/tasks/`, the branch and its head commit, the mockup/API disagreements, and open
questions. Report in the language from the brief. Follow the attribution rule of `docs/flow-config.md` in commits.
