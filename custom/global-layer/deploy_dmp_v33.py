#!/usr/bin/env python3
"""Deploy ib-dmp-global v33 (frame-skin bg restore + pairing no-verdict: check()
re-runs _pfApply for open conversation; fixSide actual-color latch).
Swaps DMP_JS v32 -> v33, SW cache dmp32 -> dmp33, reruns apply-patch.
NOTE: apply-patch resets index/SW, so apply-mirror.py must be rerun after
this (mirror post-patch), restoring mirror1- SW prefix.
Rollback: restore apply-patch.py.bak-20261229-predmp33, rerun it, rerun
apply-mirror.py (back to v30)."""
import pathlib, re, subprocess, sys
APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
NEW = pathlib.Path('/tmp/dmp_global_v33.js')
new = NEW.read_text()
assert 'ib-dmp-global v33' in new
assert 'fiveHourInfo' in new and '5 小时限额' in new and 'h5full' in new
assert 'finally{fetching=false;render()}' in new, 'v30 latch fix missing'
assert 'window._pfApply(_activeCfg.id)' in new and 'fixLatch' in new
assert 'frameBgCss' in new and 'svgFillLum' in new
assert 'ib-thread-equal' in new and 'ib_thread_equal' in new and '进对话回到上次话题' in new
assert 'ib-dash-wgt' in new and 'ib-font-set' in new
src = APPLY.read_text()
m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found'
assert 'ib-dmp-global v32' in m.group(0), 'current DMP_JS is not v32; stop'
backup = APPLY.with_name('apply-patch.py.bak-20261229-predmp33')
backup.write_text(src); print('backup:', backup)
src = src.replace(m.group(0), 'DMP_JS = r"""' + new.strip() + '"""', 1)
assert 'dmp32' in src
src = src.replace('dmp32', 'dmp33')
APPLY.write_text(src); print('apply-patch.py updated: v33 + dmp33')
r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-1500:])
if r.returncode != 0:
    print(r.stderr[-1500:]); sys.exit('apply-patch failed; rollback from backup')
html = SITE.read_text()
assert 'ib-dmp-global v33' in html and 'fiveHourInfo' in html
assert 'dmp33' in SW.read_text(), 'SW dmp33 missing'
js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v33.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v33.js'], capture_output=True, text=True)
assert r.returncode == 0, r.stderr
print('DEPLOY OK: v33 in site, SW dmp33, node --check passed (rerun apply-mirror next)')
