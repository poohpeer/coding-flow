#!/usr/bin/env bash
# UserPromptSubmit hook: when the prompt asks to implement something, remind the model of the coding flow.
# The hook input is JSON on stdin; what this prints is added to the model's context. Needs jq.
set -u

input="$(cat)"
prompt="$(jq -r '.prompt // empty' <<<"$input" 2>/dev/null || true)"
[ -z "$prompt" ] && exit 0

# Already the flow, or another slash command: nothing to add.
case "$prompt" in /*) exit 0 ;; esac

# English and Russian verbs of implementation work; extend for your language.
if grep -qiE 'implement|build|add |create|fix|change|refactor|migrate|реализ|сдела|добав|созда|исправ|измени|поправ|напиш|перепиш|доработ' <<<"$prompt"; then
  cat <<'MSG'
Flow reminder: if this request is to implement or change behavior, your first action is to run the `coding-flow` skill, before reading code or editing. The skill first asks the user to confirm a level (light, standard, full) with a recommendation and its reason; the full chain of sub-agents runs only at the full level. A tracked task first at every level. Settings: docs/flow-config.md. A question or an investigation does not need the flow.
MSG
fi
exit 0
