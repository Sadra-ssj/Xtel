#!/usr/bin/env python3
"""Rebuilds Xtel-patch.zip from this directory (the same tree the release workflow builds).

The 2026-11-30 issue report showed why this must be one step: the workflow builds the ZIP, not
patch_files/, so a ZIP left behind by an older stage silently ships old code (that is why the
stage-12 pink/no-blue fix was missing from the installed APK).

usage:
  make_zip.py            rewrite Xtel-patch.zip from patch_files/
  make_zip.py --check    exit 1 when the ZIP does not match patch_files/ exactly
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZIP_PATH = os.path.join(ROOT, "Xtel-patch.zip")


def entries():
    names = []
    for dirpath, dirnames, filenames in os.walk(HERE):
        dirnames.sort()
        for name in sorted(filenames):
            if name.endswith(".pyc") or name == os.path.basename(__file__):
                continue
            full = os.path.join(dirpath, name)
            names.append(os.path.relpath(full, HERE))
    return names


def build():
    names = entries()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel in names:
            full = os.path.join(HERE, rel)
            info = zipfile.ZipInfo(rel, date_time=(2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100644 & 0xFFFF) << 16
            with open(full, "rb") as source:
                z.writestr(info, source.read(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    print(f"Xtel-patch.zip written from patch_files/: {len(names)} entries")
    return 0


def check():
    if not os.path.isfile(ZIP_PATH):
        print("STALE: Xtel-patch.zip is missing")
        return 1
    expected = entries()
    with zipfile.ZipFile(ZIP_PATH) as z:
        actual = sorted(z.namelist())
        slack = sorted(set(expected) ^ set(actual))
        if slack:
            print("STALE: only in one of ZIP/patch_files: " + ", ".join(slack))
            return 1
        for rel in expected:
            if z.read(rel) != open(os.path.join(HERE, rel), "rb").read():
                print(f"STALE: {rel} differs between ZIP and patch_files/")
                return 1
    print(f"up to date: Xtel-patch.zip matches patch_files/ ({len(expected)} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv[1:] else build())
