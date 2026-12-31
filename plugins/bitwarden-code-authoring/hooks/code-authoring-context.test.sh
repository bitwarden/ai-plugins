#!/bin/bash
# code-authoring-context.test.sh
# Tests for code-authoring-context.sh.
#
# Usage: ./code-authoring-context.test.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOOK="${SCRIPT_DIR}/code-authoring-context.sh"
FRAGMENT="${SCRIPT_DIR}/code-authoring-instructions.md"
PLUGIN_ROOT="$(dirname "${SCRIPT_DIR}")"
REFERENCES="${PLUGIN_ROOT}/skills/writing-code/references"
BASH_BIN="$(command -v bash)"
# Every session pays for the context; the detail belongs in the writing-code skill.
CONTEXT_BUDGET=4000

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "${WORK_DIR}"' EXIT

PASSED=0
FAILED=0

# check <case> <command...> — passes when the command succeeds
check() {
    local name="$1"
    shift
    if "$@"; then
        echo "PASS: ${name}"
        PASSED=$((PASSED + 1))
    else
        echo "FAIL: ${name}"
        FAILED=$((FAILED + 1))
    fi
}

# carries_fragment <output> — passes when the context is the instructions file
carries_fragment() {
    jq -e --rawfile expected "${FRAGMENT}" \
        '.hookSpecificOutput.additionalContext == $expected' <<< "$1" > /dev/null
}

# fits_budget <output> — passes when the context is at most CONTEXT_BUDGET characters
fits_budget() {
    jq -e --argjson budget "${CONTEXT_BUDGET}" \
        '.hookSpecificOutput.additionalContext | length <= $budget' <<< "$1" > /dev/null
}

# habit_names <file> — prints each habit name the hook lists, without its final period
habit_names() {
    sed -n 's/^- \*\*\(.*\)\*\*.*/\1/p' "$1" | sed 's/\.$//' | sort
}

# section_names <dir> — prints each section heading in the references
section_names() {
    sed -n 's/^## //p' "$1"/*.md | sort
}

# references_match_habits — passes when each habit has exactly one section and each section a habit
references_match_habits() {
    [ -n "$(habit_names "${FRAGMENT}")" ] &&
        [ "$(habit_names "${FRAGMENT}")" = "$(section_names "${REFERENCES}")" ]
}

# names_session_start <output> — passes when the event name is SessionStart
names_session_start() {
    jq -e '.hookSpecificOutput.hookEventName == "SessionStart"' <<< "$1" > /dev/null
}

# silent_success <status> <output> — passes on exit 0 with no output
silent_success() {
    [ "$1" -eq 0 ] && [ -z "$2" ]
}

output="$(CLAUDE_PLUGIN_ROOT="${PLUGIN_ROOT}" "${BASH_BIN}" "${HOOK}")"
check "names the SessionStart event" names_session_start "${output}"
check "carries the whole instructions file" carries_fragment "${output}"
check "keeps the context within 4,000 characters" fits_budget "${output}"
check "gives each habit one section in the writing-code references" references_match_habits

output="$(env -u CLAUDE_PLUGIN_ROOT "${BASH_BIN}" "${HOOK}")"
check "finds the instructions without CLAUDE_PLUGIN_ROOT" carries_fragment "${output}"

mkdir -p "${WORK_DIR}/empty-plugin"
output="$(CLAUDE_PLUGIN_ROOT="${WORK_DIR}/empty-plugin" "${BASH_BIN}" "${HOOK}" 2>&1)"
check "exits quietly when the instructions file is missing" silent_success "$?" "${output}"

mkdir -p "${WORK_DIR}/no-jq"
output="$(CLAUDE_PLUGIN_ROOT="${PLUGIN_ROOT}" PATH="${WORK_DIR}/no-jq" "${BASH_BIN}" "${HOOK}" 2>&1)"
check "exits quietly when jq is missing" silent_success "$?" "${output}"

echo "${PASSED} passed, ${FAILED} failed"
[ "${FAILED}" -eq 0 ]
