#!/usr/bin/env python3
"""Add ib-dmp-global injection to apply-patch.py and bump SW cache."""
import pathlib

p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
src = p.read_text()
dmp_js = pathlib.Path('/tmp/dmp_global.js').read_text()

anchor = '''if 'id="ib-filesend-js"' not in html:
    html = html.replace("</head>", FS_JS + "\\n</head>", 1)'''
assert anchor in src, 'filesend anchor not found'

block = anchor + '''

# ---- ib-dmp-global v1: Dear My Poison true-global beautification layer ----
DMP_JS = r"""''' + dmp_js + '''"""
if 'id="ib-dmp-global-js"' not in html:
    html = html.replace("</head>", DMP_JS + "\\n</head>", 1)'''

if 'ib-dmp-global' not in src:
    src = src.replace(anchor, block, 1)

old_cache = 'ib-cache-v11-sync1-img1-tc4b-fs3'
new_cache = 'ib-cache-v11-sync1-img1-tc4b-fs3-dmp1'
assert old_cache in src, 'cache string not found'
src = src.replace(old_cache, new_cache)

p.write_text(src)
print('patched ok, dmp block:', 'ib-dmp-global-js' in src, 'cache:', new_cache in src)
