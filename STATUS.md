# Status

## The patches that build

pdlang 7d8bd7317 and pdlang-else 68f65db (12 Dec 2026), OwlProgram `feature/pdlang`, pdlang mode. All eight build for
OWL3 and natively; for OWL1 all but MerdaGendyn (4.8 KB over the OWL1 patch RAM) and MerdaVoice (40 bytes over: each
binary grew by 64 to 80 bytes from pdlang e964c2f52). The device runs below were of pdlang c5088edb0's builds; the
later pdlang renders the same natively, bit for bit (the five audio-input patches compared).

| Patch | Core | Knobs | Binary (OWL3) | Native | Genius CPU |
|---|---|---|---|---|---|
| MerdaDrive | `drive~` (MERDA `drive.m~`) | A Drive, B Level | 42 KB | passes the signal | 5% |
| ElseFreqShift | `freq.shift~` | A Shift -500..500 Hz | 40 KB | passes the signal | 60% |
| MerdaDelay | `filterdelay~` (`delay.m~`), mono in | A Time 10..2000 ms, B Feedback -2..2, C Cutoff, D Mix, E Resonance | 54 KB | echoes after a burst | 26% |
| ElseGigaRev | `giga.rev~`, mono in, stereo out | A Size 1..300 m, B Decay 0.2..20 s, C Damping, D Mix | 58 KB | tail after a burst | 83% |
| MerdaGendyn | `gendyn~` (`gendyn.m~`), MIDI voice | A Bandwidth, B Frequency step, C Amplitude step | 70 KB | silent: the native run sends no notes | 9% |
| MerdaVCF | `moog~` (`vcf.m~`), stereo | A Cutoff, B Resonance, C Drive | 58 KB | filters | not loaded |
| MerdaVoice | `bl.saw~` into `moog~`, MIDI voice | A Cutoff, B Resonance, C Attack, D Release | 66 KB | silent: no notes | not loaded |
| MerdaPluck1 | one `pluck~` string (`pluck.m~`), MIDI notes | A Decay 100..10000 ms, B Cutoff 500..15000 Hz | 62 KB | as MerdaPluck4 | 33% (one note) |
| MerdaPluck2 | two `pluck~` strings | as MerdaPluck1 | 63 KB | as MerdaPluck4 | 64% (two notes) |
| MerdaPluck3 | three `pluck~` strings | as MerdaPluck1 | 63 KB | as MerdaPluck4 | 96% (three notes), 5% idle |
| MerdaPluck4 | four `pluck~` strings | as MerdaPluck1 | 64 KB | a metro-driven copy plays its four notes at their pitches (harmonics within 0.5%) | not loaded: about 127% |

- **The device run.** Genius, firmware v22.6.0, 11 Dec 2026: each patch loaded, ran and left the device answering.
  The patches' audio is not verified on the device: the Genius's USB audio recorded only zeros, from these patches and
  from a known-good synth.
- **MerdaPluck on the Genius.** Firmware v22.6.0, 12 Dec 2026, pdlang 7d8bd7317's builds: each sounding string costs
  about 31% of the Genius's CPU and an idle one almost nothing, so MerdaPluck3 is the most an OWL3 plays (96% with
  three strings ringing) and MerdaPluck4 is for a faster `pluck~` (it computes in double precision). `tools/pluck.py`
  writes the four versions. The audio was not recorded (the Genius's USB audio records zeros).
- **The Lich3 run.** 12 Dec 2026, firmware "Lich v22.5.0": MerdaPluck1 loads and plays (heard), at 65% with its
  string ringing, twice the Genius's 33% for the same build, so MerdaPluck1 is the only version for a Lich3. Uploads
  of 11 KB and more were rejected several times (`Invalid checksum`, `Invalid SysEx checksum`, the device left in its
  error state until a power cycle), and of a note sent on each of the 16 channels only three reached the patch: the
  Lich3's USB MIDI input loses messages, which the Genius, with the same uploads, does not.
- **The heaps.** `filterdelay~` (4 MB), `giga.rev~` (906 KB) and `pluck~` (768 KB a string, 3 MB for MerdaPluck) build since pdlang gave each external's heap a block of
  its own, which the host places in SDRAM.
- **`moog~` is expensive.** It integrates its ladder with a 4th-order Runge-Kutta solver in double precision for every
  sample. Natively, MerdaVCF costs about 17 times the Margot Chorus, which runs at 13% on the Genius: well over 100%, so
  MerdaVCF and MerdaVoice are not loaded. An earlier MerdaVCF load reported 932% and stopped the Genius answering.
- **Native estimates run low.** The Genius CPU was 2 to 3 times the estimate from native timings for `freq.shift~` and
  `giga.rev~`, whose double-precision maths costs more on the M7.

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
2. A cheaper ladder filter for MerdaVCF and MerdaVoice, or `moog~` in single precision.
3. Verify the audio on the Genius once its USB capture works, and measure on OWL1 (Modular).
