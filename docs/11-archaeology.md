# 11 — Archaeology

Leftovers, ghosts, placeholders, and what the disc says about the people who
made it.

## The volume is called `CDTV_TEST`

```
volume identifier      CDTV_TEST
volume set             (empty)
publisher              (empty)
application            (empty)
data preparer           - ISOCD 1.04 by Pantaray, Inc. USA -
```

Every free-text field in the primary volume descriptor is empty, and the one
that had to be filled in was filled in with a test name. This is a retail
Psygnosis release.

It got past everybody because nothing needs it. The boot script names `cosm`
with no path, and `cosm` reaches every file through `cd0:` — the device, not the
volume ([03](03-boot-and-loader.md)). A CD32 will boot a disc called anything.

## `/cbmbuild`

The 483 MB video file — 92.27 % of the data track, the entire content of the
game — is called `cbmbuild`. CBM is Commodore Business Machines. Somebody
encoded the video for the Commodore version of a game that also shipped on
Mega-CD, 3DO, PC and FM Towns, named the output after the build it was for, and
that name went onto the pressed disc as the game's largest asset.

The credits screen thanks **COMMODORE** by name.

## `filelist.i` and `filelist.s`

Two files in the root, eleven bytes each:

```
/filelist.i   66 69 6c 65 6c 69 73 74 2e 69 0a   "filelist.i\n"
/filelist.s   66 69 6c 65 6c 69 73 74 2e 73 0a   "filelist.s\n"
```

Each file contains its own name and nothing else. `.i` and `.s` are the
extensions of an assembler include file and an assembler source file, and
`cosm` contains a module called `CDCODE/FILELIST.S` which is a **3,444-line
generated source producing 60,120 bytes of table** — 56.6 % of all the code in
the executable ([04](04-source-map.md)).

So these are the stubs of the generator that wrote `filelist.s` and
`filelist.i`, left in the build directory and swept into the ISO tree. Their
timestamps put them 75 minutes after `cbmbuild` was written, which is when the
file table describing `cbmbuild` would have had to be regenerated.

## `freeanim.library`: correct, and with a zero-length gap

```
lea      "freeanim.library",a1
moveq    #0,d0
jsr      -552(a6)          ; OpenLibrary
movea.l  d0,a1
jsr      -414(a6)          ; CloseLibrary
```

Four instructions at hunk offset `0x07d8`, the handle never stored and never
tested. This is **not** a leftover, although it reads like one until you check:
`freeanim.library` is the CD32 ROM library that owns the boot animation, and per
the *Amiga CD32 Developer Notes* (Commodore, 19 May 1993) the open/close pair is
the whole interface. There is no function to call. Opening it starts the
animation shutting down, closing it waits for the shutdown to finish, and the
notes tell developers not to error-check the open so the binary still runs where
the library is absent.

What *is* worth recording is the gap. Every other disc in this pipeline opens
`freeanim` at the top of its start-up and closes it once its own set-up is done,
using the interval the notes describe. Microcosm has already done all of its
initialisation — globals, exception vectors, the debug copper list, three
libraries — before it gets here, and then executes the open and the close **four
instructions apart with nothing between them**. The position is right (the next
instruction is `LoadView(NULL)`) and the effect is that the boot animation is
given no time to fade.

## The retail build ships its debug console

Four modules that a release build has no reason to contain are linked in:

```
DEBUG/PRINT.S            39 line entries, hunk 0x03f76
DEBUG/NUM.S             293 line entries, hunk 0x042f0
DEBUG/DEBUGCOPPERLIST.S  40 line entries, chip 0x1c0c4
TASKS/CONSOLETASK.S     308 line entries, hunk 0x04622
```

`DEBUGCOPPERLIST` is a one-bitplane, two-colour display with a 40-byte negative
modulo and all sixteen sprite registers cleared — a text console. It is not
dormant: it is **the copper list `cosm.s` installs at start-up**, before the
libraries are opened, with a 640-byte chip buffer allocated and patched into it
at offsets `+$46` and `+$4a`.

And the printer is wired into every failure path in the program:

```
lea      <"internal hardware error">,a0
movea.l  globals+$48a4,a1        ; = DEBUG/PRINT.S
jmp      (a1)
```

The string `internal hardware error` occurs **195 times** on the shipped disc:

```
cosm           65        eolb1.code    12
level1.code    10        eolb2.code    18
level2.code    12        eolb3.code    17
level3.code    10        eolb5.code    18
level4.code    12        first.code    10
level5.code    10        waystat.code   1
```

Every failure the game can detect — a missing library, a drive that will not
report 150 sectors per second, a `CD_READXL` short read, a frame header whose
seventeen longwords do not sum to `'COSM'`, a `nonvolatile.library` store that
fails — prints those three words in a one-bitplane debug font and stops. It is
the only error message the product has, it is the developers' own, and it is
repeated 195 times because the macro that emits it inlines the string at every
call site.

`DEBUG/NUM.S`, at 293 line entries, is a number formatter. It has nothing to
print to in the shipped build except that console.

## `briefing` and `eolb4`

The loader's file table carries eighteen entries and two of them are marked
absent with a presence flag of zero ([03](03-boot-and-loader.md)):

```
 3  0000   cd0:briefing.code      cd0:briefing.data
14  0000   cd0:eolb4.code         cd0:eolb4.data
```

This is not a dead string. The loader tests the flag and skips the `Lock`. The
shipped code is written to work without them.

Three further pieces of evidence sit alongside:

* The overlays on the disc are `eolb1`, `eolb2`, `eolb3` and `eolb5` — the
  numbering gap is visible in the directory listing.
* `cosm` still contains `LEVELS/EOLBDIE4.S`, `LEVELS/EOLBTWEEN4.S` and
  `LEVELS/EOLBKILLYOU4.S` as linked modules with real code in the CODE hunk, at
  hunk offsets `0x02d74`, `0x02f6e` and `0x03654`. The fourth boss has death,
  transition and kill-you handlers in the executable and no assets.
* The build log ([02](02-timestamps.md)) shows no pause where `eolb4` would have
  been written. `eolb3.data` at 02:45:59 and `eolb5.code` at 02:46:00 are one
  second apart, the same rhythm as every other adjacent pair. It was not built
  and dropped; on 9 February 1994 it did not exist.

`briefing` has no counterpart anywhere — no overlay, no module, no text. It sits
in the table between `theatre` and `extro`, which is where a mission briefing
would go, and the waystation menu still has a `MISSION OVERVIEWS` entry that
leads to four pages of text inside `waystat.code` instead.

## The cheat page

`waystat.code` contains a fifth mission-overview page numbered zero:

```
MISSION OVERVIEW 0
WHAT A CHEAT
SO YOU FOUND THE CHEAT MODE DID YOU.
WELL DONE BUT I'M AFRAID IF YOU WANT TO CHEAT THEN I'M
GOING TO SUCK THE COLOUR FROM THE NICE GRAPHICS.
AS THEY SAY - THERE IS NO SUCH THING AS A FREE LUNCH
MAIN MENU
```

with `OPTION ACCEPTED` and `ACCESS DENIED` alongside it, three copies of each,
which is the shape of a code-entry screen with three attempts. The threat is
presumably literal: the 256-colour frame handler has 32-, 64- and 128-colour
siblings and a palette-blanking flag in the `CPAL` handler
([06](06-video-codec.md)).

## The credits

`waystat.code`, in full:

```
MICROCOSM CD32 (C)PSYGNOSIS 1994
MICROCOSM CD32 MAIN CREDITS

LEAD PROGRAMMER          STEWART SARGAISON
ASSISTANT PROGRAMMERS    RICHARD WEEKS
                         UNCLE PETE MARSHALL
MUSIC AND SFX            KEVIN COLLIER
MAIN GRAPHICS            JIM BOWERS
                         PAUL FRANKLIN
ADDITIONAL GRAPHICS      NIKKI BRIDGMAN
                         JIM MCMORROW
GAME DESIGN              STEWART SARGAISON
                         RICHARD WEEKS
                         UNCLE PETE MARSHALL
                         RUSSELL BARTLEY
GAME TESTING             JEFF CULSHAW
                         NEVIN GASTON

WITHOUT WHOM             PSYGNOSIS LONDON
                         CHRIS LUDWIG
                         SILICON GRAPHICS
                         COMMODORE
DIRECTOR OF CDROM DEVELOPMENT
                         IAN HETHERINGTON
```

Twelve named people for a CD32 conversion, with the title spelled `MICROCOSM
CD32` — this is a credit roll written for this version, not the original team's.

The "without whom" list is the interesting part. **Silicon Graphics** is where
Microcosm's 30,707 frames of pre-rendered flight were made, and its presence
here is the only trace on the disc of how the video came to exist
([07](07-akiko.md)). **Commodore** is thanked on a disc whose largest file is
named `cbmbuild`. **Ian Hetherington** is one of Psygnosis's two founders,
credited as Director of CDROM Development.

The credits are also the only place the disc mentions any other platform,
obliquely, by qualifying the title with `CD32`.

## No trace of the other releases

Checklist step 15, run over `cosm` and all seventeen `.code` overlays
([`tools/platsweep.py`](../tools/platsweep.py),
[`notes/platform-sweep.txt`](../notes/platform-sweep.txt)):

* no `3DO`, `MEGA`, `SEGA`, `TOWNS`, `MSDOS`, `IBM`, `A1200`, `DF0:`, `DH0:`,
  `DH1:`, `WORK:`, `SYS:` anywhere;
* the only volume-qualified paths in the whole disc are the eighteen `cd0:`
  names in the loader's file table;
* no absolute build path, no developer machine name, no source directory.

The two hits the sweep does report — `3DO` and `IBM`, once each, in
`eolb5.data` — are inside sampled audio, where three-letter sequences occur by
chance.

Microcosm shipped on five platforms and the CD32 build carries **nothing** from
the others in its file system or its strings. It is not a port of a port: it is
a CD32 program written against `cd.device` and the copper, reading a video
stream re-encoded into Amiga bitplanes. The only cross-platform fingerprint on
the disc is `SILICON GRAPHICS` in the credits and `cbmbuild` in the root.

## The sample library

Nine sample names survive with their base names intact, all inside
`extro.data`'s module `diddley` ([09](09-audio.md)):

```
CEEDEEKEY3.IFF   CEEDEEKEY4.IFF   CEEDEEKEY15.IFF   BIGSPAC2.IFF
LOOPY2.IFF       NEWBASS.IFF
SY-PERF-SCCLANK3.IFF   SY-PERF-SCCLANK4.IFF   SY-PERF-SCCLANK7.IFF
```

Everywhere else the 22-byte name fields have been blanked **except for the
`.IFF` extension**, which the packer wrote back at a fixed offset — so
`bigintro.data`'s twelve samples all read as `.IFF`. The escapees are a slice of
Kevin Collier's sample library: a numbered `CEEDEEKEY` series running to at
least 15, a `SY-PERF-SCCLANK` percussion set numbered to at least 7, and
`NEWBASS`, `LOOPY2` and `BIGSPAC2`.

The module titles are working names too: `introtune`, `amby1.3`, `cossi1.6`,
`cossimetal4`, `doooohhh`, `newlevel`, `yyyy`, `swinger`, `spider2.1`,
`levlbaddy1`, `graymm`, `diddley`.

## Typos in the shipped text

The mission text was not proof-read:

```
EVEN IF YOU FIND YOUR WAY OUT OF THE COMPLIDATED MAZE
THEIR BITTER ADVISARY.
KEEP YOUR SPRENGTH UP.
TRANSFERE TO S2-21 PRESSURE SUIT INITIATED.
SYSTEMS NOW POWERING UP THE SS-21 PRESSURE SUIT.
```

`COMPLIDATED`, `ADVISARY`, `SPRENGTH`, `TRANSFERE`, and the same pressure suit
called `S2-21` on one screen and `SS-21` on another. The audio option is spelled
`MUSIC AND FX` on one page and `MUSIC AND SFX` on another.

## Small things

* **The game installs its own 68k exception vectors** at `$0C`, `$10` and `$14`
  — address error, illegal instruction, divide by zero — and there are eighteen
  `SetIntVector` calls in the code hunk.
* **A read that is issued only to be aborted.** `cosm` builds a `CD_READ` with
  `io_Data = 0` and `io_Length = 1`, sends it, waits, and calls `AbortIO`. It is
  a seek primitive made out of a read.
* **The decoder alternates scan direction every frame** — one frame written
  top-down, the next bottom-up, with the row stride negated
  ([06](06-video-codec.md)).
* **Every frame header on the disc checksums to the ASCII string `'COSM'`**, and
  the game enforces it 30,707 times. Somebody chose that constant.
* **Level names in the overlays**: `CHAMBER 1`, `CROSSROADS 2`, `X JUNCTION1`,
  `X JUNCTION2`, `X JUNC 5`, `QUESTIONABLE STRAIGHT`, `ENTRY POINT`, `JUMP
  RESTART`, `LEVEL START`. Someone's map notes, shipped.
## A forgotten tool, named by its own output

Four sound effects were embedded as complete IFF 8SVX files rather than as raw
samples, so their `NAME` and `ANNO` chunks survived
([`notes/iff-samples.txt`](../notes/iff-samples.txt)):

```
redalert.iff    5,593 Hz  looping   ANNO "Audio Engineer"
alarmlo.iff     6,005 Hz  looping   ANNO "Audio Engineer"
carpast3.raw    7,919 Hz            ANNO "AudioMasterIV"
exec10b.raw    19,886 Hz            ANNO "AudioMasterIV"
```

`AudioMaster IV` is the Amiga sample editor, and it stamped its name into the
annotation chunk of two effects that were then pressed onto a retail CD without
anybody looking. `Audio Engineer` is a person's default annotation string on the
other two. Nothing in the game reads either chunk.

The `.raw` extensions on files whose contents are IFF are a second small
inconsistency in the same four files — the names came from a different stage of
the pipeline than the wrappers did.

`redalert.iff` is embedded eleven times: once in `/cosm` and once in each of ten
overlays.
