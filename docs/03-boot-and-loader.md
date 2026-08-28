# 03 — The boot chain and the loader

## Five bytes of boot script

```
/s/startup-sequence   5 bytes:   63 6f 73 6d 0a      cosm<LF>
```

That is the entire script. No `SetPatch`, no `NoOpenWB`, no redirection, no
publisher stub — the shortest boot script in this pipeline by a wide margin,
and the only one that does nothing but name the program. There is no `c/`
directory, no `libs/`, no `devs/`, no icon and no `IconX` entry point. The disc
has one directory and it holds one file.

Everything the checklist expects a CD32 boot chain to do, this disc does inside
`cosm` itself.

## /cosm

```
AmigaDOS hunk executable, 254,060 bytes
  hunk 0   CODE   106,232 bytes   any memory
  hunk 1   DATA   119,780 bytes   MEMF_CHIP
  RELOC32  22 relocations
  DEBUG    78 blocks  (1 index + 77 HCLN line tables)
```

Twenty-two relocations in a 106 KB code hunk. The code is written against a
base register — `a5` holds a globals block allocated at start-up and almost
every memory reference in the program is `d16(a5)` — so there is nothing for
the loader to relocate. This is hand-written assembler throughout; the source
file names in [04](04-source-map.md) are all `.S`.

The chip hunk is 119,780 bytes and holds the copper lists, the font and the
static artwork.

`cosm` uses **68020 addressing modes** — `lea (bd.l,PC),An` with a full
extension word appears in the first hundred bytes — so the binary will not run
on a 68000. On CD32 and A1200 that is free; it does mean there is no 68000
fallback path anywhere.

## Start-up, in order

From the disassembly of `cosm.s`, hunk offset `0x0000` to `0x01be`:

```
AllocMem  0x692c  MEMF_CLEAR          -> a5, the globals block
AllocMem  0x0100  MEMF_CHIP|MEMF_CLEAR
AllocMem  0x0104  MEMF_CLEAR
store SysBase and $dff000 into the globals
FindTask(NULL)                        -> the main task
CopyMem  three 46-byte structures     (Interrupt / task templates)
install exception vectors at $0C, $10 and $14
                                      (address error, illegal instruction,
                                       divide by zero)
lea $1c0c4 -> the DEBUG copper list, and make it the live one
AllocMem  0x0280  MEMF_CHIP|MEMF_CLEAR, and patch its address into that
                                       copper list at +$46 / +$4a
OpenLibrary("graphics.library",   0)  -> globals+$08   or fail
OpenLibrary("nonvolatile.library",0)  -> globals+$04   or fail
OpenLibrary("dos.library",        0)  -> globals+$0c   or fail
```

Three points.

**Version 0 on every `OpenLibrary`, and no fallback on any of them.** Each is
followed by `beq.w` to the failure handler. `nonvolatile.library` is a CD32
library and it is opened unconditionally: there is no guard, no "if this fails
carry on without saves" branch, nothing resembling the A1200 compatibility path
this pipeline has seen on discs with a floppy SKU. Combined with the 8-bitplane
AGA display ([08](08-graphics-aga.md)) and the missing `libs/` directory, the
binary is CD32-only by construction. `lowlevel.library` is opened later, in
`TASKS/CONSOLETASK.S`, with the same shape and the same absence of a guard.

**The failure handler prints a string on screen.** It is

```
lea      <"internal hardware error">,a0
movea.l  globals+$48a4,a1
jmp      (a1)
```

and `globals+$48a4` was loaded at start-up with the address of `DEBUG/PRINT.S`.
The retail build's error path is the debug printer. See
[11](11-archaeology.md).

**The exception vectors are hooked directly.** Address error, illegal
instruction and divide-by-zero all get handlers inside the program. There are
also eighteen `SetIntVector` calls in the code hunk: this program takes the
machine over completely and then puts its own interrupt table under it.

Immediately after the library opens, the classic take-over:

```
LoadView(NULL)          graphics.library -222
WaitTOF()               graphics.library -270
WaitTOF()
```

## freeanim.library

At hunk offset `0x07d8`, immediately before the CD is examined:

```
movea.l  SysBase,a6
lea      "freeanim.library",a1
moveq    #0,d0
jsr      -552(a6)         ; OpenLibrary
movea.l  d0,a1
jsr      -414(a6)         ; CloseLibrary
```

The result is never stored and never tested, and the library is not on the disc.
That is correct and documented behaviour, not a mistake: `freeanim.library` is
the **CD32 ROM library that owns the boot animation**, and per the *Amiga CD32
Developer Notes* (Commodore, 19 May 1993, chapter 3) the open/close pair *is*
the interface. `OpenLibrary` tells the animation to start shutting down and
returns immediately; `CloseLibrary` waits for it to finish; the gap between them
is where the title is supposed to do its initialisation. The notes also tell
developers not to error-check the open, so that the same binary still runs on a
plain Amiga with a CD-ROM where the library does not exist — which is exactly
what this code does.

What is unusual here is the **gap, which is zero**. Every other disc in this
pipeline opens `freeanim` first and closes it after its set-up; Microcosm has
already allocated its globals, hooked its exception vectors, installed a copper
list and opened three libraries by the time it gets here, and then puts the open
and the close four instructions apart with nothing between them. The position is
still right — the very next instruction is `LoadView(NULL)`, and the notes say
to do this before touching the display — but the game hands the boot animation
no time at all to fade out. See [11](11-archaeology.md).

## MAIN/LOOKATCD.S — turning file names into sector offsets

This is the only part of the program that uses AmigaDOS for anything, and it
uses it once.

```
Lock("cd0:cbmbuild", ACCESS_READ)         dos -84
  lock<<2 -> FileLock;  fl_Key = the file's first block
  globals+$b98 = fl_Key << 11             ; block * 2048 = byte offset
UnLock(lock)                              dos -90

then, for each entry in the file table:
  Lock(name)                              dos -84
  offset = fl_Key << 11
  Examine(lock, fib)                      dos -102
  size = fib->fib_Size    (FileInfoBlock +124)
  UnLock(lock)
  ... and the same again for the .data name that follows the .code name
```

`fl_Key` in an AmigaDOS `FileLock` on a CD-ROM filesystem is the file's first
block. Shifted left by eleven it becomes a byte offset into the raw disc. Once
`LOOKATCD` has run, the game has `{offset, length}` for every file it will ever
load and **never touches the filesystem again**: everything after this goes
through `cd.device` at absolute offsets.

That is why the boot script can be five bytes and why there is no `c/`
directory. It also means the disc's volume name is irrelevant to the game —
`cd0:` is the device, not the volume — which is presumably how a master called
`CDTV_TEST` got pressed without anybody noticing.

## The file table, and the two entries marked absent

The table `LOOKATCD` walks lives at hunk offset `0x0552`. Each entry is four
bytes: a presence word and a 16-bit offset to a pair of NUL-terminated names.

```
 #  flag   .code                  .data
 0  0000   (empty slot)
 1  0001   cd0:intro.code         cd0:intro.data
 2  0001   cd0:theatre.code       cd0:theatre.data
 3  0000   cd0:briefing.code      cd0:briefing.data     <-- absent
 4  0001   cd0:extro.code         cd0:extro.data
 5  0001   cd0:waystat.code       cd0:waystat.data
 6  0001   cd0:first.code         cd0:first.data
 7  0001   cd0:level1.code        cd0:level1.data
 8  0001   cd0:eolb1.code         cd0:eolb1.data
 9  0001   cd0:level2.code        cd0:level2.data
10  0001   cd0:eolb2.code         cd0:eolb2.data
11  0001   cd0:level3.code        cd0:level3.data
12  0001   cd0:eolb3.code         cd0:eolb3.data
13  0001   cd0:level4.code        cd0:level4.data
14  0000   cd0:eolb4.code         cd0:eolb4.data        <-- absent
15  0001   cd0:level5.code        cd0:level5.data
16  0001   cd0:eolb5.code         cd0:eolb5.data
17  0001   cd0:bigintro.code      cd0:bigintro.data
```

This is more than a leftover string. The loader tests the flag
(`tst.w (a3,d7.w*4)`) and skips the `Lock` when it is zero, so the shipped
executable **knows** those two assets are missing and is coded to step over
them. `eolb4` would have been the fourth end-of-level boss — the game ships
with `eolb1`, `eolb2`, `eolb3` and `eolb5`, and the numbering gap is visible in
the directory as well as in the table. `briefing` has no counterpart on the
disc at all.

The modules that would have driven them are still linked in: `cosm` contains
`LEVELS/EOLBDIE4.S`, `LEVELS/EOLBTWEEN4.S` and `LEVELS/EOLBKILLYOU4.S` with
real code in the CODE hunk ([04](04-source-map.md)).

## cd.device

`CDCODE/INITCD.S`, hunk offset `0x7c64`:

```
OpenDevice("cd.device", unit 0)          twice, into two IORequests
TD_MOTOR (9), io_Length = 1              motor on
CD_CONFIG (33)  with the tag list at 0x7d94:
        tag 2 -> 150
        tag 3 -> 150
        tag 5 -> 0
        tag 0 -> 0      (terminator)
CD_INFO (32), io_Length = 34
        require the two 16-bit fields at +2 and +4 to read 150,
        otherwise jump to the failure path
TD_ADDCHANGEINT (20), io_Length = 22, SendIO
        Interrupt with is_Code = CDCODE/DOOROPENINT.S, is_Data = globals
then install the CDXL frame interrupt (CDCODE/CDXLINT.S)
```

150 is 150 sectors per second — double speed, 307,200 bytes/s of user data.
The game sets it, then reads it back with `CD_INFO` and **refuses to run if the
drive does not report 150 in both fields**. The two tags set to 150 are the read
speed and the XL read speed in the CD32 `cd.device` configuration; the third
pair sets tag 5 to zero. Tag names are not asserted here — the raw pairs above
are what the disc contains.

## The commands the game issues

Every `io_Command` immediate written in the code hunk of `cosm`:

| value | command | where |
|---:|---|---|
| 2 | `CMD_READ` | 0x8258 — ordinary sector read for `.code` / `.data` |
| 9 | `TD_MOTOR` | 0x7cc8 |
| 20 | `TD_ADDCHANGEINT` | 0x7d4c — the door-open interrupt |
| 32 | `CD_INFO` | 0x7d04 |
| 33 | `CD_CONFIG` | 0x7ce4, 0x8140, 0x81ac |
| 36 | `CD_READXL` | 0x8354 — the video stream |
| 37 | `CD_READ` | 0x8168 |

No overlay writes an `io_Command` at all, so this is the complete list for the
disc. Two things are worth pulling out.

**`CD_READXL` is the video path.** The 483 MB stream is not read with
`CMD_READ` into a buffer and copied; it is handed to the CD32's own XL
streaming mode, which DMAs into a ring of buffers and calls an interrupt at
each block boundary. That interrupt is `CDCODE/CDXLINT.S`
([05](05-cbmbuild-container.md)).

**`CD_READ` is used as a seek.** At 0x8168 the game builds a `CD_READ` with
`io_Data = 0` and `io_Length = 1`, issues it with `SendIO`, waits on a signal,
and then calls `AbortIO` on it. It is a read it never intends to complete,
issued purely to move the head before the real transfer starts.

## Tasks

`cosm` creates four named tasks (`FUNCTIONS/MAKETASK.S`):

| task | source module |
|---|---|
| `MainTask` | `cosm.s` |
| `CDTask` | `TASKS/CDTASK.S` |
| `DecrunchTask` | `TASKS/DECRUNCHTASK.S` |
| `ConsoleTask` | `TASKS/CONSOLETASK.S` |

`CDTask` keeps the `CD_READXL` stream fed, `DecrunchTask` decodes frames
([06](06-video-codec.md)), `ConsoleTask` runs the menus and reads the pad
([10](10-input-and-saves.md)). They talk to each other with `Signal` and `Wait`
— 27 and 24 call sites respectively — and with message ports built by
`FUNCTIONS/INITMSGPORT.S`.
