"""tools/pluck.py: write patches/MerdaPluck<N>/MerdaPluck<N>.pd, N plucked strings (ELSE pluck~) from MIDI notes, N = 1..4.

Each string costs about 30% CPU on an OWL3 (Genius, 480 MHz), so the versions trade polyphony for headroom.
"""
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "patches")


def patch(n):
    objs = ["obj 20 20 notein", "obj 20 50 stripnote", "obj 20 80 poly %d 1" % n, "obj 20 110 pack f f f",
            "obj 20 140 route %s" % " ".join(str(i + 1) for i in range(n))]
    msg0 = len(objs)
    objs += ["msg %d 200 list \\$1 \\$2" % (20 + 120 * i) for i in range(n)]
    pl0 = len(objs)
    objs += ["obj %d 260 pluck~ 0 2000 6000" % (20 + 120 * i) for i in range(n)]
    gain = len(objs); objs.append("obj 20 330 *~ %g" % (0.4 if n > 1 else 0.6))
    dac = len(objs); objs.append("obj 20 380 dac~ 1 2")
    lb = len(objs); objs.append("obj 560 20 loadbang")
    midi = len(objs); objs.append("msg 560 50 midi 1")
    dec = len(objs); objs.append("obj 560 100 r Decay @owl A 100 10000 2000")
    cut = len(objs); objs.append("obj 560 160 r Cutoff @owl B 500 15000 6000")
    objs.append("text 560 300 %s (ELSE pluck~ \\, MERDA pluck.m~) \\, MIDI notes. A Decay 100 to 10000 ms \\, B Cutoff 500 "
                "to 15000 Hz" % ("One plucked string", "Two plucked strings", "Three plucked strings", "Four plucked strings")[n - 1])
    con = [(0, 0, 1, 0), (0, 1, 1, 1), (1, 0, 2, 0), (1, 1, 2, 1), (2, 0, 3, 0), (2, 1, 3, 1), (2, 2, 3, 2), (3, 0, 4, 0),
           (lb, 0, midi, 0)]
    for i in range(n):
        con += [(4, i, msg0 + i, 0), (msg0 + i, 0, pl0 + i, 0), (midi, 0, pl0 + i, 0), (dec, 0, pl0 + i, 2),
                (cut, 0, pl0 + i, 3), (pl0 + i, 0, gain, 0)]
    con += [(gain, 0, dac, 0), (gain, 0, dac, 1)]
    return "#N canvas 0 0 900 600 12;\n" + "".join("#X %s;\n" % o for o in objs) + \
        "".join("#X connect %d %d %d %d;\n" % c for c in con)


if __name__ == "__main__":
    for n in range(1, 5):
        d = os.path.join(ROOT, "MerdaPluck%d" % n)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "MerdaPluck%d.pd" % n), "w").write(patch(n))
        print(d)
