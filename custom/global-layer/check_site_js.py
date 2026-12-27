import re
html = open('/srv/internalbeyond-mobile/site/index.html', encoding='utf-8').read()
for name in ['ib-filesend-js', 'ib-toolcards-js']:
    m = re.search(r'<script id="%s">(.*?)</script>' % name, html, re.S)
    open('/tmp/%s.js' % name, 'w').write(m.group(1) if m else '')
    print(name, 'found' if m else 'MISSING')
print('fs2 in sw:', 'tc2-fs2' in open('/srv/internalbeyond-mobile/site/ib-sw.js', encoding='utf-8').read())
