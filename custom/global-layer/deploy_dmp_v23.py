#!/usr/bin/env python3
"""Deploy ib-dmp-global v23 (draggable ring-gauge dash float).
Run ON the RackNerd server after copying dmp_global_v23.js to /tmp/.
Rollback: restore apply-patch.py.bak-20261224-predmp23 over apply-patch.py
and rerun it."""
import pathlib
import re
import subprocess
import sys

APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
NEW = pathlib.Path('/tmp/dmp_global_v23.js')

src = APPLY.read_text()
new = NEW.read_text()
assert 'ib-dmp-global v23' in new, 'v23 file not found at /tmp/dmp_global_v23.js'
assert 'dsh-ring-fg' in new and 'bindDrag' in new
assert 'ib-font' in new and 'ib-dash-wgt' in new, 'v22 features missing'

m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found in apply-patch.py'
old_block = m.group(0)
assert 'ib-dmp-global v22' in old_block, 'current DMP_JS is not v22; stop and inspect'

backup = APPLY.with_name('apply-patch.py.bak-20261224-predmp23')
backup.write_text(src)
print('backup:', backup)

src = src.replace(old_block, 'DMP_JS = r"""' + new.strip() + '"""', 1)
assert 'dmp22' in src, 'cache string dmp22 not found'
src = src.replace('dmp22', 'dmp23')
APPLY.write_text(src)
print('apply-patch.py updated: v23 block + cache dmp23')

r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-2000:])
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit('apply-patch.py failed; rollback from backup')

html = SITE.read_text()
assert 'ib-dmp-global v23' in html, 'v23 not in built site'
assert 'dsh-ring-fg' in html, 'ring float not in built site'
assert 'ib-font-set' in html, 'pixel font card lost'
assert 'dmp23' in SW.read_text(), 'SW cache dmp23 not in ib-sw.js'

js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v23.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v23.js'], capture_output=True, text=True)
assert r.returncode == 0, 'node --check failed: ' + r.stderr
print('DEPLOY OK: v23 in site, SW dmp23, node --check passed')
