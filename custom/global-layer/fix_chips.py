import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()
old = """  function drawChips(){
    var strip=document.getElementById('cv-attach-strip');if(!strip)return;"""
assert old in s
new = """  function drawChips(){
    var strip=document.getElementById('cv-attach-strip');if(!strip)return;
    strip.querySelectorAll('.fs-chip').forEach(function(el){el.remove()});"""
s = s.replace(old, new, 1)
s = s.replace('ib-cache-v8-sync1-img1-tc2-fs2', 'ib-cache-v8-sync1-img1-tc2-fs3')
p.write_text(s)
print('ok')
