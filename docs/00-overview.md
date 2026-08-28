# 00 — Overview

*Microcosm*, Psygnosis, 1994, Amiga CD32. Two tracks: a 255,552-sector
`MODE1/2048` data track and 203 seconds of Red Book audio.

This is a documentation-only study of the disc's structure: the file system,
the executable, the video container, and what the code says about how the game
was built. No game asset, no audio, no graphic and no game code is reproduced
here. Every figure in these documents is produced by a script in
[`tools/`](../tools) and its raw output is kept in [`notes/`](../notes).

## The disc in one table

| | |
|---|---|
| Data track | 255,552 sectors declared, 255,777 in the image (225 zero sectors of overrun) |
| Audio track | 35,809,200 bytes of 44.1 kHz 16-bit stereo = **203.0 s** |
| Files | **34 files and one directory** — the smallest file count of any disc in the CD32 pipeline |
| Boot script | `s/startup-sequence`, **five bytes**: `cosm\n` |
| Executable | `/cosm`, 254,060 bytes, AmigaDOS hunk, with **77 source-file names still in it** |
| Video | `/cbmbuild`, **482,934,524 bytes = 92.27 % of the data track** |
| Game code + data | 9,563,231 bytes = 1.83 % of the data track |
| Unclaimed | 15,000 zero sectors at LBA 23–15022, and 32 zero sectors at the end |
| Mastered with | ISOCD 1.04 by Pantaray — data preparer field **empty** |
| Volume identifier | **`CDTV_TEST`** |
| PVD creation date | **1978-01-26 09:30:04** — the AmigaDOS epoch |
| File dates | 1994-01-23 to 1994-02-09 |

## What is actually on it

`cbmbuild` is one file holding **30,707 video frames in 261 separate movies**,
plus ten runs of raw 8-bit PCM. Every frame is 320 × 144 in up to 256 colours,
carried in an in-house chunked container whose every header is checksummed to
the literal `'COSM'`. The game reads it with the CD32's own `CD_READXL`
streaming mode and decodes it with a 12-opcode token interpreter that writes
**straight into Amiga bitplanes** — which is the reason the chunky-to-planar
port is never touched (see [07](07-akiko.md)).

The rest of the disc is a small, entirely conventional AGA game: one 254 KB
executable and seventeen pairs of `.code`/`.data` overlays, none of them
compressed, totalling 9.1 MB.

## Highlights

* **The volume is called `CDTV_TEST`.** A retail Psygnosis disc pressed with a
  test volume name.
* **`/cbmbuild`** — the 483 MB video file is named after the build it was made
  for: the Commodore build. The credits thank Commodore and Silicon Graphics.
* **Two assets are named in the shipped file table and marked absent.**
  `cd0:briefing.code`/`.data` and `cd0:eolb4.code`/`.data` sit in the loader's
  table with a presence flag of `0`. There is no fourth end-of-level boss and
  no briefing sequence on the disc.
* **`freeanim.library` is opened and closed four instructions apart**, with
  nothing between them. That pair is the documented CD32 interface for
  dismissing the boot animation — but every other disc in this pipeline puts its
  initialisation inside the gap, and Microcosm's gap is empty.
* **The retail build ships a debug console.** `DEBUG/PRINT.S`,
  `DEBUG/NUM.S`, `DEBUG/DEBUGCOPPERLIST.S` and `TASKS/CONSOLETASK.S` are all
  linked in, the debug copper list is the one installed at start-up, and
  **195 copies of the string `internal hardware error`** are spread across the
  executable and the overlays.
* **The executable still carries its whole source tree.** 77 `HUNK_DEBUG`
  blocks name every assembler file, with directories:
  `MAIN/`, `LEVELS/`, `CDCODE/`, `TASKS/`, `COPPER/`, `FRAMEHANDLERS/`,
  `DECRUNCH/`, `INTERRUPTS/`, `VBLHOOKS/`, `FUNCTIONS/`, `AUDIO/`, `DEBUG/`,
  `SYSTEM/`, `PLINK/`.
* **A hidden cheat page** with its own text: *"SO YOU FOUND THE CHEAT MODE DID
  YOU… I'M GOING TO SUCK THE COLOUR FROM THE NICE GRAPHICS."*
* **Every one of the 30,707 frame headers checksums correctly** to `'COSM'`,
  verified against the routine in `CDCODE/CDXLINT.S`.
* **The Red Book track is never played.** No `CD_PLAYTRACK`, `CD_PLAYMSF` or
  `CD_PLAYLSN` is issued anywhere on the disc; the 203-second music track sits
  there unused by the shipped code.
* **The mastering machine's clock was never set**, but the build machine's was:
  the PVD is stamped at the AmigaDOS epoch while every file carries a real 1994
  date. That is the inverse of the usual pattern.

## Documents

| | |
|---|---|
| [01](01-disc-and-filesystem.md) | The disc, the descriptor, the trademark block, the sector map |
| [02](02-timestamps.md) | The build log the timestamps make |
| [03](03-boot-and-loader.md) | Five bytes of boot script, and how `cosm` finds the CD |
| [04](04-source-map.md) | 77 source files recovered from the debug hunks |
| [05](05-cbmbuild-container.md) | The 483 MB container: frames, chunks, checksums, 261 movies |
| [06](06-video-codec.md) | The CPIC decoder |
| [07](07-akiko.md) | AKIKO: measured, and absent |
| [08](08-graphics-aga.md) | Copper lists, bit depths, frame handlers |
| [09](09-audio.md) | Four Paula channels, thirteen modules, one unused music track |
| [10](10-input-and-saves.md) | `lowlevel.library`, `nonvolatile.library`, `MCOSM`/`core` |
| [11](11-archaeology.md) | Leftovers, ghosts, credits and typos |
| [12](12-open-questions.md) | What is still open, with the measurement beside it |
