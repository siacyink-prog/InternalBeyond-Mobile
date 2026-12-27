#!/usr/bin/env python3
"""Deploy ib-dmp-global v19 (bubble fixes decoupled from Dear My Poison skin).

Run ON the RackNerd server after copying dmp_global_v19.js to /tmp/:
    cp apply-patch.py backup, swap the DMP_JS block, bump SW cache
    dmp18 -> dmp19, rerun apply-patch.py, verify the built site.

Rollback: restore /srv/racknerd-telegram/ib-sync/apply-patch.py.bak-20261221-predmp19
over apply-patch.py and rerun it.
"""
import pathlib
import re
import subprocess
import sys

APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
V19 = pathlib.Path('/tmp/dmp_global_v19.js')

src = APPLY.read_text()
v19 = V19.read_text()
assert 'ib-dmp-global v19' in v19, 'v19 file not found at /tmp/dmp_global_v19.js'
assert 'ib-bubfix-css' in v19

m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found in apply-patch.py'
old_block = m.group(0)
assert 'ib-dmp-global v18' in old_block, 'current DMP_JS is not v18; stop and inspect'

backup = APPLY.with_name('apply-patch.py.bak-20261221-predmp19')
backup.write_text(src)
print('backup:', backup)

src = src.replace(old_block, 'DMP_JS = r"""' + v19.strip() + '"""', 1)
assert 'dmp18' in src, 'cache string dmp18 not found'
src = src.replace('dmp18', 'dmp19')
APPLY.write_text(src)
print('apply-patch.py updated: v19 block + cache dmp19')

r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-2000:])
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit('apply-patch.py failed; rollback from backup')

html = SITE.read_text()
assert 'ib-dmp-global v19' in html, 'v19 not in built site'
assert 'ib-bubfix-css' in html, 'bubfix style id not in built site'
assert 'dmp19' in SW.read_text(), 'SW cache dmp19 not in ib-sw.js'

js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v19.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v19.js'], capture_output=True, text=True)
assert r.returncode == 0, 'node --check failed: ' + r.stderr
print('DEPLOY OK: v19 in site, SW dmp19, node --check passed')
