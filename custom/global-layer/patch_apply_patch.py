import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()

# bump SW cache version so clients pick up the toolcard frontend
old = "sw = re.sub(r\"const IB_CACHE='[^']*';\", \"const IB_CACHE='ib-cache-v6-sync1-img1';\", sw, count=1)"
assert old in s, 'cache anchor missing'
s = s.replace(old, "sw = re.sub(r\"const IB_CACHE='[^']*';\", \"const IB_CACHE='ib-cache-v7-sync1-img1-tc1';\", sw, count=1)", 1)
old = 'print("ib-sw.js patched:", "ib-cache-v6-sync1-img1" in sw and "/sync/" in sw and "/ib-imgedit.js" in sw)'
assert old in s
s = s.replace(old, 'print("ib-sw.js patched:", "ib-cache-v7-sync1-img1-tc1" in sw and "/sync/" in sw and "/ib-imgedit.js" in sw)', 1)

# inject toolcard CSS + mdRenderHtml wrapper into index.html (after script-tag injections, before write)
anchor = 'idx.write_text(html, encoding="utf-8")'
assert anchor in s, 'idx write anchor missing'

inject = r'''
# ---- ib-toolcards v1: render adapter tool-card markers as TG-style cards ----
TC_CSS = """<style id="ib-toolcards-css">
details.tcard{display:block;margin:6px 0;border:1px solid var(--think-line,rgba(120,155,210,.45));border-left:3px solid var(--think,#51678f);border-radius:8px;background:rgba(120,155,210,.06);max-width:100%}
details.tcard summary{display:flex;align-items:center;gap:7px;padding:6px 10px;cursor:pointer;list-style:none;font-size:.82rem;color:var(--think,#51678f);user-select:none;-webkit-user-select:none}
details.tcard summary::-webkit-details-marker{display:none}
details.tcard .tcard-dot{width:7px;height:7px;border-radius:50%;background:#7a9cc6;flex:none}
details.tcard.st-run .tcard-dot{animation:tcardPulse 1.1s ease-in-out infinite}
details.tcard.st-ok .tcard-dot{background:#5da271}
details.tcard.st-err{border-left-color:#c66}.tcard.st-err .tcard-dot{background:#c66}
@keyframes tcardPulse{0%,100%{opacity:.35}50%{opacity:1}}
details.tcard .tcard-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
details.tcard .tcard-dur{margin-left:auto;font-size:.72rem;opacity:.75;flex:none}
details.tcard .tcard-st{font-size:.72rem;padding:1px 7px;border-radius:9px;border:1px solid currentColor;flex:none}
details.tcard .tcard-b{padding:2px 10px 8px 24px;font-size:.76rem;opacity:.85;line-height:1.5}
</style>"""
if 'id="ib-toolcards-css"' not in html:
    assert "</head>" in html
    html = html.replace("</head>", TC_CSS + "\n</head>", 1)

TC_JS = r"""<script id="ib-toolcards-js">
/* ib-toolcards v1: wrap mdRenderHtml to render ⟦TC|...⟧ markers as tool cards */
(function(){
  function _tcEsc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
  function _tcCard(m){
    var st=(m.status==='err')?'err':(m.status==='run'?'run':'ok');
    var stTxt=st==='run'?'进行中':(st==='err'?'失败':'完成');
    var dur='';
    if(m.dur){var d=+m.dur;dur=isNaN(d)?'':(d>=1000?((d/1000).toFixed(1)+'s'):(d+'ms'))}
    var det=_tcEsc(m.detail||'');
    if(dur)det+=(det?' · ':'')+'耗时 '+dur;
    return '<details class="tcard st-'+st+'"><summary><span class="tcard-dot"></span><span class="tcard-name">'+_tcEsc(m.label||m.kind||'工具')+'</span>'+(dur?'<span class="tcard-dur">'+dur+'</span>':'')+'<span class="tcard-st">'+stTxt+'</span></summary>'+(det?'<div class="tcard-b">'+det+'</div>':'')+'</details>';
  }
  function _install(){
    if(typeof mdRenderHtml!=='function'||mdRenderHtml._tcWrapped)return;
    var _orig=mdRenderHtml;
    var wrapped=function(text,partial){
      if(!text||String(text).indexOf('⟦TC|')<0)return _orig(text,partial);
      var cards={},order=[];
      var replaced=String(text).replace(/⟦TC\|([^⟧]*?)⟧/g,function(_,body){
        var f=body.split('|');
        var m={id:f[0]||'',status:f[1]||'',kind:f[2]||'',label:f[3]||'',detail:f[4]||'',dur:f[5]||''};
        if(!cards[m.id]){cards[m.id]=m;order.push(m.id);return '\n@@TCARD'+m.id+'@@\n'}
        cards[m.id]=m;return '';
      });
      var html=_orig(replaced,partial);
      for(var i=0;i<order.length;i++){
        var id=order[i],card=_tcCard(cards[id]);
        html=html.split('<p>@@TCARD'+id+'@@</p>').join(card).split('@@TCARD'+id+'@@').join(card);
      }
      return html;
    };
    wrapped._tcWrapped=true;
    mdRenderHtml=wrapped;
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_install);else _install();
  setTimeout(_install,500);setTimeout(_install,2000);
})();
</script>"""
if 'id="ib-toolcards-js"' not in html:
    assert "</head>" in html
    html = html.replace("</head>", TC_JS + "\n</head>", 1)

'''
s = s.replace(anchor, inject + anchor, 1)
p.write_text(s)
print('apply-patch.py updated')
