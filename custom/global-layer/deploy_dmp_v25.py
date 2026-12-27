#!/usr/bin/env python3
"""Deploy ib-dmp-global v25 (draggable floating home widget card).
Run ON the RackNerd server after copying dmp_global_v25.js to /tmp/.
Rollback: restore apply-patch.py.bak-20261224-predmp25 over apply-patch.py
and rerun it."""
import pathlib
import re
import subprocess
import sys

APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
NEW = pathlib.Path('/tmp/dmp_global_v25.js')

src = APPLY.read_text()
new = NEW.read_text()
assert 'ib-dmp-global v25' in new, 'v25 file not found at /tmp/dmp_global_v25.js'
assert 'dsh-ring-fg' in new and 'bindDrag' in new and 'bindWgtDrag' in new
assert 'ib-font' in new and 'ib-dash-wgt' in new, 'v22 features missing'

m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found in apply-patch.py'
old_block = m.group(0)
assert 'ib-dmp-global v24' in old_block, 'current DMP_JS is not v24; stop and inspect'

backup = APPLY.with_name('apply-patch.py.bak-20261224-predmp25')
backup.write_text(src)
print('backup:', backup)

src = src.replace(old_block, 'DMP_JS = r"""' + new.strip() + '"""', 1)
assert 'dmp24' in src, 'cache string dmp24 not found'
src = src.replace('dmp24', 'dmp25')
APPLY.write_text(src)
print('apply-patch.py updated: v25 block + cache dmp25')

r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-2000:])
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit('apply-patch.py failed; rollback from backup')

html = SITE.read_text()
assert 'ib-dmp-global v25' in html, 'v25 not in built site'
assert 'dsh-ring-fg' in html, 'ring float not in built site'
assert 'ib-font-set' in html, 'pixel font card lost'
assert 'floating card, NOT a desk grid item' in html, 'floating widget fix missing'
assert 'ABOVE the desk pager' not in html, 'old resident card code still present'
assert 'dmp25' in SW.read_text(), 'SW cache dmp25 not in ib-sw.js'

js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v25.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v25.js'], capture_output=True, text=True)
assert r.returncode == 0, 'node --check failed: ' + r.stderr
print('DEPLOY OK: v25 in site, SW dmp25, node --check passed')
