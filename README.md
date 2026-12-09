# owl-else-patches (work in progress)

OWL patches from [MERDA](https://github.com/porres/pd-else/tree/master/Abstractions/Merda) (Modular EuroRacks
Dancing Along), the modular-synth modules of Alexandre Torres Porres's [ELSE](https://github.com/porres/pd-else)
library for Pure Data.

**Status: not buildable yet.** Every MERDA module is a GUI front panel (`else/knob`, `else/button`, MIDI learn,
`canvas.*` editing) around a DSP core of ELSE objects, and those cores are ELSE C classes (`else/moog~`,
`else/plaits~`, `else/filterdelay~` ...). The OWL versions are compiled with pdlang,
which links C externals through a library of class descriptors, as pdlang-cyclone does for cyclone. The ELSE
library for pdlang (pdlang-else) is planned but not written, so this repository depends on the pdlang release
and on pdlang-else. Heavy (hvcc) cannot build them: it has no C externals.

- `merda/`: MERDA as in ELSE (pd-else master d585a14, `Abstractions/Merda`): `Modules/` (the 25 modules and their
  help patches), `new modules/`, `!test-examples/`, `README-MERDA.md`.
- `tools/knobs.py`: each module's knobs (name, range, scale, default), read from its `else/knob` objects.
- `tools/deps.py`: each module's ELSE dependencies: the C classes, the ELSE abstractions, and the GUI and editor
  objects an OWL version drops (`ELSE_ABS=<pd-else>/Abstractions`).
- `STATUS.md`: each module, its DSP core, the C classes it needs, and the proposed OWL patch and knob mapping.

## The OWL patches (planned)

An OWL version keeps a module's DSP core and replaces its front panel: each knob is an `@owl` receive,
`[r Cutoff @owl A @min 16.35 @max 16744 @default 523]`, with the module's own range and default, and notes come
from `[notein]`. Effects go between `[adc~]` and `[dac~]`; oscillator modules become MIDI voices, alone or with
`vcf.m~` and `adsr.m~`'s cores as a classic voice.

## Licence

MERDA and ELSE are under the WTFPL, version 2 (`merda/README-MERDA.md`, copyright Alexandre Torres Porres); some
ELSE classes the modules use carry other licences (named in their sources). This repository's own files (`tools/`,
the documents) are under the same WTFPL.
