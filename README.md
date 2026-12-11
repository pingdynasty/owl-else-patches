# owl-else-patches (work in progress)

OWL patches from [MERDA](https://github.com/porres/pd-else/tree/master/Abstractions/Merda) (Modular EuroRacks
Dancing Along), the modular-synth modules of Alexandre Torres Porres's [ELSE](https://github.com/porres/pd-else)
library for Pure Data.

**Status: seven patches build** (`patches/`), with pdlang and pdlang-else, the ELSE library for pdlang. Most
MERDA modules don't build yet: their front panels (`else/knob`, MIDI learn, `canvas.*` editing) are dropped, and their
DSP cores either use ELSE abstractions (`chorus~`, `flanger~`, `phaser~`, `plate.rev~`, `crush~`, `rm~`, `superosc~`),
which pdlang can't compile yet, or C classes pdlang-else doesn't have (`plaits~`, `pluck~`, `pm6~`) or refuses (`adsr~`,
which sends messages from its audio routine). Heavy (hvcc) cannot build any of them: it has no C externals.

- `patches/`: the OWL patches (STATUS.md lists them and their measurements).
- `tools/build.sh`: builds them through OwlProgram (below).
- `merda/`: MERDA as in ELSE (pd-else master d585a14, `Abstractions/Merda`): `Modules/` (the 25 modules and their
  help patches), `new modules/`, `!test-examples/`, `README-MERDA.md`.
- `tools/knobs.py`: each module's knobs (name, range, scale, default), read from its `else/knob` objects.
- `tools/deps.py`: each module's ELSE dependencies: the C classes, the ELSE abstractions, and the GUI and editor
  objects an OWL version drops (`ELSE_ABS=<pd-else>/Abstractions`).
- `STATUS.md`: each module, its DSP core, the C classes it needs, and the proposed OWL patch and knob mapping.

## The OWL patches

An OWL version keeps a module's DSP core and replaces its front panel: each knob is an `@owl` receive,
`[r Cutoff @owl A 16.35 16744 523]` (minimum, maximum, default), with the module's own range where it suits the
device, and notes come from `[notein]`. Effects go between `[adc~]` and `[dac~]`; oscillator modules become MIDI voices, alone or with
`vcf.m~` and `adsr.m~`'s cores as a classic voice.

## Building

Needs a built pdlang checkout, a pdlang-else checkout and OwlProgram's `feature/pdlang` branch:

```sh
export OWLPROGRAM=~/devel/OwlProgram PDLANG_SRC=~/src/pdlang ELSE_DIR=~/src/pdlang-else
tools/build.sh OWL3 MerdaDelay ElseGigaRev   # build/OWL3/<name>/patch.bin
tools/build.sh native MerdaDelay             # build/native/MerdaDelay/Test/patch in.wav out.wav
```

## Licence

MERDA and ELSE are under the WTFPL, version 2 (`merda/README-MERDA.md`, copyright Alexandre Torres Porres); some
ELSE classes the modules use carry other licences (named in their sources). This repository's own files (`tools/`,
the documents) are under the same WTFPL.
