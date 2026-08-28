# 10 — Input and saves

## The pad: `lowlevel.library`, all seven buttons

`TASKS/CONSOLETASK.S` opens the library at hunk offset `0x465c`:

```
lea      "lowlevel.library",a1
moveq    #0,d0
jsr      -552(a6)              ; OpenLibrary
move.l   d0,globals+$10
beq      -> failure path
```

Version 0, no guard, no fallback — the same shape as the `nonvolatile.library`
open in `cosm.s` ([03](03-boot-and-loader.md)). If the library is not there the
program does not start.

`FUNCTIONS/READJOYPORT.S`, hunk offset `0x49d0`:

```
movea.l  globals+$10,a6        ; LowLevelBase
moveq    #1,d0                 ; port 1
jsr      -30(a6)               ; ReadJoyPort
move.l   d0,globals+$48e0
```

`-30` is the first function in `lowlevel.library` and it is `ReadJoyPort`. The
routine then tests eleven bits of the returned longword:

```
bit  0   up
bit  1   down
bit  2   left
bit  3   right
bit 17   play / blue ring
bit 18   reverse
bit 19   forward
bit 20   green
bit 21   yellow
bit 22   blue
bit 23   red
```

That is the whole CD32 controller: four directions and **all seven buttons**.
Nothing is left unread. The results are latched into eleven consecutive words
from `globals+$125c` upward, and the rest of the module (it is the second-largest
routine before the frame handlers) turns them into edge-triggered and
repeat-triggered events.

There is no fallback path that reads the joystick hardware directly. Compared
with the discs in this pipeline that shipped from a floppy master and kept a
two-button reader beside the seven-button one, Microcosm has one input path and
it is the console's.

## Saves: `nonvolatile.library`, app `MCOSM`, item `core`

`MAIN/NVL.S`, hunk offset `0x0300`. The two strings sit at `0x044c` and
`0x0452`, immediately before the module:

```
4d 43 4f 53 4d 00   "MCOSM"
63 6f 72 65 00      "core"
```

The flow, with `a6` = the `nonvolatile.library` base stored at `globals+$04`:

```
lea      "MCOSM",a0
lea      "core",a1
jsr      -30(a6)                  ; GetCopyNV
tst.l    d0
beq      create_new
  movea.l d0,a3                   ; the recovered record
  lea "MCOSM",a0 ; lea "core",a1
  moveq #0,d0 ; moveq #0,d1
  jsr  -48(a6)
  tst.l d0
  beq  -> "internal hardware error"
  move.w  (a3),d0                 ; word 0 of the record
  move.w  d0,globals+$8ae         ; keep it
  addq.w  #1,d0
  move.w  d0,(a3)                 ; and increment it
  lea "MCOSM",a0 ; lea "core",a1
  movea.l a3,a2 ; moveq #1,d0 ; moveq #0,d1
  jsr  -42(a6)                    ; write it back
  tst.l d0
  bne  ok
  bra  -> "internal hardware error"

create_new:
  AllocMem 10, MEMF_CLEAR         ; a ten-byte record
  clr.w   globals+$8ae
  lea "MCOSM",a0 ; lea "core",a1
  movea.l a3,a2 ; moveq #1,d0 ; moveq #0,d1
  jsr  -42(a6)
  tst.l d0
  bne  -> "internal hardware error"
  FreeMem(a3, 10)
```

Only the LVO offsets are certain. Taking `nonvolatile.library`'s functions in
their declared order — `GetCopyNV` at `-30`, then `FreeNVData`, `StoreNV`,
`DeleteNV` — `-42` is the store and `-48` the delete, and the sequence reads as
"fetch, delete the old copy, bump the counter, store it again". The observable
facts do not depend on the naming:

* the save item is **ten bytes**, allocated with `MEMF_CLEAR` when it does not
  exist;
* its **first word is read out, kept in the globals at `+$8ae`, incremented and
  written straight back**, every single time the game starts;
* the application name is `MCOSM` and the item name is `core`;
* **all three failure branches print `internal hardware error`** through the
  debug printer.

A counter that increments on every launch, in ten bytes of the console's NVRAM.
Whether the other eight bytes hold progress or are never written is not
determined here; the routine as disassembled touches only word 0.

`MCOSM` is also the only place on the disc where that abbreviation appears — it
does not show up in a version string, a file name or a credit.

## What is not there

* No `nonvolatile.library` guard, no "saves disabled" path, no second save
  format.
* No `lowlevel.library` `QueryKeys`, `SetJoyPortAttrs` or `AddKBInt` — only
  `ReadJoyPort`.
* No keyboard reader of any kind.
* No `CD_ATTENUATE`, so the pad's volume ring is not read either.

The game is a console program with one input device and one save slot, and it
does not pretend otherwise.
