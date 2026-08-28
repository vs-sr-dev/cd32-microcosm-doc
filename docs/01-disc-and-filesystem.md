# 01 — The disc, the descriptor and the sector map

Produced by [`tools/isolist.py`](../tools/isolist.py) and
[`tools/sectormap.py`](../tools/sectormap.py); raw output in
[`notes/iso-listing.txt`](../notes/iso-listing.txt) and
[`notes/sector-map.txt`](../notes/sector-map.txt).

## The cue sheet

```
CATALOG 0000000000000
TRACK 01  MODE1/2048
TRACK 02  AUDIO   PREGAP 00:02:00
```

Thirteen zeros in the `CATALOG` line. That is the third disc in this pipeline
to carry a syntactically valid catalogue number that means nothing (after
*The Speris Legacy*, 1996, and *Liberation*, 1994). The field has three states,
and a present `CATALOG` line is not evidence of a barcode.

## The primary volume descriptor

```
system identifier      CDTV
volume identifier      CDTV_TEST
volume space           255,552 sectors
logical block size     2,048
path table size        20
L path table           20      (optional copy: 20)
M path table           19      (optional copy: 19)
root directory         LBA 22, 2,048 bytes
volume set             (empty)
publisher              (empty)
data preparer           - ISOCD 1.04 by Pantaray, Inc. USA -
application            (empty)
created                1978-01-26 09:30:04 +00:00
modified/expires/effective   NUL
```

Written twice, at sectors 16 and 17, with the terminator at 18. String fields
NUL-padded. Optional path-table pointers filled with the mandatory ones. All
three ISOCD 1.04 habits present, on a 1994 disc.

**The volume identifier is `CDTV_TEST`.** Not the title, not the genre, not the
medium — a test name. The application identifier, publisher and volume-set
fields are all empty, and the data preparer names nobody: the leading `" - "`
that this pipeline's notes attribute to the tool is all that is in front of
`ISOCD 1.04`. Whoever cut this master filled in nothing at all and left the
volume called `CDTV_TEST`. It is the second disc here with an empty preparer
(after the 1996 *Speris* master) and the first with a placeholder volume name.

The system identifier reads `CDTV` on a CD32 title, as it does on every other
disc in this pipeline.

## The trademark block

The application-use area at offset 883 holds the ISOCD shape:

```
offset 883:  00
offset 884:  46 53 00 00        "FS"
offset 888:  54 4D 00 14        "TM", 0x0014 = 20   (the fixed constant)
offset 892:  00 00 08 00        2,048 bytes
offset 896:  00 00 00 15        LBA 21
```

Following that pointer gives 2,048 bytes at LBA 21, and they are the standard
CD32 block:

```
SHA-1  c5ffcef2a5e33d2df606185823cd95d1c174d65f   whole sector
SHA-1  8d84115154d70360b3469acc99cdad3db0ed2c92   banner, 0x000..0x44C
SHA-1  690aae24a96b69659066e691d0b07db301260572   object file, 0x44C..0x7B8
```

All three match the other CD32-era discs in this pipeline byte for byte,
including the 876 bytes of stale `exec` object code with its debug symbols
still attached. Microcosm is the **sixth** CD32-era disc with this block and the
sixth identical copy; one disc (*Speris*, 1996) carries the CDTV device driver
instead. There is no `.TM` file in the root — the block is embedded only.

## The sector map

```
declared volume  255,552 sectors = 523,370,496 bytes
image            255,777 sectors = 523,831,296 bytes   (overrun 225 sectors, all zero)
unclaimed inside the volume: 15,032 sectors
  free run: LBA     23 .. 15022   (15,000 sectors)
  free run: LBA 255520 .. 255551  (32 sectors)
```

**The 32 zero sectors at the end are back.** Marvin, Prey CD32, Speris and
Legends all leave exactly 32; *Liberation* left 232 and this document recorded
that as a break in the pattern. Microcosm, at 255,552 sectors, is by a very
wide margin the largest volume in the set and it leaves **32**. So the size of
the volume does not drive the number, and *Liberation* stands as the single
outlier rather than as evidence that the figure scales.

**There are 15,000 unclaimed sectors between the trademark block and the first
file, and every byte of them is zero.** That is 30,720,000 bytes, 5.87 % of the
declared volume, and the root directory at LBA 22 is the last thing before the
gap; the first file starts at LBA 15023. 15,000 sectors is exactly 200 seconds
of CD frames. The audio track is 203.0 seconds. Whether that is a relationship
or a coincidence is left open in [12](12-open-questions.md) — the space is
zero, so there is nothing in it to read.

This is the second disc in the pipeline with a large zero gap ahead of the file
system (*Prey CD32* has 6,000 sectors = 80 seconds), and it is the second
reason on the format not to assume the volume begins where it usually does.

## What the space is spent on

Against the declared 523,370,496-byte data track:

| | bytes | share |
|---|---:|---:|
| `/cbmbuild` (video) | 482,934,524 | **92.27 %** |
| everything else (code + data + boot) | 9,563,231 | 1.83 % |
| the 15,000-sector zero gap | 30,720,000 | 5.87 % |

Against the whole disc, 559,179,740 bytes including the audio track:

| | share |
|---|---:|
| video | **86.36 %** |
| Red Book audio | 6.40 % |
| game code and data | 1.71 % |

The pipeline's running question was whether any CD32 title spends the disc on
the game rather than on what was poured over it. Microcosm answers it in a way
worth stating precisely: **the game itself is 9.1 MB, which sits inside the
2.7–13.3 MB band every other disc here occupies.** What is different is not the
game's size but that the thing filling the disc — 483 MB of video — *is* the
game's content rather than a soundtrack laid beside it. The band held for an
eighth disc; the 92 % is video the player is playing through, not music playing
over it.

## The file system

34 files and one directory. Every file lives in the root except
`s/startup-sequence`.

```
   LBA        size  date                  file
 15023      272344  1994-02-09 02:45:35   /bigintro.data
 15156        1428  1994-02-09 02:45:34   /bigintro.code
 15157      254060  1994-02-09 02:44:58   /cosm
 15282      428404  1994-02-09 02:45:52   /eolb1.data
 ...
 16510          11  1994-02-04 15:37:41   /filelist.i
 16511          11  1994-02-04 15:37:35   /filelist.s
 ...
 19213        2048  1994-01-23 20:28:18   /s/
 19711           5  1994-01-23 20:28:18   /s/startup-sequence
 19712   482934524  1994-02-04 14:22:59   /cbmbuild
```

Files are laid out alphabetically, so the on-disc order is not the write order.
`cbmbuild` sorts last and is therefore also physically last, which happens to
put the 483 MB stream in one contiguous run from LBA 19712 to the end of the
volume — the layout a streaming player wants, arrived at by alphabetical
accident.

The full listing is in [`notes/iso-listing.txt`](../notes/iso-listing.txt).
