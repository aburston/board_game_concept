#!/bin/sh
# Runs the app's program, `build/android-arm64/bgc`, on a PC: with Android 9's own
# libraries, under QEMU. There is no phone round it, so this says nothing of the
# app's screen, nor of what Android forbids an app.
#
#     android/on-android-libraries.sh app --base-path somewhere
#
# The libraries are taken from Google's system image, once, and need curl, unzip
# and debugfs (e2fsprogs) to take. QEMU is qemu-aarch64 (qemu-user).
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
root=$here/build/android-9

if [ ! -d "$root" ]; then
  held=$(mktemp -d)
  trap 'rm -rf "$held"' EXIT
  name=arm64-v8a-28_r02.zip
  curl -fsSL -o "$held/$name" "https://dl.google.com/android/repository/sys-img/android/$name" >&2
  unzip -qj "$held/$name" arm64-v8a/system.img -d "$held" >&2
  rm "$held/$name"
  mkdir -p "$held/root/system/lib64" "$held/root/system/bin"
  for file in bin/linker64 lib64/libc.so lib64/libm.so lib64/libdl.so \
              lib64/ld-android.so lib64/libnetd_client.so; do
    # the one partition is a mebibyte in
    debugfs -R "dump /system/$file $held/root/system/$file" \
      "$held/system.img?offset=1048576" 2> /dev/null
    [ -s "$held/root/system/$file" ] || { echo "no $file in the image" >&2; exit 1; }
  done
  mkdir -p "$here/build"
  mv "$held/root" "$root"
  rm -rf "$held"
  trap - EXIT
fi
exec qemu-aarch64 -L "$root" "$here/build/android-arm64/bgc" "$@"
