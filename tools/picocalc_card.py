#!/usr/bin/env python3
"""Gather BBC BASIC's libraries and example programs for the PicoCalc's card.

PicoBB's own builds put these in the Pico's flash, listed in
pico_examples.cfg. The PicoCalc shell build keeps everything on the SD card
instead, so this copies the same files into a folder laid out as they go on
the card:

    bbcbasic/lib/                 the libraries (INSTALL @lib$+"...")
    bbcbasic/examples/            the example programs
    bbcbasic/examples/graphics/   the graphics demos

Usage: picocalc_card.py OUTDIR [SYMPICO_H]   (run from the top of the repository)

Given the build's sympico.h, it also writes bbcbasic/sys-functions.txt:
every name this build answers to with SYS, grouped by prefix.

It takes the sections of pico_examples.cfg that a Pico 2 W in a PicoCalc,
with graphics, would get: [all|pico_w|picocalc, all|gui, ...]. The tests
are left out, and a .bas listing is left out where the .bbc is there too.
"""
import glob
import os
import re
import shutil
import sys

BOARDS = {"all", "pico_w", "picocalc"}
KINDS = {"all", "gui"}
PLACES = {"/": "examples", "lib/": "lib", "graphics/": "examples/graphics"}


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
                if os.path.isfile(path):
                    files[os.path.join(dest, os.path.basename(path))] = path
    for rel in list(files):
        if rel.endswith(".bas") and rel[:-4] + ".bbc" in files:
            del files[rel]
    for rel, path in sorted(files.items()):
        target = os.path.join(out, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(path, target)
    print(f"{len(files)} files into {out}")
    if len(sys.argv) > 2:
        sys_list(sys.argv[2], os.path.join(out, "sys-functions.txt"))


HEADER = """SYS names in BBC BASIC for the PicoCalc
=======================================

Every C function this build of BBC BASIC can call by name, for example:

    SYS "gpio_init", 25

Names are case-sensitive: SYS "GPIO_INIT" fails with "No such system call".
Most come from the Raspberry Pi Pico SDK, whose documentation describes them:
https://www.raspberrypi.com/documentation/pico-sdk/
They are grouped below by the first part of the name.

"""


def sys_list(sympico, target):
    names = re.findall(r'\{"([A-Za-z_][A-Za-z0-9_]*)"', open(sympico).read())
    names = sorted(set(names), key=lambda n: (n.split("_")[0].lower(), n.lower()))
    lines, group = [], None
    for name in names:
        g = name.split("_")[0].lower()
        if group is not None and g != group:
            lines.append("")
        group = g
        lines.append(name)
    with open(target, "w", newline="\r\n") as f:
        f.write(HEADER + "\n".join(lines) + "\n")
    print(f"{len(names)} SYS names into {target}")


if __name__ == "__main__":
    main()
