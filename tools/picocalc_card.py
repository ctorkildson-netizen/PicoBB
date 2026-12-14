#!/usr/bin/env python3
"""Gather BBC BASIC's libraries and example programs for the PicoCalc's card.

PicoBB's own builds put these in the Pico's flash, listed in
pico_examples.cfg. The PicoCalc shell build keeps everything on the SD card
instead, so this copies the same files into a folder laid out as they go on
the card:

    bbcbasic/lib/                 the libraries (INSTALL @lib$+"...")
    bbcbasic/examples/            the example programs
    bbcbasic/examples/graphics/   the graphics demos

Usage: picocalc_card.py OUTDIR   (run from the top of the repository)

It takes the sections of pico_examples.cfg that a Pico 2 W in a PicoCalc,
with graphics, would get: [all|pico_w|picocalc, all|gui, ...]. The tests
are left out, and a .bas listing is left out where the .bbc is there too.
So is the PicoCalc library, until a build provides the SYS "PC_Request" it
calls.
"""
import glob
import os
import re
import shutil
import sys

BOARDS = {"all", "pico_w", "picocalc"}
KINDS = {"all", "gui"}
PLACES = {"/": "examples", "lib/": "lib", "graphics/": "examples/graphics"}
# picocalc.bbc calls SYS "PC_Request", which no build provides yet
LEAVE_OUT = {"picocalc.bbc", "picocalc.bas"}


def main():
    out = os.path.join(sys.argv[1], "bbcbasic")
    files = {}
    take = False
    dest = None
    for line in open("pico_examples.cfg"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[\s*([^,\]]+)\s*,\s*([^,\]]+)\s*,\s*([^\]]+?)\s*\]", line)
        if m:
            board, kind, place = m.groups()
            take = board in BOARDS and kind in KINDS and place in PLACES
            dest = PLACES.get(place)
            continue
        if take:
            for path in sorted(glob.glob(line)):
                if os.path.isfile(path) and os.path.basename(path) not in LEAVE_OUT:
                    files[os.path.join(dest, os.path.basename(path))] = path
    for rel in list(files):
        if rel.endswith(".bas") and rel[:-4] + ".bbc" in files:
            del files[rel]
    for rel, path in sorted(files.items()):
        target = os.path.join(out, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(path, target)
    print(f"{len(files)} files into {out}")


if __name__ == "__main__":
    main()
