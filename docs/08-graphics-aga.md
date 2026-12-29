# 08 — Graphics: copper lists, bit depths, AGA

Produced by [`tools/copper.py`](../tools/copper.py); raw output in
[`notes/copper-lists.txt`](../notes/copper-lists.txt).

## The palette test comes back "neither", and that is the finding

The cheapest AGA test in this pipeline's checklist is which palette call the
program makes: `LoadRGB4` (graphics `-192`, 12-bit, OCS/ECS) against
`LoadRGB32` (`-882`, 24-bit, AGA). On Microcosm the answer is **neither**.
A histogram of every `jsr d16(a6)` in the code hunk finds `-222` (`LoadView`)
and `-270` (`WaitTOF`) and nothing else from `graphics.library`. The library is
opened so that the display can be taken away from Intuition, and after that the
program never calls it again.

Everything reaches the hardware through copper lists in the chip DATA hunk.
So on a disc like this the test has to be done on the copper lists themselves —
and there it is unambiguous.

## `COPPER/COLOURCOPPERLIST.S`: a 24-bit AGA palette

At hunk 1 offset `0x1c164`, 2,292 bytes: **256 colour registers written
twice**, with `BPLCON3` re-banked between every group of 32.

```
1c208  BPLCON3 <- 0000     bank 0, LOCT=0     COLOR00..COLOR31
1c28c  BPLCON3 <- 2000     bank 1
1c310  BPLCON3 <- 4000     bank 2
1c394  BPLCON3 <- 6000     bank 3
1c418  BPLCON3 <- 8000     bank 4
1c49c  BPLCON3 <- a000     bank 5
1c520  BPLCON3 <- c000     bank 6
1c5a4  BPLCON3 <- e000     bank 7
1c628  BPLCON3 <- 0200     bank 0, LOCT=1     COLOR00..COLOR31 again
1c6ac  BPLCON3 <- 2200     bank 1
   ...
1c9c4  BPLCON3 <- e200     bank 7
1ca48  BPLCON3 <- 0000     restore
```

Bits 15–13 of `BPLCON3` are the colour bank and bit 9 is `LOCT`. Eight banks of
32 registers gives 256 entries; writing all of them once with `LOCT` clear and
once with `LOCT` set gives each gun eight bits instead of four. That is the AGA
24-bit palette load, done in the copper rather than in `LoadRGB32`, and it is
512 copper `MOVE`s per palette change.

`INTERRUPTS/GLOBALVBLINT.S` walks that same list to fade: it steps through four
interleaved arrays of 32 words, twice, mapping each entry through a translation
table, once every two vertical blanks. Four arrays x 32 x 2 = 256 entries, the
same count from the other side.

This is the second disc in the pipeline with genuine 24-bit AGA palettes
(*The Speris Legacy* was the first), and the first where they are loaded without
`graphics.library` being involved at all.

## The display copper lists

Nine of them in the chip hunk, and the `B`/`C`/`D`/`E` naming turns out to be a
plane count:

| module | offset | `BPLCON0` | planes | colours | highest `BPLxPT` |
|---|---:|---:|---:|---:|---|
| `BBITCOPPERLIST.S` | `0x1ca58` | `5200` | 5 | 32 | `BPL5PT` |
| `CBITCOPPERLIST.S` | `0x1cac4` | `6200` | 6 | 64 | `BPL6PT` |
| `DBITCOPPERLIST.S` | `0x1cb38` | `7200` | 7 | 128 | `BPL7PT` |
| `EBITCOPPERLIST.S` | `0x1cbac` | `0210` | **8** | **256** | `BPL8PT` |
| `DOUBLECBITCOPPERLIST.S` | `0x1cc2c` | `6200` | 6 | 64 | `BPL6PT` |
| `DOUBLEDBITCOPPERLIST.S` | `0x1cca8` | — | 7 | 128 | `BPL7PT` |
| `DOUBLEEBITCOPPERLIST.S` | `0x1cd24` | — | 8 | 256 | `BPL8PT` |
| `LOGOCOPPERLIST.S` | `0x1cdac` | — | — | — | — |
| `DEBUGCOPPERLIST.S` | `0x1c0c4` | `1200` | 1 | 2 | `BPL1PT` |

`BPLCON0 = 0x0210` is the AGA encoding for eight planes: `BPU2..BPU0` in bits
14–12 are zero and `BPU3` in bit 4 is set. OCS and ECS stop at six planes and
have no bit 4. **Eight bitplanes is AGA and only AGA**, and the `EBIT` lists
also write `BPL7PTH/PTL` and `BPL8PTH/PTL`, which do not exist on earlier chip
sets.

Three further AGA-only registers appear across the lists:

* **`FMODE` (`$1FC`)** — `0x0000` and `0x4000` in the debug list, `0x400F` in
  `DOUBLECBITCOPPERLIST`, `0x0003` in `LOGOCOPPERLIST`. `0x000F` is the widest
  AGA fetch mode: 64-bit bitplane and sprite fetches, four times the OCS
  bandwidth.
* **`BPLCON4` (`$10C`)** — written in every display list, `0x0088` while the
  picture is on screen.
* **`DIWHIGH` (`$1E4`)** — `0x2000` and `0x2100`.

There is no ambiguity to leave open. Microcosm requires AGA, and unlike a title
with an A1200 floppy SKU it makes no attempt to degrade.

## The display window

`EBITCOPPERLIST`, the 256-colour list, in full:

```
BPLCON0 <- 0200          display off
BPLCON1 <- 0000
BPLCON2 <- 0264
BPLCON4 <- 0000
WAIT vp=64                       ; scanline 100
DDFSTRT <- 0030
DDFSTOP <- 00b0                  ; a 320-pixel fetch
BPL1PT .. BPL8PT <- 00006000     ; eight planes, patched at run time
BPL2MOD <- 0000
BPL1MOD <- 0000
BPLCON0 <- 0210                  ; display on, 8 planes
BPLCON4 <- 0088
INTREQ  <- 8800                  ; raise a copper interrupt
WAIT vp=f3                       ; scanline 243
INTREQ  <- 8800                  ; and another
BPLCON0 <- 0000                  ; display off
end
```

`DDFSTRT 0x30` / `DDFSTOP 0xb0` is the standard 320-pixel low-resolution fetch.
The picture is switched on at scanline 100 and off at 243, and two copper
interrupts are raised — one at the top of the picture and one at the bottom.
Those are what pace the player: the frame handlers block on a signal
([04](04-source-map.md)) and the interrupt service releases them.

`DEBUGCOPPERLIST` is a one-plane, two-colour list (`COLOR00` black,
`COLOR01` `0x0fff` white) with a 40-byte negative modulo, and it clears all
sixteen sprite registers. It is a text console, and it is the copper list the
program installs at start-up before anything else exists
([11](11-archaeology.md)).

## The frame handlers

`FRAMEHANDLERS/NONINTERACTIVE32.S` in full, from hunk offset `0x079be`:

```
clr.l    globals+$11e0
move.l   -$8(a4),d0             ; the CPAL pointer stashed by the chunk handler
beq      no_palette
  move.l d0,globals+$2070
  ori.l  #$0001,globals+$1278   ; command: new palette
  clr.l  -$8(a4)
no_palette:
ori.l    #$0010,globals+$1278   ; command: this plane count
ori.l    #$0800,globals+$1278   ; command: show
move.w   #1,globals+$1274
movea.l  SysBase,a6
move.l   globals+$11d4,d0
jsr      -318(a6)               ; Wait(signals)
moveq    #0,d0
rts
```

`globals+$1278` is a 32-bit command word consumed by
`VBLHOOKS/GLOBALVBLCOMMANDHANDLER.S` on the next vertical blank. The four
handlers set different bits:

| handler | plane bit | copper-list bit (single / double) | show bit |
|---|---|---|---|
| `NONINTERACTIVE32` | `0x0001` | `0x0010` | `0x0800` |
| `NONINTERACTIVE64` | `0x0002` | `0x0100` / `0x0020` | `0x0800` |
| `NONINTERACTIVE128` | `0x0004` | `0x0200` / `0x0040` | `0x0800` |
| `NONINTERACTIVE256` | `0x0008` | `0x0400` / `0x0080` | `0x0800` |

The single/double choice comes from `globals+$11da`, and it is why there are
`DOUBLE` variants of the C, D and E copper lists but not of B: 32-colour frames
are never double-buffered.

So the whole display pipeline is: `cd.device` DMAs a frame into a buffer, the
CDXL interrupt chains the ring, `DecrunchTask` expands the `CPIC` chunk into
bitplanes, the frame handler posts a command word and blocks, and the vertical
blank swaps the copper list and signals it back. No `graphics.library`, no
Intuition, no double-buffered `BitMap` — twelve copper lists and a command word.
