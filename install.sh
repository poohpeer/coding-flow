#!/usr/bin/env bash
# Copy the coding-flow skills into a project (or your home directory) for one agent.
#   ./install.sh <project-dir> [claude|codex|dir:<skills-dir>]
# claude -> <project>/.claude/skills (plus the Claude Code adapter's agents and hook)
# codex  -> <project>/.agents/skills (plus the Codex adapter's project roles)
# dir:X  -> <project>/X, for any other agent that reads Agent Skills from a directory
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)/skills"
proj="${1:?usage: install.sh <project-dir> [claude|codex|dir:<skills-dir>]}"
agent="${2:-claude}"
case "$agent" in
  claude) dest="$proj/.claude/skills" ;;
  codex)  dest="$proj/.agents/skills" ;;
  dir:*)  dest="$proj/${agent#dir:}" ;;
  *) echo "unknown agent: $agent" >&2; exit 2 ;;
esac
mkdir -p "$dest"
for d in "$src"/*/; do
  name="$(basename "$d")"
  if [ -e "$dest/$name" ]; then echo "skip $name: $dest/$name exists (remove it to update)"; continue; fi
  cp -R "$d" "$dest/$name"; echo "installed $name"
done
cp "$(dirname "$src")/THIRD-PARTY-NOTICES.md" "$dest/THIRD-PARTY-NOTICES-coding-flow.md"
if [ "$agent" = claude ]; then
  a="$dest/coding-flow/adapters/claude-code"
  mkdir -p "$proj/.claude/agents" "$proj/.claude/hooks"
  for f in "$a"/agents/*.md; do [ -e "$proj/.claude/agents/$(basename "$f")" ] || cp "$f" "$proj/.claude/agents/"; done
  [ -e "$proj/.claude/hooks/flow-reminder.sh" ] || cp "$a/hooks/flow-reminder.sh" "$proj/.claude/hooks/"
  echo "Claude Code: agents and hook copied; register the hook in .claude/settings.json ($a/README.md)."
elif [ "$agent" = codex ]; then
  a="$src/coding-flow/adapters/codex"
  mkdir -p "$proj/.codex/agents"
  for f in "$a"/agents/*.toml; do
    target="$proj/.codex/agents/$(basename "$f")"
    if [ ! -e "$target" ]; then
      cp "$f" "$target"
    fi
  done
  echo "Codex: named roles copied; see $dest/coding-flow/adapters/codex/README.md."
fi
echo "Done. Ask your agent: \"set up coding-flow\" to create docs/flow-config.md and the knowledge base."
