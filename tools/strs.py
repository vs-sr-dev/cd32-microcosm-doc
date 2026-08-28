#!/usr/bin/env python3
"""Minimal `strings`: printable ASCII runs of >= N bytes, with file offsets."""
import sys
n = 4; args = [a for a in sys.argv[1:]]
if args and args[0].startswith('-n'):
    n = int(args[0][2:] or args.pop(1)); args.pop(0)
path = args[0]
off = int(args[1], 0) if len(args) > 1 else 0
lim = int(args[2], 0) if len(args) > 2 else 0
d = open(path, 'rb').read()
if lim: d = d[off:off + lim]
else:   d = d[off:]
cur = b''; start = 0
for i, c in enumerate(d):
    if 32 <= c < 127 or c == 9:
        if not cur: start = i
        cur += bytes([c])
    else:
        if len(cur) >= n: print('%08x  %s' % (off + start, cur.decode()))
        cur = b''
if len(cur) >= n: print('%08x  %s' % (off + start, cur.decode()))
