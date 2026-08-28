# 07 — AKIKO: the measurement

The CD32's AKIKO chip sits at `$00B80000` and provides, among other things, a
chunky-to-planar converter at `$00B80038`: write eight longwords of 8-bit
chunky pixels, read eight longwords of planar data back. It is the one piece of
hardware the CD32 has that no other Amiga has, and the standing question in this
pipeline is whether any shipped CD32 title used it.

Microcosm was one of the two best remaining candidates, for a structural reason:
its "3D" is decoded video, and a video decoder emits chunky pixels by nature. So
the question was never about a renderer — it was about the playback path.

## The measurement

[`tools/strs.py`](../tools/strs.py) and a direct byte scan over every executable
byte on the disc:

| file | `00 B8 00 38` | `00 B8 00 00` | `00 B8 00 3C` | `00 B8 00 40` |
|---|---:|---:|---:|---:|
| `cosm` (254,060 bytes) | **0** | 0 | 0 | 0 |
| `first.code` | 0 | 2 | 0 | 0 |
| `level1.code` … `level5.code` | 0 | 2 each | 0 | 0 |
| `bigintro/intro/theatre/extro/waystat/eolb*.code` | 0 | 0 | 0 | 0 |

**Zero occurrences of the chunky-to-planar port address in any executable byte
on the disc.** Not as an immediate, not as a `lea`, not in a pointer table, not
in the chip DATA hunk.

The `00 B8 00 00` hits are not references either. All twelve occur at the same
place in six different overlays, in the middle of an identical table of 16-bit
pairs:

```
00 d6 00 01  00 93 00 2d  00 d6 00 02  00 5d 00 5b
00 b8 00 00  00 66 00 5e  00 d4 00 01  00 98 00 30
```

`0x00b8` and `0x0000` are two adjacent words of a shared data table, not an
address. That is exactly the false positive the checklist warns about: the byte
pattern proves nothing, and the pointer loads and port references are what
count. There are none.

Over the whole 523 MB image the pattern `00 B8 00 38` occurs 489 times, all of
them inside `/cbmbuild`, which is 483 MB of compressed video data in which every
4-byte sequence occurs by chance. None is in a code region.

Also zero: the strings `AKIKO` and `akiko`, anywhere on the disc.

## Why, mechanically

The answer is not "they chose not to". It is that **there is no chunky pixel
anywhere in Microcosm's playback path to convert.**

`DECRUNCH/DECRUNCHER.S` — the routine the `CPIC` chunk handler branches to,
30,707 times over the game — writes planar bitplanes directly
([06](06-video-codec.md)). Its inner loop is ten `move.l (a3)+,(a0)+` per row,
its row stride is 40 bytes, and it advances by `0x1680` = 5,760 = 40 x 144 at
the end of each plane. The video on the disc is **already planar**, compressed
plane by plane, and the decoder's whole job is to expand it into chip RAM that
the copper list is already pointing at.

Feeding that through AKIKO would mean converting planar to chunky in order to
convert it back. The chip would be pure cost.

So the conversion did happen — but on whatever workstation rendered and encoded
the 30,707 frames, once per frame, in 1993, offline. The credits thank **Silicon
Graphics** ([11](11-archaeology.md)). By the time the data reached the CD32 it
was in the console's native format.

## Is there a software fallback?

The question does not arise: there is no conversion step at all, in hardware or
in software. The only pixel-format work in the program is the codec's own token
handlers, and they write planes.

## The answer

> **Microcosm does not touch AKIKO. Zero references to `$00B80038` in
> 9.5 MB of code across 33 executables and overlays, and the reason is
> structural: the disc's video is stored planar and decoded planar, so no
> chunky-to-planar conversion exists in the pipeline to accelerate.**

That closes Microcosm as an AKIKO candidate, and it does so with a mechanism
rather than a count. It also suggests the search should move away from FMV
titles: a decoded-video game is *less* likely to use AKIKO than a polygon game,
because a video encoder can be made to emit planar data offline and a renderer
cannot.

The remaining CD32-native 3D titles — ones that rasterise at run time rather
than replay — are where the question still lives. This document's open list
([12](12-open-questions.md)) keeps it there.
