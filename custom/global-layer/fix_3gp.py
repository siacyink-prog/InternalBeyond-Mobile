import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()
print('before quoted count:', s.count("'3gp'"))
old = "caf:1,3gp:1,3gpp:1,mpga:1"
print('old present:', old in s)
s = s.replace(old, "caf:1,'3gp':1,'3gpp':1,mpga:1", 1)
if 'ib-cache-v8-sync1-img1-tc2-fs1' in s:
    s = s.replace('ib-cache-v8-sync1-img1-tc2-fs1', 'ib-cache-v8-sync1-img1-tc2-fs2')
p.write_text(s)
s2 = p.read_text()
print('after quoted count:', s2.count("'3gp'"))
print('fs2 present:', 'tc2-fs2' in s2)
