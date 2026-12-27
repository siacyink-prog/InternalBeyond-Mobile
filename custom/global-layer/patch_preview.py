import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()
old = "  function _install(){\n    if(typeof mdRenderHtml!=='function'||mdRenderHtml._tcWrapped)return;"
assert old in s, 'install anchor missing'
new = """  function _tcStrip(t){return String(t==null?'':t).replace(/⟦TC\\|[^⟧]*⟧/g,' ').replace(/\\s+/g,' ').trim()}
  function _install(){
    if(typeof _msgPreview==='function'&&!_msgPreview._tcWrapped){var _op=_msgPreview;var _wp=function(a,b){var r=_op(a,b);r=_tcStrip(r);return r||'[工具调用]'};_wp._tcWrapped=true;_msgPreview=_wp}
    if(typeof _mdStrip==='function'&&!_mdStrip._tcWrapped){var _os=_mdStrip;var _ws=function(t){return _os(_tcStrip(t))};_ws._tcWrapped=true;_mdStrip=_ws}
    if(typeof mdRenderHtml!=='function'||mdRenderHtml._tcWrapped)return;"""
s = s.replace(old, new, 1)
s = s.replace('ib-cache-v7-sync1-img1-tc1', 'ib-cache-v7-sync1-img1-tc2')
p.write_text(s)
print('ok')
