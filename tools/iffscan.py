#!/usr/bin/env python3
"""Find embedded IFF chunks in the .data overlays.

Several sound effects are stored as complete IFF 8SVX files -- VHDR, NAME,
ANNO and BODY -- rather than as raw samples, so their original file names and
their annotation chunks survived onto the disc.
"""
import os, re, struct, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
base = '_work/files'
pat = re.compile(rb'(NAME|ANNO|AUTH|VHDR|FORM|8SVX|BODY)(....)', re.S)
seen = {}
for f in sorted(os.listdir(base)):
    p = base + '/' + f
    if os.path.isdir(p) or f == 'cbmbuild': continue
    d = open(p, 'rb').read()
    for m in re.finditer(rb'VHDR\x00\x00\x00\x14(.{20})NAME\x00\x00\x00(.)(.*?)\x00', d, re.S):
        v = struct.unpack('>IIIHBBI', m.group(1))
        nlen = m.group(2)[0]
        name = m.group(3)[:nlen].decode('latin-1', 'replace')
        o = m.start()
        anno = ''
        a = d.find(b'ANNO', o, o + 200)
        if a > 0:
            al = struct.unpack('>I', d[a+4:a+8])[0]
            anno = d[a+8:a+8+al].split(b'\0')[0].decode('latin-1', 'replace')
        key = (name, v)
        seen.setdefault(key, []).append((f, o, anno))
print('%-16s %8s %8s %7s %6s %5s  %-16s  %s' %
      ('name', 'oneShot', 'repeat', 'perCyc', 'rate', 'oct', 'ANNO', 'found in'))
for (name, v), where in sorted(seen.items()):
    anno = where[0][2]
    print('%-16s %8d %8d %7d %6d %5d  %-16s  %s' %
          (name, v[0], v[1], v[2], v[3], v[4], anno,
           ', '.join(w[0] for w in where)))
