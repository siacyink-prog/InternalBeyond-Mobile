#!/usr/bin/env python3
"""Deploy ib-dmp-global v26 (pixel font fix). Run ON the RackNerd server
after copying dmp_global_v26.js and fusion-fonts.tar.gz to /tmp/.
- Extracts self-hosted Fusion Pixel shards to ib-sync/fonts/fusion-pixel/
  (OFL-1.1, LICENSE files kept alongside).
- Teaches apply-patch.py to copy fonts/ into site/fonts/ on every rebuild
  (idempotent block, same pattern as ib-imgedit.js).
- Swaps DMP_JS v25 -> v26, SW cache dmp25 -> dmp26, reruns apply-patch.
Rollback: restore apply-patch.py.bak-20261224-predmp26 over apply-patch.py
and rerun it (back to v25 + jsDelivr font); fonts dir may stay, harmless."""
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile

APPLY = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
SYNC_DIR = APPLY.parent
SITE = pathlib.Path('/srv/internalbeyond-mobile/site/index.html')
SW = pathlib.Path('/srv/internalbeyond-mobile/site/ib-sw.js')
NEW = pathlib.Path('/tmp/dmp_global_v26.js')
TARBALL = pathlib.Path('/tmp/fusion-fonts.tar.gz')

new = NEW.read_text()
assert 'ib-dmp-global v26' in new, 'v26 file not found at /tmp/dmp_global_v26.js'
assert '/fonts/fusion-pixel/12/font.css' in new and 'cdn.jsdelivr' not in new
assert 'ib-dash-wgt' in new and 'ib-font-set' in new, 'v25 features missing'

# --- fonts into ib-sync (source of truth, survives site rebuilds) ---
fonts_dst = SYNC_DIR / 'fonts' / 'fusion-pixel'
if fonts_dst.exists():
    shutil.rmtree(fonts_dst)
fonts_dst.mkdir(parents=True)
with tarfile.open(TARBALL) as tf:
    tf.extractall(fonts_dst)
shards = list(fonts_dst.rglob('*.woff2'))
assert len(shards) == 142, f'expected 142 shards, got {len(shards)}'
assert (fonts_dst / '12' / 'font.css').exists() and (fonts_dst / '10' / 'font.css').exists()
assert (fonts_dst / 'LICENSE.font.txt').exists(), 'OFL license missing'
print('fonts extracted:', fonts_dst, len(shards), 'shards')

src = APPLY.read_text()
m = re.search(r'DMP_JS = r""".*?</script>\s*"""', src, re.S)
assert m, 'DMP_JS block not found in apply-patch.py'
old_block = m.group(0)
assert 'ib-dmp-global v25' in old_block, 'current DMP_JS is not v25; stop and inspect'

backup = APPLY.with_name('apply-patch.py.bak-20261224-predmp26')
backup.write_text(src)
print('backup:', backup)

# --- teach apply-patch to copy fonts into site/ ---
FONT_BLOCK = '''
# pixel font shards: self-hosted same-origin (jsDelivr unreliable from CN)
_font_src = SYNC_DIR / "fonts"
if _font_src.exists():
    shutil.copytree(_font_src, SITE / "fonts", dirs_exist_ok=True)
    for _fp in (SITE / "fonts").rglob("*"):
        _fp.chmod(0o755 if _fp.is_dir() else 0o644)
'''
if 'pixel font shards: self-hosted' not in src:
    anchor = 'shutil.copy2(SYNC_DIR / "ib-imgedit.js", SITE / "ib-imgedit.js")'
    assert anchor in src, 'ib-imgedit copy anchor not found'
    src = src.replace(anchor, anchor + '\n' + FONT_BLOCK, 1)
    print('apply-patch.py: font copy block added')

src = src.replace(old_block, 'DMP_JS = r"""' + new.strip() + '"""', 1)
assert 'dmp25' in src, 'cache string dmp25 not found'
src = src.replace('dmp25', 'dmp26')
APPLY.write_text(src)
print('apply-patch.py updated: v26 block + cache dmp26')

r = subprocess.run([sys.executable, str(APPLY)], capture_output=True, text=True)
print(r.stdout[-2000:])
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit('apply-patch.py failed; rollback from backup')

html = SITE.read_text()
assert 'ib-dmp-global v26' in html, 'v26 not in built site'
assert '/fonts/fusion-pixel/12/font.css' in html, 'self-hosted font css not referenced'
assert 'cdn.jsdelivr' not in html.split('ib-dmp-global-js')[1].split('</script>')[0], 'CDN still in global layer'
assert '--serif:' in html and 'ib-font-status' in html, 'var override / status line missing'
assert 'ib-dash-wgt' in html and 'ib-font-set' in html, 'v25 features lost'
assert 'dmp26' in SW.read_text(), 'SW cache dmp26 not in ib-sw.js'
site_fonts = pathlib.Path('/srv/internalbeyond-mobile/site/fonts/fusion-pixel')
assert len(list(site_fonts.rglob('*.woff2'))) == 142, 'site fonts incomplete'

js = re.search(r'<script id="ib-dmp-global-js">(.*?)</script>', html, re.S).group(1)
pathlib.Path('/tmp/dmp_site_v26.js').write_text(js)
r = subprocess.run(['node', '--check', '/tmp/dmp_site_v26.js'], capture_output=True, text=True)
assert r.returncode == 0, 'node --check failed: ' + r.stderr
print('DEPLOY OK: v26 in site, SW dmp26, fonts in site, node --check passed')
