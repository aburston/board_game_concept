#!/bin/sh
# Makes the program `./build.sh android-arm64` left fit for an emulator on a PC.
# For the tests only: nothing given out is built with this.
#
# The emulator runs an ARM program by translating it, and tells it that the
# processor is a PC's. Blood asks as it runs, to know which numbers the system's
# calls have, and with a PC's numbers Android ends the program. A phone says
# `aarch64`, and so does what is put in front of the system's answer here.
#
# Nor does what translates it know the locks SQLite's files are held with, which
# Linux has had since 2014. Here they are always given: in the app one program
# has the files, and it keeps those who use them apart by a lock of its own.
#
# It needs patchelf, and ANDROID_NDK_HOME.
set -eu
cd "$(dirname "$0")/.."

libraries=android/app/src/debug/jniLibs/arm64-v8a
mkdir -p "$libraries"
"$ANDROID_NDK_HOME"/toolchains/llvm/prebuilt/linux-x86_64/bin/clang \
  --target=aarch64-linux-android28 -shared -fPIC -O1 -Wall -Werror \
  -Wl,-z,max-page-size=16384 -Wl,-soname,libaarch64.so \
  -o "$libraries/libaarch64.so" -x c - <<'C'
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <stdarg.h>
#include <sys/auxv.h>

unsigned long getauxval(unsigned long type) {
  if (type == AT_PLATFORM) return (unsigned long)"aarch64";
  unsigned long (*system)(unsigned long) = dlsym(RTLD_NEXT, "getauxval");
  return system ? system(type) : 0;
}

int fcntl(int file, int command, ...) {
  va_list rest;
  va_start(rest, command);
  void *given = va_arg(rest, void *);
  va_end(rest);
  if (command == F_OFD_SETLK || command == F_OFD_SETLKW) return 0;
  if (command == F_OFD_GETLK) {
    ((struct flock *)given)->l_type = F_UNLCK;
    return 0;
  }
  int (*system)(int, int, ...) = dlsym(RTLD_NEXT, "fcntl");
  return system(file, command, given);
}
C
patchelf --page-size 16384 --add-needed libaarch64.so --set-rpath '$ORIGIN' \
  build/android-arm64/bgc
