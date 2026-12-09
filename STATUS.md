# Status

Nothing builds yet: every module's DSP core needs ELSE C classes, which need pdlang-else (README). The C classes
below are the ones in each module's signal path; every module also uses ELSE's MIDI-learn and GUI objects
(`midi.learn`, `ctl.in`, `knob`, `button`, `canvas.*`, `receiver` / `sender`, `savestate`), which the OWL versions
drop. `tools/deps.py` lists them all.

Knob ranges and defaults are the modules' own (`tools/knobs.py`); "log" and "exp n" are the knob's scale. An
`att-*` knob is an attenuverter for a CV input; the OWL versions leave them out (no CV inputs), except where a
row says otherwise.

## Effects

| Module | Core (C classes) | Proposed OWL patch: A, B, C, D |
|---|---|---|
| `vcf.m~` | `moog~` | MerdaVCF: Cutoff 16.35..16744 Hz (log, 523), Resonance 0..1 (0.5), Drive -1..1 (0) |
| `delay.m~` | `filterdelay~` | MerdaDelay: Time 10..5000 ms (exp 4, 100), Feedback -2..2 (0), Cutoff 100..5000 Hz (exp 2, 100), Mix 0..1 (0.5); Resonance 0..1 on E |
| `chorus.m~` | `chorus~` (an ELSE abstraction) over `comb.rev~` | MerdaChorus: Rate 0.1..5 Hz (exp 4), Depth 0..25 ms (exp 2), Mix 0..1 |
| `flanger.m~` | `flanger~`, `compress~` (abstractions) over `fbdelay2~`, `glide2~`, `rms~`, `mov.rms~`, `db2lin~`, `fold` | MerdaFlanger: Rate 0.1..5 Hz, Depth 0..1, Feedback -0.99..0.99, Delay 0..25 ms |
| `phaser.m~` | `phaser~` (abstraction) over `allpass.filt~`, `tri~`, `xfade.mc~`, `rescale~` | MerdaPhaser: Rate 0.1..5 Hz, Feedback -1..1, Mix 0..1 |
| `plate.rev.m~` | `plate.rev~` (abstraction) over `allpass.rev~`, `xfade~` | MerdaPlate: its five knobs share the send name `rev`; to be named from the help patch |
| `crush.m~` | `crush~` (abstraction) over `downsample~`, `quantizer~`, `sr~` | MerdaCrush: Bits 0..1 (exp 2), Rate 0..1 (exp 2) |
| `drive.m~` | `drive~`, `rescale~` | MerdaDrive: Drive -1..1 |
| `rm.m~` | `rm~` (abstraction) over `sine~`, `glide~` | MerdaRingMod: Frequency 20..2000 Hz (log) |

## Oscillators and voices (MIDI notes)

| Module | Core (C classes) | Proposed OWL patch: A, B, C, D |
|---|---|---|
| `plaits.m~` | `plaits~` (Mutable Instruments Plaits; `plaits.unit`) | MerdaPlaits: Harmonics, Timbre, Morph, Decay (0..1); Push: next model |
| `pluck.m~` | `pluck~` (`pluck.unit`) | MerdaPluck: Decay 100..10000 ms (log), Cutoff 500..15000 Hz (log) |
| `pm6.m~` | `pm6~` (six-operator phase modulation) | MerdaPM6: its knobs are pans and transposition; the operator settings are messages, to be mapped from the help patch |
| `superosc.m~` | `superosc~` (abstraction), `quantizer~` | MerdaSuperSaw: Detune 0..75, PWM 0..1, with `vcf.m~` and `adsr.m~`'s cores: Cutoff, Release |
| `vco.m~` | `bl.saw~`, `bl.saw2~`, `bl.square~`, `bl.tri~`, `bl.vsaw~`, `sine~`, `impseq~`, `quantizer~` | MerdaVoice: `vco.m~` -> `vcf.m~` -> `vca.m~` with `adsr.m~`: Cutoff, Resonance, PWM, Release |
| `gendyn.m~` | `gendyn~` (Xenakis's dynamic stochastic synthesis) | MerdaGendyn: Bandwidth 0..2400, Frequency step 0..100, Amplitude step 0..100 |
| `sfont.m~` | `sfont~` (SoundFont player) | needs a SoundFont file as an OWL resource; not planned |

## Modulation and tools

| Module | Core (C classes) | Use in the OWL patches |
|---|---|---|
| `adsr.m~` | `adsr~` | the voices' envelope: Attack, Decay, Sustain, Release |
| `lfo.m~` | `sine~`, `saw~`, `vsaw~`, `square~`, `tri~`, `gate2imp~`, `rescale~` | a modulation source inside a patch (Rate 0.05..50 Hz, PWM) |
| `vca.m~`, `vca2.m~` | `vca~` / `vca2~` (abstractions) over `slop~` | the voices' amplifier |
| `seq.m~` | `tempo~`, `pulsecount~`, `sh~`, `timed.gate~`, `match~`, `changed~`, `quantizer`, `sr~` | a 16-step sequencer patch: later |
| `level.m~`, `sig.m~` | (ELSE abstractions only) | not needed on the OWL |
| `presets.m` | (control, GUI) | not needed: the OWL has its own presets |
| `brane.m~` | `sfload`, `soundfiler`, `textfile`, `lrshift~` | needs sound files; not planned |

## Next steps

1. pdlang-else: descriptors and the library for the classes above (`moog~`, `filterdelay~`, `plaits~`, `pluck~`,
   `drive~` first). About half of ELSE's signal classes are `CLASS_MULTICHANNEL`; the OWL versions use them mono.
2. Write the OWL patches, generated from a mapping file as in owl-rjlib, starting with MerdaVCF, MerdaDelay and
   MerdaPlaits.
3. Build for OWL1 and OWL3 and measure on the devices; `plaits~` is the largest core and likely OWL3 only.
