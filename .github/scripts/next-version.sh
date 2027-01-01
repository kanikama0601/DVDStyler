#!/bin/bash
# Prints the version of the next release. Usage: next-version.sh < tags
#   (one tag per line; run it from the source directory)
# That is the version in configure.ac if it is newer than every release of
# the same series, and otherwise the latest release with its last number
# raised: 3.3b7 -> 3.3b8, 3.4 -> 3.4.1, 3.4.1 -> 3.4.2.
# To start another series, change the version in configure.ac.
set -euo pipefail

version=$(sed -n 's/^AC_INIT(\[DVDStyler\],\[\([^]]*\)\].*/\1/p' configure.ac)
[ -n "$version" ] || { echo "cannot read version from configure.ac" >&2; exit 1; }

if [[ $version =~ ^[0-9]+\.[0-9]+$ ]]; then
  series=$version. number=0
elif [[ $version =~ ^(.*[^0-9])([0-9]+)$ ]]; then
  series=${BASH_REMATCH[1]} number=$((10#${BASH_REMATCH[2]}))
else
  series=$version number=0
fi

latest=-1
while IFS= read -r tag; do
  tag=${tag#v}
  tag=${tag%-build*} # 3.3b7-build5 was a release of 3.3b7
  if [ "$tag" = "$version" ]; then
    n=$number
  elif [[ $tag == "$series"* && ${tag#"$series"} =~ ^[0-9]{1,9}$ ]]; then
    n=$((10#${tag#"$series"}))
  else
    continue
  fi
  [ "$n" -le "$latest" ] || latest=$n
done

if [ "$number" -gt "$latest" ]; then echo "$version"; else echo "$series$((latest + 1))"; fi
