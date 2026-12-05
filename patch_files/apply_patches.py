#!/usr/bin/env python3
"""Applies the Xtel changes to a checkout of DrKLO/Telegram. Every edit must match exactly the expected
number of places, otherwise the script stops with an error (so a changed upstream never builds silently wrong).
usage: apply_patches.py <telegram-checkout> <files-dir>"""
import glob, os, re, shutil, sys

ROOT = sys.argv[1]
FILES = sys.argv[2]
PACKAGE = "com.xtel.app"
DISTRIBUTOR = "Sadra-ssj"
PINK = "0xffe91e78"
PINK_DARK = "0xffd1146a"

def path(*p):
    return os.path.join(ROOT, *p)

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def write(p, s):
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

def replace_exact(rel, old, new, count=1):
    p = path(rel)
    s = read(p)
    n = s.count(old)
    if n != count:
        sys.exit(f"PATCH FAILED: {rel}: expected {count} match(es) for {old!r}, found {n}")
    write(p, s.replace(old, new))
    print(f"ok  {rel}: {count} edit(s)")

# NOTE: full file restored in next commit via chunk assembly
print("STUB - restore incomplete")
