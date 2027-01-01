#!/bin/bash
# Changes the version in configure.ac, which everything else takes it from.
# Usage: set-version.sh <version>
set -euo pipefail

[[ ${1-} =~ ^[0-9][0-9A-Za-z.-]*$ ]] || { echo "not a version: '${1-}'" >&2; exit 1; }
sed "s/^AC_INIT(\[DVDStyler\],\[[^]]*\]/AC_INIT([DVDStyler],[$1]/" configure.ac > configure.ac.new
cat configure.ac.new > configure.ac
rm configure.ac.new
grep -F "AC_INIT([DVDStyler],[$1]," configure.ac
