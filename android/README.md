# The Android app

A browser on the game's own page, with the server that page talks to in the
same app. The Python is this repository's `src/` as it stands; what is here is
the little that is about Android.

    cd android
    ./gradlew assembleRelease

makes `app/build/outputs/apk/release/app-release.apk`. It needs JDK 17, the
Android SDK (`ANDROID_HOME`), and Python 3.13 on the path, which compiles what
goes in. For an emulator on a PC, add `-Pabis=x86_64`.

 * `app/requirements.txt` - every Python package in the app, by name. They are
   installed without their dependencies, so nothing comes in uninvited.
 * `app/notices.gradle`, `notices/` - `THIRD_PARTY_NOTICES.txt`, made from what
   the build puts in the app. It stops the build for a package with no licence
   text and for a native library `notices/native-libraries.txt` does not
   account for. After changing the Chaquopy or Python version, check the
   versions in `notices/` still tell the truth.
 * `drive.cjs`, `reference.py` - the installed app driven on a device through
   adb, and the desktop it is compared with. CI does this on an emulator on
   every push.

## The signing key

`sideload.keystore` is in the repository on purpose, with its password in
`app/build.gradle`. Android installs a new build over an old one only when both
are signed with the same key, and removing the old one deletes the campaign, so
every build has to have it: CI's, yours and a fork's.

It is not a secret and proves nothing about who made a build. Anybody can sign
with it, so install the app from this repository's own release, and do not take
an update to it from anywhere else. A release on the Play Store would need a
real key.
