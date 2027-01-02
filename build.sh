#!/usr/bin/env bash
# Builds the game with Blood, fetching Blood if need be.
#
#     ./build.sh                 for this machine: build/bgc
#     ./build.sh android-arm64   for the Android app: build/android-arm64/bgc
#     ./build.sh test [-k WORD]  runs the tests written in Blood
#     ./build.sh blood ARGS...   runs Blood itself, among the sources
#
# Blood is fetched once, from its own release, into build/toolchain, and is not
# used unless it is byte for byte the one named here. Needs curl and Clang; for
# Android, the NDK, with ANDROID_NDK_HOME saying where it is.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)

# the same version as blood/workspace.blood. The sums are those in Blood's own
# release notes, releases/v0.0.30.md
version=0.0.30
case "$(uname -s) $(uname -m)" in
  'Linux x86_64')
    name=linux-x86_64
    sum=634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab ;;
  'Linux aarch64')
    name=linux-arm64
    sum=db755c912a1de54152ba1cb7bebcc0cf7266356416df4f29e650df3bae96a387 ;;
  'Darwin arm64')
    name=macos-arm64
    sum=302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed ;;
  *) echo "Blood $version has no release for $(uname -sm)" >&2; exit 1 ;;
esac

kept=$here/build/toolchain/$version-$name
if [ ! -d "$kept" ]; then
  mkdir -p "$here/build/toolchain"
  held=$(mktemp -d "$here/build/toolchain/fetching.XXXXXX")
  trap 'rm -rf "$held"' EXIT
  url=https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$name.tar.gz
  echo "fetching $url" >&2
  curl -fsSL -o "$held/blood.tar.gz" "$url"
  if command -v sha256sum > /dev/null; then
    found=$(sha256sum "$held/blood.tar.gz")
  else
    found=$(shasum -a 256 "$held/blood.tar.gz")
  fi
  if [ "${found%% *}" != "$sum" ]; then
    echo "$url is not the file expected: its SHA-256 is ${found%% *}" >&2
    exit 1
  fi
  mkdir "$held/whole"
  tar -xzf "$held/blood.tar.gz" -C "$held/whole"
  # moved once whole, so that one cut short is not taken for it
  mv "$held/whole" "$kept"
  rm -rf "$held"
  trap - EXIT
fi
blood=$kept/blood
cd "$here/blood"

case "${1:-}" in
  blood) shift; exec "$blood" "$@" ;;
  # optimised, because some of the tests play whole games
  test) shift; exec "$blood" test --release "$@" ;;
  '') out=$here/build/bgc; target=() ;;
  *) out=$here/build/$1/bgc; target=(--target "$1") ;;
esac
mkdir -p "$(dirname "$out")"
# for any processor of the kind, not only ones as new as this
BLOOD_CPU=generic "$blood" build commands.main --release ${target[@]+"${target[@]}"} -o "$out"
if [ ${#target[@]} = 0 ]; then
  # the names its commands can be called by
  for name in bgcapiserver bgcserver bgcclient bgcobserver; do
    ln -sf bgc "$here/build/$name"
  done
fi
