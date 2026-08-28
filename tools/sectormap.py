#!/usr/bin/env python3
"""Sector map of the Microcosm data track, built against the DECLARED volume
size, and the split of the whole disc between game, video and audio."""
import json, os, sys
SECT = 2048
root = sys.argv[1] if len(sys.argv) > 1 else '.'
t = json.load(open(os.path.join(root, '_work', 'tree.json')))
pvd = t['pvd']
vol = pvd['volume_space']
used = [None] * vol
def mark(lba, nsect, what):
    for i in range(lba, min(lba + nsect, vol)):
        used[i] = what
mark(0, 16, 'system area')
mark(16, 3, 'volume descriptors')
mark(19, 1, 'M path table'); mark(20, 1, 'L path table')
mark(21, 1, 'trademark block')
for r in t['records']:
    n = (r['size'] + SECT - 1) // SECT
    mark(r['lba'], max(n, 1), ('dir ' if r['dir'] else '') + r['path'])
mark(pvd['root_lba'], (pvd['root_size'] + SECT - 1) // SECT, 'root directory')
free = sum(1 for u in used if u is None)
print('declared volume  %d sectors = %d bytes' % (vol, vol * SECT))
print('image            %d sectors = %d bytes  (overrun %d sectors)' %
      (pvd['image_sectors'], pvd['image_bytes'], pvd['image_sectors'] - vol))
print('unclaimed inside the volume: %d sectors' % free)
runs = []
i = 0
while i < vol:
    if used[i] is None:
        j = i
        while j < vol and used[j] is None: j += 1
        runs.append((i, j - i)); i = j
    else: i += 1
for a, n in runs: print('  free run: LBA %d..%d  (%d sectors)' % (a, a + n - 1, n))
print()
files = [r for r in t['records'] if not r['dir']]
big = max(files, key=lambda r: r['size'])
gamebytes = sum(r['size'] for r in files if r['path'] != big['path'])
print('%-22s %12d bytes  %5.2f %% of the data track' %
      ('cbmbuild (video)', big['size'], 100 * big['size'] / (vol * SECT)))
print('%-22s %12d bytes  %5.2f %%' % ('all other files', gamebytes,
      100 * gamebytes / (vol * SECT)))
wav = [os.path.join(root, f) for f in os.listdir(root) if f.lower().endswith('.wav')]
if wav:
    aw = os.path.getsize(wav[0])
    tot = vol * SECT + aw
    print()
    print('audio track (track 2)  %d bytes = %.1f s of CD audio' % (aw, (aw - 44) / 176400))
    print('whole disc             %d bytes' % tot)
    for lbl, v in (('video (cbmbuild)', big['size']), ('game code+data', gamebytes),
                   ('Red Book audio', aw)):
        print('  %-20s %5.2f %%' % (lbl, 100 * v / tot))
