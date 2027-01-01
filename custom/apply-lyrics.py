"""Run after apply-search: python3 custom/apply-lyrics.py /path/to/staged/site
Rollback: rebuild without this step. Lyrics range option for Music Together:
none / near (default, current behaviour) / around (±3 lines) / full song.
All three context builders (local/NCM/QQ) share IBMusicCore.nearLyrics.
"""
import sys
from pathlib import Path

site = Path(sys.argv[1])
page, sw = site/'index.html', site/'ib-sw.js'
html = page.read_text()
worker = sw.read_text()
if 'id="music-lyr-range"' in html:
    sys.exit('Already patched')

def sub(old, new, count=1):
    global html
    if html.count(old) != count:
        raise ValueError('Missing or ambiguous anchor (%d!=%d): %s' % (html.count(old), count, old[:70]))
    html = html.replace(old, new)

# 1. Range-aware nearLyrics (single definition shared by local/NCM/QQ context builders)
sub(
 "function nearLyrics(lyrics,sec,span){if(!lyrics||!Array.isArray(lyrics.segments))return[];span=span||12;return _musicCleanSegsM(lyrics.segments).filter(function(s){return Number(s.end)>=sec-span&&Number(s.start)<=sec+span}).slice(0,8)}",
 """function _lyrRangeM(){try{var v=localStorage.getItem('ib_lyr_range');return (v==='none'||v==='around'||v==='full')?v:'near'}catch(e){return 'near'}}
function _lyrLabelM(){var m=_lyrRangeM();return m==='full'?'整首歌词：':m==='around'?'当前歌词（前后各三句）：':'当前附近歌词：'}
function nearLyrics(lyrics,sec,span){if(!lyrics||!Array.isArray(lyrics.segments))return[];var mode=_lyrRangeM();if(mode==='none')return[];var segs=_musicCleanSegsM(lyrics.segments);if(mode==='full')return segs.slice(0,240);if(mode==='around'){var idx=-1;for(var i=0;i<segs.length;i++){if(Number(segs[i].start)<=sec)idx=i;else break}if(idx<0)idx=0;return segs.slice(Math.max(0,idx-3),idx+4)}span=span||12;return segs.filter(function(s){return Number(s.end)>=sec-span&&Number(s.start)<=sec+span}).slice(0,8)}""")

# 2. Dynamic labels in the three context builders
sub("(ly.source==='lrc'?'当前附近歌词：':'当前附近人声转写：')",
    "(ly.source==='lrc'?_lyrLabelM():'当前附近人声转写：')")
sub("out.push('当前附近歌词：\\n'+near.map", "out.push(_lyrLabelM()+'\\n'+near.map", count=2)

# 3. "none" mode must not claim lyrics are missing (NCM + QQ builders)
sub("else out.push('这首歌没有取到歌词。');",
    "else out.push(_lyrRangeM()==='none'?'（歌词发送已关闭，只告知曲目与进度。）':'这首歌没有取到歌词。');", count=2)

# 4. Settings UI: select under 正在播放注入 in the Music card
sub('<div class="sw2" id="music-share"></div></div>',
    '<div class="sw2" id="music-share"></div></div>'
    '<div class="f-group" style="margin:12px 0 0"><label>一起听歌时发给 TA 的歌词范围</label>'
    '<div class="sel"><select id="music-lyr-range">'
    '<option value="none">不发歌词（只告知曲目与进度）</option>'
    '<option value="near">当前附近几句（默认）</option>'
    '<option value="around">当前句前后各三句</option>'
    '<option value="full">整首歌词</option>'
    '</select></div>'
    '<p class="hint" style="margin:6px 0 0">随「正在播放注入」一起发送。整首适合聊前后呼应，但每条消息都会带上全文、更费额度；聊完记得切回。</p></div>')

# 5. Bind + persist (runs after main script; nearLyrics reads the same key at send time)
_tail = """<script id="ib-lyr-range-v1">(function(){var el=document.getElementById('music-lyr-range');if(!el)return;try{el.value=localStorage.getItem('ib_lyr_range')||'near'}catch(e){}el.addEventListener('change',function(){try{localStorage.setItem('ib_lyr_range',el.value)}catch(e){}})})();</script>
</body>"""
_i = html.rfind('</body>')
if _i < 0:
    raise ValueError('No </body>')
html = html[:_i] + _tail + html[_i + len('</body>'):]

key = "const IB_CACHE='"
if worker.count(key) != 1:
    raise ValueError('Unexpected SW version')
page.write_text(html)
sw.write_text(worker.replace(key, key + 'lyr1-'))
print('lyrics range patched')
