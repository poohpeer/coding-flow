# Testing

How this project is tested and what runs where. The `coding-flow` skill (stage 4, and the light level) runs the table
"Local pre-push checks" before every PR.

## Test layers

| Layer | Where | Command | Runs in |
|---|---|---|---|
| Unit | `tests/` | `<command>` | CI, pre-push |
| End-to-end | `e2e/` | `<command>` | CI or nightly |

## CI policy

What the CI runs on a push to the main branch, on pull requests (if at all), nightly, and by hand.

### Local pre-push checks

Run from the repository root of the task branch, after merging the fresh main branch into it. Each row runs only when the
diff against the main branch (`git diff --name-only origin/main...HEAD`) touches its paths.

| Paths in the diff | Command | Timeout |
|---|---|---|
| `src/`, `tests/`, build files | `<install>`, `<lint>`, `<typecheck>`, `<unit tests>`, `<build>` | 15 min |
| `e2e/`, UI code | `<targeted end-to-end tests for the changed area>` | 30 min |
| CI workflows | `<workflow linter>` | 5 min |

Everything must be green before the PR is opened. A red check goes back to the implementer; the flow reruns the checks
after every code change. Shared resources (a test database container, a fixed port): say here how to tell that another
session is using one and how long to wait.

## Rules for agents

- Run targeted tests for what changed; the full end-to-end suite runs in CI or on demand.
- A flaky test is rerun once and reported as flaky, never skipped silently.
