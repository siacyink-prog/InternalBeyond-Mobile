#!/usr/bin/env python3
"""Deploy ib-dmp-global v28 (bubble-lab preview respects scheme text
color). Run ON the RackNerd server after copying dmp_global_v28.js to
/tmp/. Swaps DMP_JS v27 -> v28, SW cache dmp27 -> dmp28, reruns
apply-patch.
Rollback: restore apply-patch.py.bak-20261227-predmp28 over
apply-patch.py and rerun it (back to v27)."""
import pathlib
import re
import subprocess
import sys

APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
NEW = pathlib.Path('/tmp/dmp_global_v28.js')

new = NEW.read_text()
assert 'ib-dmp-global v28' in new, 'v28 file not found at /tmp/dmp_global_v28.js'
assert 'body.dmp-fix-u #cv-msgs .m.user' in new, 'chat-scoped pairing fix missing'
assert 'function elShown' in new and "c.classList.contains('open')" in new, 'dash visibility fix missing'
assert 'c&&c.offsetParent' not in new, 'old offsetParent conv check still present'
assert '#blx-cur .m' not in new, 'lab preview still in pairing fix'
assert 'stop-color' in new, 'gradient frame parsing missing'
assert 'ib-dash-wgt' in new and 'ib-font-set' in new, 'v27 features missing'
assert '/fonts/fusion-pixel/12/font.css' in new and 'cdn.jsdelivr' not in new

src = APPLY.read_text()
m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found in apply-patch.py'
old_block = m.group(0)
assert 'ib-dmp-global v27' in old_block, 'current DMP_JS is not v27; stop and inspect'

backup = APPLY.with_name('apply-patch.py.bak-20261227-predmp28')
backup.write_text(src)
print('backup:', backup)

src = src.replace(old_block, 'DMP_JS = r"""' + new.strip() + '"""', 1)
assert 'dmp27' in src, 'cache string dmp27 not found'
src = src.replace('dmp27', 'dmp28')
APPLY.write_text(src)
print('apply-patch.py updated: v28 block + cache dmp28')

r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-2000:])
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit('apply-patch.py failed; rollback from backup')

html = SITE.read_text()
assert 'ib-dmp-global v28' in html, 'v28 not in built site'
assert 'function elShown' in html, 'dash visibility fix not in built site'
gjs = html.split('ib-dmp-global-js')[1].split('</script>')[0]
assert '#blx-cur .m' not in gjs, 'lab preview still in pairing fix on site'
assert 'body.dmp-fix-u #cv-msgs .m.user' in gjs, 'chat pairing fix lost'
assert 'stop-color' in gjs, 'gradient frame parsing lost'
assert 'ib-dash-wgt' in html and 'ib-font-set' in html, 'v27 features lost'
assert 'dmp28' in SW.read_text(), 'SW cache dmp28 not in ib-sw.js'
site_fonts = pathlib.Path('/srv/internalbeyond-mobile/site/fonts/fusion-pixel')
assert len(list(site_fonts.rglob('*.woff2'))) == 142, 'site fonts incomplete'

js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v28.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v28.js'], capture_output=True, text=True)
assert r.returncode == 0, 'node --check failed: ' + r.stderr
print('DEPLOY OK: v28 in site, SW dmp28, fonts intact, node --check passed')
