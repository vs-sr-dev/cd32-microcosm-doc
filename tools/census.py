#!/usr/bin/env python3
"""Step 5 of the platform checklist, in the prescribed order: census BEFORE
magic numbers.

For every extracted file report Shannon entropy over the first 256 KB, the
first longword compared against the file size and size-4, and the offset of
the last non-zero byte.  A compressed file has high entropy and no tail of
zeros; a padded/uncompressed one usually has both.
"""
import os, sys, math, collections

root = sys.argv[1] if len(sys.argv) > 1 else '.'
base = os.path.join(root, '_work', 'files')
CAP = 256 * 1024

def entropy(b):
    if not b: return 0.0
    c = collections.Counter(b); n = len(b)
    return -sum(v / n * math.log2(v / n) for v in c.values())

rows = []
for dirpath, _, names in os.walk(base):
    for n in sorted(names):
        p = os.path.join(dirpath, n)
        sz = os.path.getsize(p)
        with open(p, 'rb') as fh:
            head = fh.read(CAP)
            if sz > CAP:
                fh.seek(-min(sz, 1 << 20), 2); tail = fh.read()
                toff = sz - len(tail)
            else:
                tail = head; toff = 0
        lw = int.from_bytes(head[:4], 'big') if sz >= 4 else 0
        last = len(tail) - 1
        while last >= 0 and tail[last] == 0:
            last -= 1
        last = toff + last
        rows.append((os.path.relpath(p, base).replace(chr(92), '/'), sz, entropy(head), lw,
                     'SIZE' if lw == sz else ('SIZE-4' if lw == sz - 4 else ''),
                     last, sz - 1 - last))
print('%-26s %10s %6s %12s %7s %10s %6s' %
      ('file', 'size', 'H', 'first_lw', 'match', 'last_nz', 'zpad'))
for r in sorted(rows, key=lambda r: -r[2]):
    print('%-26s %10d %6.3f %12d %7s %10d %6d' % r)
