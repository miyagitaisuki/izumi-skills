#!/usr/bin/env python3
"""
Extract Google Drive file/folder IDs and names from a shared folder HTML page.
"""
import re, sys

def extract(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        html = f.read()
    html = html.replace('\\\\', '\\')
    last_name = None
    id2name = {}
    for m in re.finditer(r'aria-label="([^"]*)"|data-id="([^"]*)"', html):
        if m.group(1) is not None:
            lab = m.group(1)
            mm = re.match(r'^(.*?) (Text|Shared|folder|Unknown)$', lab)
            if mm:
                last_name = mm.group(1)
        else:
            fid = m.group(2)
            if fid and fid != '_gd':
                id2name[fid] = last_name
    files = set(re.findall(r'file/d/([A-Za-z0-9_-]+)/view', html))
    folders = set(re.findall(r'drive/folders/([A-Za-z0-9_-]+)', html))
    seen = {}
    for fid, name in id2name.items():
        seen.setdefault(fid, (name, 'id'))
    for fid in files:
        seen.setdefault(fid, (None, 'file'))
    for fid in folders:
        seen.setdefault(fid, (None, 'folder'))
    for fid, (name, kind) in sorted(seen.items()):
        print(f'{fid} | {kind} | {name or "<unnamed>"}')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python extract_drive_ids.py <drive_page.html>')
        sys.exit(1)
    extract(sys.argv[1])
"""