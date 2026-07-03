#!/usr/bin/env bash
# PostToolUse hook: after Write|Edit, lint wiki/issues/*.md pages and feed
# failures back to the model so a weak executor model can self-correct.
ROOT="/Users/hyeonjin/LLM Wiki"
payload=$(cat)
file=$(printf '%s' "$payload" | jq -r '(.tool_input.file_path // .tool_response.filePath // empty)')

case "$file" in
  */wiki/issues/*.md) ;;
  *) exit 0 ;;
esac

out=$(cd "$ROOT" && uv run python tools/lint_issue_page.py "$file" 2>&1)
code=$?

if [ "$code" -ne 0 ]; then
  esc=$(printf '%s' "$out" | jq -Rs .)
  printf '{"decision":"block","reason":%s,"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":%s}}' "$esc" "$esc"
fi
exit 0
