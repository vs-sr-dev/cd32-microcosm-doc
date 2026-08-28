# 02 — Timestamps

Produced by [`tools/timestamps.py`](../tools/timestamps.py); raw output in
[`notes/timestamps.txt`](../notes/timestamps.txt).

## Two clocks, and the usual pattern is inverted

```
PVD creation date          1978-01-26 09:30:04
root directory record      1978-01-01 00:00:00
every file                 1994-01-23 .. 1994-02-09
```

1 January 1978 is day zero of the AmigaDOS `DateStamp`. The PVD's date is day
26 of that epoch — 25 days of uptime and nine and a half hours — so **the
machine that ran ISOCD had never had its clock set**. The root directory record
is at the epoch exactly: hour, minute and second all zero.

Every file, by contrast, carries a real and self-consistent 1994 date. On the
other discs in this pipeline it goes the other way round: Marvin's files carry
the development log and its *directories* carry the mastering machine's wrong
clock; Prey's files were mostly on a wrong clock with a handful of real dates.
Microcosm is the first disc here where **the file dates are entirely
trustworthy and the descriptor's is not**.

The practical consequence is that this disc cannot be dated from its PVD at
all. The newest file is 1994-02-09 02:46:04, and that is the only date the
master can be pinned behind.

There is no need to go looking for a control disc or for an inherited earlier
release. Nothing here is years out of place, and the one field that is
impossible is impossible in the direction that identifies it immediately.

## The build log

Sorted by time, the 36 directory records are a legible three-session log.

```
1994-01-23 20:28:18          2048  /s/
1994-01-23 20:28:18             5  /s/startup-sequence
                                          -- twelve days --
1994-02-04 14:22:59     482934524  /cbmbuild
1994-02-04 15:37:35            11  /filelist.s          +4476s
1994-02-04 15:37:41            11  /filelist.i          +6s
                                          -- four and a half days --
1994-02-09 02:44:58        254060  /cosm
1994-02-09 02:44:59         47360  /first.code          +1s
1994-02-09 02:45:03        700892  /first.data          +4s
1994-02-09 02:45:04         69632  /level1.code         +1s
1994-02-09 02:45:09        711308  /level1.data         +5s
   ... level2 .. level5, waystat, bigintro, intro, theatre, extro ...
1994-02-09 02:45:49         32580  /eolb1.code          +1s
1994-02-09 02:45:52        428404  /eolb1.data          +3s
1994-02-09 02:45:52         33472  /eolb2.code
1994-02-09 02:45:55        482716  /eolb2.data          +3s
1994-02-09 02:45:56         32648  /eolb3.code          +1s
1994-02-09 02:45:59        437532  /eolb3.data          +3s
1994-02-09 02:46:00         32788  /eolb5.code          +1s
1994-02-09 02:46:04        758508  /eolb5.data          +4s
```

Three things fall out of it.

**The whole game was copied into the ISO tree in 66 seconds.** `cosm` and the
32 overlays, 9.5 MB, between 02:44:58 and 02:46:04 on the morning of Wednesday
9 February 1994. The gaps track the sizes — a 700 KB `.data` takes three to
five seconds, a 30 KB `.code` takes one — which puts the copy at roughly
150 to 200 KB/s. That is a hard disk, not a network and not a floppy.

**The video was built five days earlier and on its own.** `cbmbuild` is stamped
1994-02-04 14:22:59, alone, with no other file within seventy-four minutes of
it: a 483 MB file written in one operation with nothing else touched that
afternoon. Seventy-five minutes later the two eleven-byte `filelist` stubs
appear (see [11](11-archaeology.md)).

**The write order is the game's load order, not the alphabet.** `cosm` first,
then `first`, `level1` to `level5`, `waystat`, `bigintro`, `intro`, `theatre`,
`extro`, and the bosses last. Someone copied the files in the order they had
them, and the ISO layout re-sorted them alphabetically afterwards.

## The absences are visible in the log

There is **no gap in the sequence where `eolb4` would sit**. `eolb3.data` is
written at 02:45:59 and `eolb5.code` at 02:46:00, one second apart, at exactly
the rhythm of every other pair. The fourth end-of-level boss was not built and
then dropped from the ISO; on 9 February 1994 it did not exist. The same is
true of `briefing`, which has no slot anywhere in the log.

That matters because the loader's own file table still carries both names —
see [03](03-boot-and-loader.md). The names outlived the files by at least the
five days between the last build and the master.
