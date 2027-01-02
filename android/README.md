# The Android app

A browser on the game's own page, with the server that page talks to in the
same app. The server is the program `build.sh` makes, `bgc app`, and what is here
is the little that is about Android.

    ANDROID_NDK_HOME=... ./build.sh android-arm64
    cd android
    ./gradlew assembleRelease

makes `app/build/outputs/apk/release/app-release.apk`. It needs JDK 17, the
Android SDK (`ANDROID_HOME`) and its NDK. The app is for 64-bit ARM phones with
Android 9 or later: that is all Blood builds for.

It is named and numbered apart from the Python game's app, and listens on a port
of its own, 45680, so the two can be on one phone. They share no saves.

 * `app/src/main/java/` - `MainActivity` is the browser. `Game` starts the
   program, which is carried as `libbgc.so` because Android runs a program only
   from where an app's libraries are, and reads from it where it is listening and
   the key every request has to bring.
 * `THIRD_PARTY_NOTICES.txt` - the licences of what the program is built from,
   shown on the app's licences screen. Look it over when the version of Blood in
   `build.sh` changes.
 * `drive.cjs` - the installed app driven on a device through adb, and compared
   with the program on a desktop. An emulator on a PC needs `for-emulator.sh`
   run first, which says why.
 * `on-android-libraries.sh` - the phone's program on a PC, on Android's own
   libraries and with no phone round it. CI runs the tests of the app's server
   through it.

## The signing key

`sideload.keystore` is in the repository on purpose, with its password in
`app/build.gradle`. Android installs a new build over an old one only when both
are signed with the same key, and removing the old one deletes the campaign, so
every build has to have it: CI's, yours and a fork's.

It is not a secret and proves nothing about who made a build. Anybody can sign
with it, so install only what this repository's own builds made. A release on the
Play Store would need a real key.
