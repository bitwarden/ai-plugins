#!/usr/bin/env bash
# Runs `npm audit` for an extracted npm package from a separate working
# directory.
#
# usage: audit-npm-package.sh <package-dir> <work-dir> <audit-json>
#
# Only the dependency manifests are copied into <work-dir>, a fresh directory
# outside the extracted tree, and npm runs there. Every other file the package
# ships stays where it is, as evidence to read.
#
# Exits 0 whether or not a report was produced. The caller decides whether
# <audit-json> holds a real report.
set -euo pipefail

if [ $# -ne 3 ]; then
  echo "usage: audit-npm-package.sh <package-dir> <work-dir> <audit-json>" >&2
  exit 2
fi

pkg_dir=$1
work_dir=$2
audit_json=$3

# mkdir without -p fails if the path already exists, so the work dir always
# starts empty.
mkdir -- "$work_dir"

# Symlinks are skipped so a copy never pulls in a file from outside the
# package.
have_manifest=0
have_lock=0
for f in package.json npm-shrinkwrap.json package-lock.json; do
  if [ -f "$pkg_dir/$f" ] && [ ! -L "$pkg_dir/$f" ]; then
    cp -- "$pkg_dir/$f" "$work_dir/$f"
    case "$f" in
      package.json) have_manifest=1 ;;
      *) have_lock=1 ;;
    esac
  fi
done

# Without a package.json there is nothing to audit. npm would still run in
# the empty work dir and report zero vulnerabilities for a tree it never
# saw, so stop here and leave <audit-json> unwritten.
if [ "$have_manifest" -eq 0 ]; then
  exit 0
fi

# A published tarball almost never ships its own lockfile, so `npm audit`
# fails with ENOLOCK unless the package happens to bundle one. Generate a
# lockfile from package.json first so audit has a dependency tree to check.
if [ "$have_lock" -eq 0 ]; then
  (cd "$work_dir" && npm install --package-lock-only --ignore-scripts --registry https://registry.npmjs.org > /dev/null 2>&1) \
    || exit 0
fi

# The redirect sits outside the subshell so a relative <audit-json> resolves
# against the caller's directory, not <work-dir>.
(cd "$work_dir" && npm audit --registry https://registry.npmjs.org --json) > "$audit_json" || true
