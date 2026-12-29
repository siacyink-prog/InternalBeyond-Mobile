#!/usr/bin/env python3
"""Deploy ib-dmp-global v30 (dashboard 5-hour limit line; ring brick-red
when 5h fully used). Run ON server after copying dmp_global_v30.js to /tmp/.
Swaps DMP_JS v29 -> v30, SW cache dmp29 -> dmp30, reruns apply-patch.
NOTE: apply-patch resets index/SW, so apply-mirror.py must be rerun after
this (mirror post-patch), restoring mirror1- SW prefix.
Rollback: restore apply-patch.py.bak-20261229-predmp30, rerun it, rerun
apply-mirror.py (back to v29)."""
import pathlib, re, subprocess, sys
APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
NEW = pathlib.Path('/tmp/dmp_global_v30.js')
new = NEW.read_text()
assert 'ib-dmp-global v30' in new
assert 'fiveHourInfo' in new and '5 小时限额' in new and 'h5full' in new
assert 'finally{fetching=false;render()}' in new, 'v29 latch fix missing'
assert 'ib-dash-wgt' in new and 'ib-font-set' in new
src = APPLY.read_text()
m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found'
assert 'ib-dmp-global v29' in m.group(0), 'current DMP_JS is not v29; stop'
backup = APPLY.with_name('apply-patch.py.bak-20261229-predmp30')
backup.write_text(src); print('backup:', backup)
src = src.replace(m.group(0), 'DMP_JS = r"""' + new.strip() + '"""', 1)
assert 'dmp29' in src
src = src.replace('dmp29', 'dmp30')
APPLY.write_text(src); print('apply-patch.py updated: v30 + dmp30')
r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-1500:])
if r.returncode != 0:
    print(r.stderr[-1500:]); sys.exit('apply-patch failed; rollback from backup')
html = SITE.read_text()
assert 'ib-dmp-global v30' in html and 'fiveHourInfo' in html
assert 'dmp30' in SW.read_text(), 'SW dmp30 missing'
js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v30.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v30.js'], capture_output=True, text=True)
assert r.returncode == 0, r.stderr
print('DEPLOY OK: v30 in site, SW dmp30, node --check passed (rerun apply-mirror next)')
