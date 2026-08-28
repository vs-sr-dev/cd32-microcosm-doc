# 05 — `/cbmbuild`: the container

482,934,524 bytes, 92.27 % of the data track, one file. Produced by
[`tools/animwalk.py`](../tools/animwalk.py),
[`tools/animscan.py`](../tools/animscan.py),
[`tools/animseq.py`](../tools/animseq.py) and
[`tools/cosmsum.py`](../tools/cosmsum.py); raw output in
[`notes/cbmbuild-scan.txt`](../notes/cbmbuild-scan.txt),
[`notes/cbmbuild-movies.txt`](../notes/cbmbuild-movies.txt) and
[`notes/cbmbuild-checksums.txt`](../notes/cbmbuild-checksums.txt).

## The census came first

Following the checklist's order, before any magic number was looked for:

```
file                             size      H     first_lw   match    last_nz   zpad
bigintro.data                  272344  7.174       131072             272343      0
extro.data                     266036  7.101        65536             266035      0
theatre.data                   643664  7.056      1703936             643663      0
cbmbuild                    482934524  6.204   1095649613             482934523   0
level1.data                    711308  6.037      3866624             711303      4
cosm                           254060  5.892         1011             254059      0
waystat.code                    21668  5.667            8              21667      0
...
s/startup-sequence                  5  2.322   1668248429                 4      0
```

Nothing on the disc reaches entropy 7.2. No first longword equals the file size
or the file size minus four. The `.data` files score 5.0–7.2, which is
sampled audio (they are ProTracker modules — [09](09-audio.md)), and the
`.code` files score 5.0–5.7, which is 68020 machine code. `cbmbuild` scores
6.204.

**Nothing on this disc is packed.** A magic scan afterwards confirms it: no
`RNC`, `IMP!`, `ATN!`, `PP20`, `PP11`, `XPKF`, `CrM!`, `LZX` or `SQSH` anywhere
in the image. Microcosm is the third disc in this pipeline with no compression
at all, and it fits the pattern exactly: **compression on this format tracks a
floppy origin, and this title has none.** It was made for CD from the start.

The one thing that *is* compressed is the video, and it is compressed by a codec
with no magic number, inside a container that has one.

## The frame

`cbmbuild` is a flat sequence of frames. Each frame begins with a 68-byte
header:

```
offset   size   field
  0x00      4   'ANIM'
  0x04      4   0
  0x08      4   0
  0x0c     44   ULONG lookahead[11]  -- the sizes of the next eleven frames
  0x38      4   checksum completion word
  0x3c      2   stream id
  0x3e      2   chunk count
  0x40      2   frame index within the movie
  0x42      2   0
```

Then the frame's chunks, each

```
offset   size   field
  0x00      4   chunk id: 'CPAL' or 'CPIC'
  0x04      4   payload length
  0x08      4   checksum completion word for this header
  0x0c      4   number of payload longwords to checksum, minus one
  0x10      4   checksum completion word for that payload prefix
  0x14      n   payload
```

so a chunk occupies `20 + length` bytes and there is no padding.

## The look-ahead table

The eleven longwords at `0x0c` are the sizes of the **next eleven frames**. Each
successive frame header shifts the window along by one:

```
frame 0 @0x0000   33b4 2e40 31dc 36f4 3bb4 3cec 4238 4568 4970 4910 4ecc
frame 1 @0x33f8   2dfc 31dc 36f4 3bb4 3cec 4238 4568 4970 4910 4ecc 5254
frame 2 @0x6238   3198 36f4 3bb4 3cec 4238 4568 4970 4910 4ecc 5254 5410
```

(`33b4` and the frame's real length `33f8` differ by exactly `0x44`, the header
size, because the table gives payload sizes.)

This is what makes the stream streamable on a 2x drive. The player always knows
how much data the next eleven frames will need before it has read any of them,
so it can size its buffers and keep the `CD_READXL` queue full without ever
looking ahead in the file.

## The checksum: every header sums to `'COSM'`

`CDCODE/CDXLINT.S`, the interrupt `cd.device` calls at each XL block boundary,
does this before anything else:

```
movea.l  globals+$1164,a4        ; the block that just arrived
move.l   #$434f534d,d0           ; 'COSM'
movea.l  a4,a0
moveq    #$10,d1
loop:    sub.l (a0)+,d0
         dbra d1,loop            ; 17 longwords
tst.l    d0
bne      -> error 5
```

Seventeen longwords is exactly the 68-byte frame header. The longword at `0x38`
is whatever value makes the other sixteen sum to `0x434F534D`. Verified by hand
on frame 0:

```
0x414E494D + 0 + 0
          + 33b4+2e40+31dc+36f4+3bb4+3cec+4238+4568+4970+4910+4ecc
          + 0x01FE5DAE + 2 + 0
          = 0x434F534D
```

**Checked across the whole file: 30,707 frame headers, 0 failures.**

The chunk headers get the same treatment in the dispatcher at hunk offset
`0x9670`: five longwords must sum to `'COSM'`, and then the first
`(longword at +0x0c) + 1` longwords of the payload plus the longword at `+0x10`
must sum to `'COSM'` as well. So every frame carries three independent integrity
checks, all of them the same 32-bit constant, and all of them enforced at
run time on a 1994 console. If the disc is scratched the player does not show a
corrupt frame; it takes an error branch.

The other two header fields are used too. The dispatcher at `0x960c` compares
the **stream id** at `0x3c` against a value in the globals and rejects the frame
if they differ, and the **chunk count** at `0x3e` is the loop counter for the
chunk walk.

## The chunk vocabulary

Two chunks, and the dispatcher at `0x96a8` accepts exactly two:

```
cmp.l  #$4350414c,d0    ; 'CPAL'
beq    ...
cmp.l  #$43504943,d0    ; 'CPIC'
beq    ...
bra    error
```

Measured over the whole file:

| | count | bytes | average |
|---|---:|---:|---:|
| `CPIC` | 30,707 | 468,407,152 | 15,254 |
| `CPAL` | 23,472 | 10,491,464 | 446 |

Every frame has a `CPIC`. 23,472 of 30,707 (76.4 %) also carry a `CPAL`, so
three frames in four change the palette. `CPAL` payloads run from 124 bytes
(31 entries) to 1,024 (256 entries) — it is a delta list, not a full palette.

## 261 movies

The frame index in the high word at `0x40` counts up from zero and **restarts**
when a new sequence begins. Segmenting on that restart:

```
261 movies, 30,707 frames, 482,070,272 bytes
smallest movie:      1 frame,     7,108 bytes
largest movie:   1,500 frames,    3,710,492 bytes
largest by size: 19,618,992 bytes over 1,302 frames
```

The stream id at `0x3c` takes the values 0, 1, 2 and 3. 254 movies are stream 0;
the others come in runs of `stream 1 (1 frame) / stream 2 (1 frame) /
stream 3 (n frames)` or `stream 1 (1 frame) / stream 2 (n frames)`, appearing
about a dozen times. These look like branch points — a short stub in one stream
followed by a longer continuation in another — but the player's use of the field
is only ever "reject the frame if it does not match", so what selects the value
is not visible from the container alone. It is left open in
[12](12-open-questions.md).

Several movie lengths repeat exactly: **290,328 bytes over 20 frames** occurs
sixteen times, **286,168 over 20** eight times, **151,388 over 10** six times.
Short, identically sized clips reused as transitions between areas.

The full 261-row table is in
[`notes/cbmbuild-movies.txt`](../notes/cbmbuild-movies.txt).

## The ten runs of raw PCM

99.821 % of `cbmbuild` parses as frames. The remaining 864,252 bytes are ten
runs between frames that carry no `ANIM` header:

```
0x012b5eb64     70,080 bytes
0x013384ea8     68,992
0x013667288    147,064
0x013b51b10     88,748
0x0141144bc    212,938
0x0145b464a     34,238
0x0149f750c     20,364
0x014b7c330    173,308
0x014f06cc0     25,346
0x015272646     23,174
```

The content is 8-bit signed PCM: mean absolute sample-to-sample difference of
7.96 over the first run, full scale, 7,152 zero crossings in 70 KB. It is
audio, not a parse failure — the frame before each run ends cleanly on a chunk
boundary and the frame after it begins cleanly.

All ten sit inside one stretch of the file, between movies 198 and 209, one run
before each of eleven consecutive movies. That is a single sequence of the game
with speech or a sting laid in beside the picture, in a part of the file that is
otherwise identical in structure to the rest. Nothing anywhere else in the
483 MB does this.

The sample rate is not recoverable from the container — the runs carry no header
of their own — so the total duration is not stated here. See
[12](12-open-questions.md).

## What the numbers mean for playback

```
video payload                     482,070,272 bytes over 30,707 frames
average per frame                      15,699 bytes
largest frame                          40,224 bytes
drive throughput set by CD_CONFIG     307,200 bytes/s  (150 sectors/s, 2x)
```

At a saturated 2x drive the whole stream takes **26 minutes 9 seconds**, which
puts a ceiling of **19.57 frames per second** on the average across the disc.
The largest single frame is 40,224 bytes, which at any rate above 7.6 fps
exceeds what the drive delivers in a frame time — hence the ring of buffers in
`CDCODE/CDXLINT.S` and the eleven-frame look-ahead in the header.

The exact display rate is not asserted here; the frame handlers block on a
signal from the vertical-blank interrupt rather than counting a fixed divider in
any place this study located ([12](12-open-questions.md)).
