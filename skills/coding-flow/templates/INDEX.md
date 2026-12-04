# Docs index: start here

The knowledge base of this project for people and agents. Read this page and the doc of the feature before exploring the
code; open the code only for what the doc does not answer or for what changed after it.

## How to use

1. Find the feature below and open its doc. The header of every doc (YAML front matter) has `summary`, `code` (where the
   feature lives), `tasks` (tracker keys) and `last_verified_commit`: the commit **of the main branch** at which the doc
   matched the code.
2. See what changed since then: `git log --oneline <last_verified_commit>..HEAD -- <paths from code>`. If nothing
   changed, trust the doc; if something did, read those changes, not the whole area.
3. When the work changes behavior a doc describes (or adds a feature), update the doc on the same branch: the text,
   `code`, `tasks`, and `last_verified_commit` set to the main-branch commit last merged into the branch
   (`git rev-parse --short origin/main` after merging the fresh main branch). Never a commit of the branch itself: with
   squash merges it does not exist in the main history. A new feature gets a new doc and a row here.

What is **not** the knowledge base: `docs/tasks/` (designs, plans, `progress.md`, test reports) is the history of how a
change was made. Use it for the "why" of a past decision, never as the description of the current behavior.

## Features

| Doc | What it covers | Code | Tasks |
|---|---|---|---|
| [example-feature](example-feature.md) | One line on what the feature does. | `src/example/` | T-1 |

## Project-wide docs

| Doc | What it covers |
|---|---|
| [testing](testing.md) | Test layers, CI policy and the local pre-push checks the flow runs. |
| [flow-config](flow-config.md) | Settings of the coding flow. |
