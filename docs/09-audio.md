# 09 — Audio

Produced by [`tools/datalumps.py`](../tools/datalumps.py); raw output in
[`notes/data-lumps.txt`](../notes/data-lumps.txt).

## Three audio paths, and one of them is never used

| path | used |
|---|---|
| ProTracker-style modules on Paula | **yes** — thirteen of them, one per overlay |
| 8-bit PCM inside `/cbmbuild` | **yes** — ten runs, 864,252 bytes |
| Red Book track 2 | **no** — 203 seconds the shipped code never plays |

## The `.data` overlays are music archives

Each `.data` file opens with a lump directory:

```
UWORD  count
UWORD  0
ULONG  0
ULONG  offset[n]        offsets relative to byte 8;
                        offset[0] is also the table length, so n = offset[0]/4
```

Lump 0 of almost every `.data` file is a **31-sample ProTracker module**: a
20-byte title, 31 sample records of 30 bytes (22-byte name, length in words,
finetune 0–15, volume 0–64, repeat start, repeat length), then the pattern order
and the patterns. Finetune and volume validate on 28 or more of the 31 samples in
every case, and every module carries the classic empty first sample with a
repeat length of 1.

The titles are the composer's own working names:

| overlay | module |
|---|---|
| `bigintro.data` | `introtune` |
| `intro.data` | *(none at lump 0)* |
| `theatre.data` | *(none at lump 0)* |
| `waystat.data` | `amby1.3` |
| `first.data` | `cossi1.6` |
| `level1.data` | `cossi1.6` |
| `level2.data` | `doooohhh` |
| `level3.data` | `cossimetal4` |
| `level4.data` | `newlevel` |
| `level5.data` | `yyyy` |
| `eolb1.data` | `levlbaddy1` |
| `eolb2.data` | `spider2.1` |
| `eolb3.data` | `swinger` |
| `eolb5.data` | `graymm` |
| `extro.data` | `diddley` |

`graymm` is Grey-M, the final boss the game's own text calls "AXIOM'S NEURAL
INTERCEPTION DEVICE". `levlbaddy1` is level-boss-1. `amby1.3` is the ambient
track for the waystation. `first.data` and `level1.data` carry the same module,
`cossi1.6`, under two different lump layouts. `yyyy` and `doooohhh` are what
they look like.

The lump table's count word and the self-describing `offset[0]/4` agree exactly
on some overlays (`bigintro` 2/2, `intro` 10/10, `theatre` 26/26) and differ by
one or two on the rest, so the count is not simply the number of table slots;
the tool uses the self-describing form, which is consistent everywhere.

## The sample names

Nine sample names survive with their base names intact, all in `extro.data`:

```
CEEDEEKEY3.IFF      CEEDEEKEY4.IFF     CEEDEEKEY15.IFF
LOOPY2.IFF          NEWBASS.IFF        BIGSPAC2.IFF
SY-PERF-SCCLANK3.IFF   SY-PERF-SCCLANK4.IFF   SY-PERF-SCCLANK7.IFF
```

Everywhere else the 22-byte sample-name fields have been **blanked except for
the `.IFF` extension**, so `bigintro.data`'s twelve samples read as
`.IFF`, `.IFF`, `.IFF`… The converter that packed the modules for the CD
overwrote the names but wrote the extension back at a fixed offset. The set that
escaped in `extro.data` is a snapshot of the composer's sample library: `SY-`
looks like a synth prefix, `SCCLANK` a percussion set, and `CEEDEEKEY` reads as
"CD key" spelled phonetically. See [11](11-archaeology.md).

## Four sound effects shipped as whole IFF files

Not everything was repacked. Four samples are embedded as **complete IFF 8SVX
files**, headers and all, inside the overlays — found by
[`tools/iffscan.py`](../tools/iffscan.py), raw output in
[`notes/iff-samples.txt`](../notes/iff-samples.txt):

| name | oneShot | repeat | rate | `ANNO` | in |
|---|---:|---:|---:|---|---|
| `redalert.iff` | 0 | 4,282 | 5,593 Hz | `Audio Engineer` | `cosm` and 10 overlays |
| `alarmlo.iff` | 0 | 1,586 | 6,005 Hz | `Audio Engineer` | 6 overlays |
| `carpast3.raw` | 18,280 | 0 | 7,919 Hz | `AudioMasterIV` | `intro.data` |
| `exec10b.raw` | 72,620 | 0 | 19,886 Hz | `AudioMasterIV` | `theatre.data` |

The `VHDR` is a standard 8SVX voice header (`samplesPerHiCycle` 32, one octave,
no compression, volume `0x00010000`); `redalert` and `alarmlo` have
`oneShotHiSamples` of zero and a non-zero repeat count, so they are looping
alarms, which is what an alert klaxon should be. `exec10b.raw` is 72,620 samples
at 19,886 Hz — 3.65 seconds, and by a wide margin the highest sample rate on the
disc — sitting in `theatre.data`, the overlay for the cinematic sequences.

The `ANNO` chunks are the find. Two of the four name the tool that made them,
**AudioMaster IV** — the Amiga sample editor — and the other two carry
`Audio Engineer`, which is somebody's default annotation string. Neither is used
by the game; they are IFF metadata that nothing strips, riding along in a
shipped CD32 title. See [11](11-archaeology.md).

`redalert.iff` is embedded in `/cosm` itself as well as in ten overlays, so the
same 4 KB alarm is on the disc eleven times.

## The replayer

Four modules do the audio:

* `AUDIO/VBLAUDIO.S` — 1,231 line-table entries, the largest hand-written module
  in the program.
* `MAIN/GLOBALAUDIO.S` — 247 entries.
* `INTERRUPTS/GLOBALAUDIOINT.S` — 152 entries.
* `MAIN/PT_RBFINTERRUPT.S` — 30 entries, at hunk offset `0x1630`.

`PT_RBF` is ProTracker driven by the serial port's receive-buffer-full
interrupt. Setting the serial receive rate and taking the RBF interrupt gives a
tempo source independent of the 50 Hz vertical blank, which is the standard
Amiga way to run a replayer at a musical tempo rather than a display one. That
this is a *separate* module from `VBLAUDIO` suggests both were available.

All four Paula channels are used. Counting 16-bit register displacements in the
code hunk:

```
AUD0LC   20      AUD1LC   32      AUD2LC  346      AUD3LC   29
AUD0LEN  11      AUD1LEN  17      AUD2LEN  45      AUD3LEN  13
AUD0PER  31      AUD0VOL 106
DMACON   37      INTENA   55      INTREQ   28
```

## The Red Book track

Track 2 is 35,809,200 bytes of 44.1 kHz 16-bit stereo — **203.0 seconds**,
15,225 sectors. Its per-second RMS is continuous music from 0 s to about 195 s
and then a clean fade to digital silence over the last eight seconds. It is a
real, finished, mastered piece of music.

**No code on the disc plays it.** Scanning every `io_Command` immediate in
`cosm` and in all seventeen `.code` overlays finds `CMD_READ`, `TD_MOTOR`,
`TD_ADDCHANGEINT`, `CD_INFO`, `CD_CONFIG`, `CD_READXL` and `CD_READ` — and no
`CD_PLAYTRACK` (38), `CD_PLAYMSF` (39), `CD_PLAYLSN` (40), `CD_PAUSE` (41) or
`CD_ATTENUATE` (45). There is no path from the program to the audio track.

This is not surprising once the rest of the disc is understood. A CD32 has one
mechanism: it cannot play track 2 while streaming 300 KB/s of video off track 1,
and Microcosm streams video essentially all the time. What is surprising is that
the track was cut anyway, and that it is 203 seconds of finished music rather
than a placeholder.

Whether track 2 is the same piece as `bigintro.data`'s `introtune` module is not
determined here — comparing a Red Book master against a ProTracker rendition
would need the audio itself, which this repository does not carry. It is left in
[12](12-open-questions.md).

## The PCM inside `cbmbuild`

Ten runs totalling 864,252 bytes, all between movies 198 and 209
([05](05-cbmbuild-container.md)). 8-bit signed PCM, full scale, with the
sample-to-sample statistics of speech or a musical sting rather than of noise.
They sit in the stream where a `CD_READXL` transfer would deliver them into the
same ring of buffers as the video, so the game gets them for free as part of the
same read.

Ten blocks out of 261 movies is a very small special case, and the fact that they
are all consecutive says they belong to one sequence rather than to a general
mechanism. No sample rate is recoverable from the container.

## The audio options the player sees

`waystat.code`, the waystation menu overlay, offers:

```
 MUSIC ONLY
 MUSIC AND FX
 MUSIC AND SFX
```

Three strings for what is presumably a two-state toggle plus a label, spelled
two different ways in the same program.
