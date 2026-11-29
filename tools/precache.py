#!/usr/bin/env python3
"""Rewrite the ASSETS list inside sw.js from what is on disk (assets/ + vendor/).

Run from the repo root after adding/changing any image, sound or font:
    python3 tools/precache.py
Each entry is [path, short content hash]; the service worker re-downloads a file
only when its hash changes, so a new release does not re-download 19 MB.
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ['assets', 'vendor']
EXT = {'.png', '.jpg', '.jpeg', '.webp', '.svg', '.mp3', '.ogg', '.m4a', '.wav', '.woff2', '.js', '.json'}

entries, total = [], 0
for d in DIRS:
    for dp, dns, fns in os.walk(os.path.join(ROOT, d)):
        dns.sort()
        for fn in sorted(fns):
            if os.path.splitext(fn)[1].lower() not in EXT:
                continue
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
            data = open(p, 'rb').read()
            total += len(data)
            entries.append([rel, hashlib.sha1(data).hexdigest()[:8]])

sw_path = os.path.join(ROOT, 'sw.js')
sw = open(sw_path, encoding='utf-8').read()
body = 'const ASSETS = [\n' + ',\n'.join(json.dumps(e) for e in entries) + '\n];'
new, n = re.subn(r'// @assets-start\n.*?\n// @assets-end', lambda m: '// @assets-start\n' + body + '\n// @assets-end', sw, flags=re.S)
if n != 1:
    sys.exit('markers // @assets-start / // @assets-end not found in sw.js')
open(sw_path, 'w', encoding='utf-8').write(new)
print(f'{len(entries)} files, {total / 1e6:.1f} MB')
