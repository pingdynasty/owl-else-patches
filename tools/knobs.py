#!/usr/bin/env python3
"""The knobs of each MERDA module (merda/Modules/<module>.pd): name (its send, without $0-), range, scale, default."""
import os, re, sys
M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "merda", "Modules")


def knobs(path):
    out = []
    for m in re.finditer(r"#X obj [-\d.]+ [-\d.]+ else/knob ([^;]*);", open(path, errors="replace").read()):
        a = m.group(1).split()
        try:
            lo, hi, exp, init, send = float(a[1]), float(a[2]), float(a[3]), float(a[4]), a[5]
        except (IndexError, ValueError):
            continue
        name = re.sub(r"^\\\$0-", "", send)
        out.append((name, lo, hi, "log" if exp == 1 else ("lin" if exp == 0 else "exp %g" % exp), init))
    return out


if __name__ == "__main__":
    for f in sorted(os.listdir(M)):
        if f.endswith(".pd") and not f.endswith("-help.pd") and not f.startswith("about"):
            k = knobs(os.path.join(M, f))
            print("%s\t%s" % (f[:-3], "  ".join("%s %g..%g %s =%g" % x for x in k)))
