# Status

## The patches that build

pdlang 7d8bd7317 and pdlang-else 68f65db (12 Dec 2026), OwlProgram `feature/pdlang`, pdlang mode. All eleven build for
OWL3 and natively. For OWL1 all build but MerdaGendyn (4.8 KB over the OWL1 patch RAM) and MerdaVoice (40 bytes over:
each binary grew by 64 to 80 bytes from pdlang e964c2f52). The pdlang versions since c5088edb0 render the five
audio-input patches the same natively, bit for bit.

| Patch | Core | Knobs | Binary (OWL3) | Native |
|---|---|---|---|---|
| MerdaDrive | `drive~` (MERDA `drive.m~`) | A Drive, B Level | 42 KB | passes the signal |
| ElseFreqShift | `freq.shift~` | A Shift -500..500 Hz | 40 KB | passes the signal |
| MerdaDelay | `filterdelay~` (`delay.m~`), mono in | A Time 10..2000 ms, B Feedback -2..2, C Cutoff, D Mix, E Resonance | 54 KB | echoes after a burst |
| ElseGigaRev | `giga.rev~`, mono in, stereo out | A Size 1..300 m, B Decay 0.2..20 s, C Damping, D Mix | 58 KB | tail after a burst |
| MerdaGendyn | `gendyn~` (`gendyn.m~`), MIDI voice | A Bandwidth, B Frequency step, C Amplitude step | 70 KB | silent: the native run sends no notes |
| MerdaVCF | `moog~` (`vcf.m~`), stereo | A Cutoff, B Resonance, C Drive | 58 KB | filters |
| MerdaVoice | `bl.saw~` into `moog~`, MIDI voice | A Cutoff, B Resonance, C Attack, D Release | 66 KB | silent: no notes |
| MerdaPluck1..4 | one to four `pluck~` strings (`pluck.m~`), MIDI notes (`tools/pluck.py`) | A Decay 100..10000 ms, B Cutoff 500..15000 Hz | 62-64 KB | a metro-driven copy of MerdaPluck4 plays its four notes at their pitches (harmonics within 0.5%) |

## Genius CPU

The Genius (STM32H743, Cortex-M7 at 480 MHz), firmware v22.6.0, 12 Dec 2026, OWL3 builds, one load each. Three builds
of the ELSE library, the patch itself the same:

- **M4 library:** pdlang's `externals/build.sh` compiles for the Cortex-M4, so on the M7 the classes' double
  arithmetic is software calls. This is how OwlProgram built them before `feature/pdlang` `a0759c5`.
- **M7 library, double:** the library compiled for the platform's core (`pdlang.mk`, OwlProgram `feature/pdlang`).
- **M7 library, pdlang-else PR 1:** 104 signal classes in single precision and 34 in mixed precision, each judged
  against the double build on pdlang-else's suite (`docs/SINGLE-PRECISION.md` there).

| Patch | M4 library | M7, double | M7, PR 1 |
|---|---|---|---|
| MerdaDrive | 5% | 5% | 6% |
| ElseFreqShift | 60% | 10% | 7% |
| MerdaDelay | 26% | 10% | 8% |
| ElseGigaRev | 83% | 72% | 72% |
| MerdaGendyn, one note | 9% | 4% | 4% |
| MerdaVoice, one note | not loaded | 60% | 35% |
| MerdaVCF | not loaded (an earlier load reported 932% and hung) | not loaded | 58% |
| MerdaPluck1, one note | 33% | 18% | 12% |
| MerdaPluck2, two notes | 64% | | |
| MerdaPluck3, three notes | 96% (5% idle) | | |
| MerdaPluck4, four notes | not loaded (about 127%) | 68% | 46% |

pdlang-else's suite patches of the classes PR 1 makes mixed precision, the same way: `hip2~` 6 / 5%, `comb.rev~` 7 / 6%,
`formlet~` 9 / 8%, `pm2~` 9 / 8%, `saw~` 4 / 3%, `vsaw~` 4 / 4%, `pm4~` 17 / 17% (M7 double / PR 1). The `fm~` suite
patch reads 113,591% in both, with the device answering, and is not loaded again.

- **Most of the gain is the M7 build.** With the double library built for the platform's FPU, `freq.shift~` goes from
  60% to 10% and a `pluck~` string from 33% to 18%.
- **Single precision pays where a class is double-heavy.** `moog~`'s per-sample RK4 ladder takes MerdaVoice from 60% to
  35% and makes MerdaVCF playable at 58%; `pluck~` takes MerdaPluck4 from 68% to 46%, so all four strings fit an OWL3.
- **Mixed precision gains little on the M7,** where a double operation costs about as much as a float one; its saving is
  for an M4 (OWL1, OWL2: no double-precision FPU), where each double operation is a software call. Not measured there.
- **`giga.rev~` stays at 72%:** its cost is not its precision (the 906 KB heap in SDRAM is the likely cause).
- **Audio.** Not verified on the device: the Genius's USB audio recorded only zeros, from these patches and from a
  known-good tone.

## The Alchemist (OWL2)

13 Dec 2026, firmware "Alchemist v22.6.1" (STM32F427, Cortex-M4, no double-precision FPU), pdlang 8a107d34, the M4
library: double from pdlang-else `pdlang-loop`, float from PR 1. The firmware's CPU reading is unreliable here: most
readings say about 5% whatever the load, and an overloaded patch reads about 5% too. The overrun count decides whether
a patch fits; the figure is the highest reading.

| Patch | PR 1 (float / mixed) | Double |
|---|---|---|
| MerdaDrive | 39% | 38% |
| ElseFreqShift | 52% | overruns |
| MerdaGendyn, one note | 69% | overruns while playing |
| MerdaPluck1, one note | 56% | overruns while playing |
| MerdaPluck2, two notes | overruns | not loaded |
| MerdaVoice, one note | overruns | not loaded |
| MerdaVCF | overruns | not loaded |
| ElseGigaRev | overruns | not loaded |
| MerdaDelay | overruns | not loaded |

- **Single precision makes three more patches fit an OWL2:** each double operation is a software call on the M4.
- The device answered after every load, overloaded or not. Its USB audio records (Gendyn, Voice); a capture stalls
  while a patch overruns.

## The Lich3

12 Dec 2026, firmware "Lich v22.5.0", the M4 library: MerdaPluck1 loads and plays (heard), at 65% with its string
ringing, twice the Genius's 33% for the same build. Uploads of 11 KB and more were rejected several times (`Invalid
checksum`, `Invalid SysEx checksum`, the device left in its error state until a power cycle), and of a note sent on
each of the 16 channels only three reached the patch: the Lich3's USB MIDI input loses messages, which the Genius, with
the same uploads, does not.

## Notes

- **The heaps.** `filterdelay~` (4 MB), `giga.rev~` (906 KB) and `pluck~` (768 KB a string; half in single precision)
  build since pdlang gave each external's heap a block of its own, which the host places in SDRAM.
- **Native estimates run low.** The Genius CPU was 2 to 3 times the native-timing estimate for `freq.shift~` and
  `giga.rev~` with the M4 library.
- **Sysex files.** `tools/syx.py patch.bin out.syx` writes a patch binary as a sysex upload, framed as OwlProgram's
  FirmwareSender frames it, for OpenWareLab's web uploader.

## The MERDA modules

The C classes below are the ones in each module's signal path; every module also uses ELSE's MIDI-learn and GUI objects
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

1. ELSE's abstractions in pdlang (`chorus~`, `flanger~`, `phaser~`, `plate.rev~`, `crush~`, `rm~`, `superosc~`): the
   errors are the static loadbang schedule (`clip`, `unpack`), C externals' flag arguments (`rescale~ -in`,
   `quantizer~ -mode`, `giga.rev~ -maxsize`) and messages into `float2sig~`.
2. pdlang-else PR 1 (single and mixed precision) merged, and the M4 library measured on an OWL1 (OWL2: the Alchemist, above).
3. Verify the audio on the Genius once its USB capture works.
