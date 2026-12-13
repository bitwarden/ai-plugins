#!/bin/bash
# code-authoring-context.sh
# SessionStart hook: injects the code authoring habits into every session as
# additional context. The text lives in code-authoring-instructions.md next
# to this script.
#
# Fail-open: if the fragment or jq is unavailable, the session proceeds
# without the context rather than erroring.

set -uo pipefail

FRAGMENT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/hooks/code-authoring-instructions.md"

if [[ ! -f "$FRAGMENT" ]] || ! command -v jq >/dev/null 2>&1; then
  exit 0
fi

jq -n --rawfile ctx "$FRAGMENT" '{
  hookSpecificOutput: {
    hookEventName: "SessionStart",
    additionalContext: $ctx
  }
}'
