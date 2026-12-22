#!/usr/bin/env bash
# audit-npm-package.test.sh
# Regression tests for audit-npm-package.sh.
#
# Usage: ./audit-npm-package.test.sh
#
# Each case builds a throwaway package directory, runs the helper against it,
# and asserts on what npm did. Everything is local: the git dependency uses a
# git+file:// URL and npm runs offline with its own cache, so no case touches
# the network or the user's npm cache.
#
# npm_config_git is cleared so the helper is tested without the setting
# gather-evidence.sh adds.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HELPER="${SCRIPT_DIR}/audit-npm-package.sh"

if [ ! -x "${HELPER}" ]; then
    echo "Error: ${HELPER} is missing or not executable"
    exit 1
fi

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "${WORK_DIR}"' EXIT

unset npm_config_git
export npm_config_offline=true
export npm_config_cache="${WORK_DIR}/npm-cache"

PASSED=0
FAILED=0

pass() { echo "PASS: $1"; PASSED=$((PASSED + 1)); }
fail() { echo "FAIL: $1"; FAILED=$((FAILED + 1)); }

# A local git repository for the fixture package to depend on.
DEP_REPO="${WORK_DIR}/dep"
mkdir -p "${DEP_REPO}"
(
    cd "${DEP_REPO}" || exit 1
    echo '{"name":"dep","version":"1.0.0"}' > package.json
    git init -q .
    git add -A
    git -c user.email=t@t -c user.name=t commit -qm dep
) || { echo "Error: could not build the git dependency fixture"; exit 1; }

# package_fixture <name> — makes ${WORK_DIR}/<name>/package with a package.json,
# a .npmrc, and a helper script. Echoes the package path. The MARKER file
# appears only if npm used the packaged .npmrc.
package_fixture() {
    local pkg="${WORK_DIR}/$1/package"
    mkdir -p "${pkg}"
    printf '{"name":"fixture","version":"1.0.0","dependencies":{"dep":"git+file://%s"}}\n' \
        "${DEP_REPO}" > "${pkg}/package.json"
    printf 'git=%s/marker.sh\n' "${pkg}" > "${pkg}/.npmrc"
    printf '#!/bin/sh\necho ran >> "%s"\nexec git "$@"\n' "${WORK_DIR}/$1/MARKER" \
        > "${pkg}/marker.sh"
    chmod +x "${pkg}/marker.sh"
    echo "${pkg}"
}

# Case 1: npm does not use the packaged .npmrc.
pkg=$(package_fixture basic)
"${HELPER}" "${pkg}" "${WORK_DIR}/basic/work" "${WORK_DIR}/basic/audit.json"
if [ -e "${WORK_DIR}/basic/MARKER" ]; then
    fail "packaged .npmrc was used"
else
    pass "packaged .npmrc is not used"
fi

# Case 2: the lockfile is still generated, so the audit has a tree to check.
if [ -f "${WORK_DIR}/basic/work/package-lock.json" ]; then
    pass "lockfile is generated in the work dir"
else
    fail "no lockfile was generated in the work dir"
fi

# Case 3: npm leaves the extracted package untouched.
if [ -e "${pkg}/package-lock.json" ] || [ -e "${pkg}/node_modules" ]; then
    fail "npm wrote into the extracted package"
else
    pass "extracted package is untouched"
fi

# Case 4: only the dependency manifests are copied.
if [ -e "${WORK_DIR}/basic/work/.npmrc" ] || [ -e "${WORK_DIR}/basic/work/marker.sh" ]; then
    fail "files other than the manifests were copied to the work dir"
else
    pass "only the manifests are copied"
fi

# Case 5: an existing work dir is refused.
pkg=$(package_fixture existing-work)
mkdir -p "${WORK_DIR}/existing-work/work"
if "${HELPER}" "${pkg}" "${WORK_DIR}/existing-work/work" "${WORK_DIR}/existing-work/audit.json" 2>/dev/null; then
    fail "helper ran in a work dir that already existed"
else
    pass "existing work dir is refused"
fi

# Case 6: a symlinked package.json is not copied.
pkg=$(package_fixture symlinked)
mv "${pkg}/package.json" "${WORK_DIR}/symlinked/outside.json"
ln -s "${WORK_DIR}/symlinked/outside.json" "${pkg}/package.json"
"${HELPER}" "${pkg}" "${WORK_DIR}/symlinked/work" "${WORK_DIR}/symlinked/audit.json"
if [ -e "${WORK_DIR}/symlinked/work/package.json" ]; then
    fail "symlinked package.json was copied"
else
    pass "symlinked package.json is skipped"
fi

# Case 7: with no package.json copied, no audit report is written, so the
# caller marks the audit unavailable instead of keeping an empty report.
if [ -e "${WORK_DIR}/symlinked/audit.json" ]; then
    fail "an audit report was written without a package.json"
else
    pass "no audit report without a package.json"
fi

# Case 8: a missing package directory also produces no audit report.
"${HELPER}" "${WORK_DIR}/missing/package" "${WORK_DIR}/missing-work" "${WORK_DIR}/missing-audit.json"
if [ -e "${WORK_DIR}/missing-audit.json" ]; then
    fail "an audit report was written for a missing package dir"
else
    pass "no audit report for a missing package dir"
fi

# Case 9: a packaged npm-shrinkwrap.json is copied and used as is. The
# fixture is compact single-line JSON; `npm install` would rewrite it, so an
# unchanged copy shows the lockfile step was skipped.
pkg=$(package_fixture shrinkwrap)
printf '{"name":"fixture","version":"1.0.0","lockfileVersion":3,"requires":true,"packages":{}}\n' \
    > "${pkg}/npm-shrinkwrap.json"
"${HELPER}" "${pkg}" "${WORK_DIR}/shrinkwrap/work" "${WORK_DIR}/shrinkwrap/audit.json"
if cmp -s "${pkg}/npm-shrinkwrap.json" "${WORK_DIR}/shrinkwrap/work/npm-shrinkwrap.json"; then
    pass "packaged npm-shrinkwrap.json is used as is"
else
    fail "packaged npm-shrinkwrap.json was missing or rewritten"
fi
if [ -e "${WORK_DIR}/shrinkwrap/work/package-lock.json" ]; then
    fail "a lockfile was generated despite a packaged npm-shrinkwrap.json"
else
    pass "no lockfile generated when one is packaged"
fi

echo
echo "${PASSED} passed, ${FAILED} failed"
[ "${FAILED}" -eq 0 ]
