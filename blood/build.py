#!/usr/bin/env python3
"""Builds the Blood compiler's shared library, fetching Blood if need be.

    python blood/build.py                         for this machine
    python blood/build.py --target android-arm64  for the Android app

The library is left in `build/blood/<target>/`. Blood is fetched once, from its
own release, into `build/blood/toolchain/`, and is not used unless it is byte
for byte the one this names. Needs Clang; for Android, the NDK, with
ANDROID_NDK_HOME saying where it is.
"""

import argparse
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
# not under `blood/`, where Blood would read the toolchain as part of this
# package. Git ignores it
BUILD = HERE.parent / 'build' / 'blood'

# the same version as `workspace.blood`. The sums are those in Blood's own
# release notes, releases/v0.0.30.md
VERSION = '0.0.30'
RELEASES = 'https://github.com/anomalyco/blood/releases/download'
SUMS = {
    'linux-x86_64':
        '634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab',
    'linux-arm64':
        'db755c912a1de54152ba1cb7bebcc0cf7266356416df4f29e650df3bae96a387',
    'macos-arm64':
        '302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed',
}
HOSTS = {
    ('Linux', 'x86_64'): ('linux-x86_64', 'linux-x64'),
    ('Linux', 'aarch64'): ('linux-arm64', 'linux-arm64'),
    ('Darwin', 'arm64'): ('macos-arm64', 'macos-arm64'),
}


def host():
    """What this machine is called in a release's file names, and as a target."""
    machine = platform.system(), platform.machine()
    if machine not in HOSTS:
        sys.exit(f"Blood {VERSION} has no release for {' '.join(machine)}; "
                 "the game runs without it, on its Python compiler")
    return HOSTS[machine]


def check(archive, expected):
    """Stop unless the file is the one expected."""
    found = hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    if found != expected:
        sys.exit(f'{archive} is not the file expected: its SHA-256 is {found} '
                 f'and should be {expected}')


def toolchain():
    """The `blood` to build with, fetched the first time."""
    name = host()[0]
    kept = BUILD / 'toolchain' / f'{VERSION}-{name}'
    if not kept.exists():
        kept.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=kept.parent) as held:
            archive = Path(held) / 'blood.tar.gz'
            url = f'{RELEASES}/v{VERSION}/blood-{VERSION}-{name}.tar.gz'
            print(f'fetching {url}', flush=True)
            with urllib.request.urlopen(url, timeout=60) as answer, \
                    open(archive, 'wb') as out:
                shutil.copyfileobj(answer, out)
            check(archive, SUMS[name])
            unpacked = Path(held) / 'unpacked'
            with tarfile.open(archive) as tar:
                tar.extractall(unpacked, filter='data')
            # moved once whole, so that one cut short is not taken for it
            unpacked.rename(kept)
    return kept / 'blood'


def library(target=None):
    """Where the library for a target is, whether or not it is built."""
    target = target or host()[1]
    ending = 'dylib' if target.startswith('macos') else 'so'
    return BUILD / target / f'libbgc_compiler.{ending}'


def build(target=None):
    """Build the library for a target, this machine's if none is named."""
    target = target or host()[1]
    made = library(target)
    made.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [toolchain(), 'build', 'bgc', '--release', '--emit', 'cdylib',
         '--target', target, '-o', made],
        # for any processor of the kind, not only ones as new as this
        cwd=HERE, env={**os.environ, 'BLOOD_CPU': 'generic'}, check=True)
    return made


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--target', help='a Blood target; this machine if '
                                         'left out')
    print(build(parser.parse_args().target))
