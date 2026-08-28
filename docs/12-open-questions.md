# 12 — Open questions

Everything below is unresolved. Each has the measurement that bounds it beside
it, because a stated bound is worth more than a plausible guess.

## 1. What frame rate does the video actually run at?

**What is known.** 30,707 frames, 482,070,272 bytes of video payload, average
15,699 bytes per frame, largest single frame 40,224 bytes. `CD_CONFIG` sets the
read and XL read speeds to 150 sectors per second — 307,200 bytes/s. At a
saturated drive the whole stream plays in **26 min 09 s**, which caps the
average rate at **19.57 fps**. A per-movie rate would vary widely: movie 28 is
2,473 bytes per frame and movie 196 is 30,242.

**What is missing.** The frame handlers block on `Wait()` for a signal from the
vertical-blank chain (`INTERRUPTS/GLOBALVBLINT.S`,
`VBLHOOKS/GLOBALVBLCOMMANDHANDLER.S`) rather than counting an explicit divider
in any place this study located. The plausible PAL values are 12.5 fps (one
frame in four) and 16.67 (one in three); 25 fps would need 393 KB/s and the
drive cannot supply it. Reading the command handler's counter arithmetic, or
timing an emulator, would settle it.

## 2. How is a `CPAL` entry packed?

**What is known.** The payload is longwords, beginning `0x00000100` (256) and
continuing with values such as `00 00 05 22`, `01 00 00 76`, `01 10 0b 0e`,
`02 11 05 52`. Lengths run from 124 bytes to 1,024, so it is a delta list — 256
entries at four bytes each would be exactly 1,024. The colours reach the screen
through `COPPER/COLOURCOPPERLIST.S`, which loads 256 registers twice with
`BPLCON3` banking and `LOCT` — a genuine 24-bit AGA palette
([08](08-graphics-aga.md)).

**What is missing.** The bit allocation. The leading bytes take small values and
step in a way that reads as a skip count, but the split between skip, index and
colour was not pinned. Following the pointer the `CPAL` handler stores at
`-$8(a4)` into the vertical-blank command handler would settle it.

## 3. What are the four stream ids in `cbmbuild` for?

**What is known.** Longword 15 of every frame header is
`(stream id << 16) | chunk count`. The stream id takes the values 0, 1, 2 and 3.
254 of the 261 movies are stream 0; the rest appear as short runs —
`stream 1 (1 frame), stream 2 (1 frame), stream 3 (n frames)` or
`stream 1 (1 frame), stream 2 (n frames)` — about a dozen times, always
adjacent. The dispatcher at hunk offset `0x960c` compares the field against
`globals+$120c` and **rejects the frame if it differs**.

**What is missing.** What writes `globals+$120c`. The shape says "alternative
takes of the same moment, selected by game state", but the container alone
cannot say so.

## 4. What are the ten runs of raw PCM, and at what rate?

**What is known.** Ten runs between frames, 864,252 bytes in total, all of them
inside one stretch of the file between movies 198 and 209 — one run before each
of eleven consecutive movies. 8-bit signed PCM by the sample statistics (mean
absolute delta 7.96 over the first run, full scale, 7,152 zero crossings in
70 KB). Frames before and after each run parse cleanly, so they are deliberate,
not a parse artefact.

**What is missing.** A rate, and therefore a duration. The runs carry no header
of their own, and nothing in the disassembly located so far names them. At a
guessed 11 kHz the ten runs are about 78 seconds; the guess is not worth
publishing as a figure.

## 5. What are the 15,000 zero sectors for?

**What is known.** LBA 23 to 15022 of the data track, between the root directory
and the first file, **every byte zero** — 30,720,000 bytes, 5.87 % of the
declared volume. 15,000 sectors is exactly 200 seconds of CD frames. The audio
track is 203.0 seconds. ISOCD placed the first file at LBA 15023.

**What is missing.** Whether the 200-second gap and the 203-second audio track
are related. The two numbers are close and neither is round in the other's
units; the space is zero, so there is nothing in it to read, and the only way
forward is another ISOCD-mastered disc with a leading gap. *Prey CD32* has one
of 6,000 sectors (80 seconds) with a different volume start, which is one more
data point and not yet a pattern.

## 6. Is Red Book track 2 the same music as `introtune`?

**What is known.** Track 2 is 203.0 seconds of 44.1 kHz stereo, continuous music
to about 195 s then a clean fade to silence. **No code on the disc plays it** —
no `CD_PLAYTRACK`, `CD_PLAYMSF`, `CD_PLAYLSN`, `CD_PAUSE` or `CD_ATTENUATE` in
`cosm` or in any of the seventeen `.code` overlays. `bigintro.data` contains a
ProTracker module titled `introtune`.

**What is missing.** A comparison. This repository carries no audio, and
establishing whether the Red Book track is a studio version of the same piece
would need both. It is worth doing: a mastered orchestration of the module the
game actually plays, cut onto the disc and never triggered, would say something
about how late the decision to stream video full-time was taken.

## 7. Why does `TASKS/CDTASK.S` begin with `Alert`?

**What is known.** The first two instructions at the module's recorded start
offset `0x7c36` are `jsr -108(a6)` — `exec/Alert` — followed by a branch
backwards. `CDTASK` has 386 line-table entries, far more than the 46 bytes
before the next module begins, so its recorded start is the first line that
emitted code and not the whole module.

**What is missing.** Where the rest of `CDTASK` lives. The `HCLN` line deltas
desynchronise on several modules ([04](04-source-map.md)), so the module map in
this repository states first-byte offsets and does not claim extents. A full
decode of the delta stream would give exact module boundaries and let the 73 KB
of the code hunk that no module's first byte falls inside be attributed.

## 8. What is `PLINK/`?

One module, `PLINK/READDATA.S`, fifteen line-table entries, hunk offset
`0x1b70`. `PLINK` is presumably a Psygnosis in-house linker or loader library.
Nothing else on the disc uses the name and no other disc in this pipeline has
been from Psygnosis.

## 9. Where did `briefing` go?

**What is known.** `cd0:briefing.code` and `cd0:briefing.data` are in the
loader's file table at index 3, between `theatre` and `extro`, with a presence
flag of zero that the loader tests and honours. Nothing else on the disc
mentions a briefing: no module in `cosm`, no text, no overlay. The waystation
menu has a `MISSION OVERVIEWS` entry which leads to four pages of text inside
`waystat.code`.

**What is missing.** Whether the text pages replaced a briefing sequence, or
whether `briefing` was always going to be video and was folded into `cbmbuild`.
The 261 movies include several short repeated clips that could be either.

## 10. AKIKO on the format

Microcosm is **closed** as a candidate: zero references to `$00B80038` in 9.5 MB
of code, and a decoder that writes planar bitplanes directly, so no
chunky-to-planar conversion exists in the pipeline at all ([07](07-akiko.md)).

What that suggests is that the search should move away from FMV titles
altogether. A decoded-video game can have its pixels converted offline, once,
on a workstation; a game that rasterises at run time cannot. The question now
belongs to CD32-native 3D titles that render rather than replay, and it remains
open across the format.

## 11. The `.data` lump count word

The header of each `.data` overlay begins with a count word, and the offset
table is self-describing (`n = offset[0] / 4`). The two agree exactly on
`bigintro` (2/2), `intro` (10/10) and `theatre` (26/26) and differ by one or two
on the other twelve. The self-describing form is consistent everywhere and is
what [`tools/datalumps.py`](../tools/datalumps.py) uses; what the count word
counts instead is not established.
