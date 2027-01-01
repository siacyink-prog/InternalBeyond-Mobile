#!/usr/bin/env python3
"""Reapply the IB cloud-sync patch to the served IB files.
Copies pristine upstream files from source/ to site/, then:
  - injects <script src="/sync/ib-sync.js"> before </head> in index.html
  - injects <script src="/ib-imgedit.js"> before </head> and copies ib-imgedit.js to site/
  - bumps the SW cache version and makes the SW bypass /sync/ paths and /ib-imgedit.js
Run after every IB upstream update. Originals kept as *.bak-presync.
"""
import pathlib, re, shutil, sys

BASE = pathlib.Path("/srv/internalbeyond-mobile")
SRC, SITE = BASE / "source", BASE / "site"
SYNC_DIR = pathlib.Path("/srv/racknerd-telegram/ib-sync")

for name in ["index.html", "ib-sw.js"]:
    bak = SITE / f"{name}.bak-presync"
    if not bak.exists():
        shutil.copy2(SITE / name, bak)
    shutil.copy2(SRC / name, SITE / name)

# image editor script: served from site root, never SW-cached
shutil.copy2(SYNC_DIR / "ib-imgedit.js", SITE / "ib-imgedit.js")

# pixel font shards: self-hosted same-origin (jsDelivr unreliable from CN)
_font_src = SYNC_DIR / "fonts"
if _font_src.exists():
    shutil.copytree(_font_src, SITE / "fonts", dirs_exist_ok=True)
    for _fp in (SITE / "fonts").rglob("*"):
        _fp.chmod(0o755 if _fp.is_dir() else 0o644)


idx = SITE / "index.html"
html = idx.read_text(encoding="utf-8")
tag = '<script src="/sync/ib-sync.js"></script>'
if tag not in html:
    assert "</head>" in html, "no </head> anchor"
    html = html.replace("</head>", tag + "\n</head>", 1)
tag2 = '<script src="/ib-imgedit.js?v=122"></script>'
html = html.replace('<script src="/ib-imgedit.js"></script>', tag2)
if tag2 not in html:
    assert "</head>" in html, "no </head> anchor"
    html = html.replace("</head>", tag2 + "\n</head>", 1)

# ---- ib-toolcards v1: render adapter tool-card markers as TG-style cards ----
TC_CSS = """<style id="ib-toolcards-css">
 .tc-line{display:flex;align-items:center;gap:6px;padding:4px 0;font-size:.76rem;line-height:1.45;color:inherit;cursor:pointer}
.tc-line:active{opacity:.65}
.tc-ic{display:flex;flex:none;opacity:.9}
.tc-ic svg{width:14px;height:14px;stroke:currentColor;fill:none}
.tc-line.st-run .tc-ic{animation:tcardPulse 1.1s ease-in-out infinite}
@media(prefers-reduced-motion:reduce){.tc-line.st-run .tc-ic{animation:none}}
.tc-name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-right:auto}
.tc-dur,.tc-st{font-size:.7rem;opacity:.72;flex:none}
.tc-line.st-err .tc-st{font-weight:700;opacity:1;text-decoration:underline dotted}
.tc-det{padding:0 0 4px 20px;font-size:.72rem;opacity:.85;overflow-wrap:anywhere;line-height:1.5}
.tc-txt{white-space:pre-wrap;word-break:break-word}
.tc-ops{margin-top:2px}
@keyframes tcardPulse{0%,100%{opacity:.35}50%{opacity:1}}
/* hx1: chat must never pan sideways. #cv-msgs only sets overflow-y:auto, so
   overflow-x computes to auto and any over-wide child (live-preview card is
   width:420px and the rule below used to strip its max-width:100%) makes the
   whole message list horizontally scrollable — bubbles clipped on the left,
   background exposed on the right. Lock x, keep cards/media inside. */
#cv-msgs{overflow-x:hidden;overscroll-behavior-x:none}
#cv-msgs .mrow,#cv-msgs .m{min-width:0}
#cv-msgs .m{overflow-wrap:anywhere}
#cv-msgs img,#cv-msgs video,#cv-msgs iframe{max-width:100%}
#cv-msgs .ws-op-card{background:transparent!important;border:none!important;border-radius:6px;padding:2px 2px;margin:2px 0;max-width:100%;box-sizing:border-box;box-shadow:none!important}
#cv-msgs .ws-op-card::before{display:none}
#cv-msgs .ws-op-card .ws-op-text{font-size:.84rem}
#cv-msgs .ws-op-card .ws-op-detail{padding-left:24px}
/* tc9: streaming think area is natively open with max-height:none and repainted
   full-text every frame — cap it to a small tail window while live (JS pins
   scroll to bottom) so it stops exploding; user tap (tk-tap) uncaps it,
   done state keeps IB's native auto-collapse. */
#cv-msgs .think.tk-live:not(.tk-tap) .think-b{max-height:5.4em;overflow:hidden;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 1.6em);mask-image:linear-gradient(to bottom,transparent 0,#000 1.6em);transition:max-height .35s ease}
@media(prefers-reduced-motion:reduce){#cv-msgs .think.tk-live:not(.tk-tap) .think-b{transition:none}}
</style>"""
if 'id="ib-toolcards-css"' not in html:
    assert "</head>" in html
    html = html.replace("</head>", TC_CSS + "\n</head>", 1)

TC_JS = r"""<script id="ib-toolcards-js">
(function(){
try{
var TC_RE=/⟦TC\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^⟧]*)⟧/g;
function _tcEsc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function _tcGlyph(path){
 return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+path+'"/></svg>';
}
var _TC_ICONS={
 book:_tcGlyph('M3 4l9 3 9-3v13l-9 3-9-3zM12 7v13'),
 heart:_tcGlyph('M12 20L2 10l2-5h5l3 3 3-3h5l2 5z'),
 flower:_tcGlyph('M12 2l4 6 6 4-6 4-4 6-4-6-6-4 6-4zM12 10l2 2-2 2-2-2z'),
 leaf:_tcGlyph('M12 2L3 18h18zM12 12v10'),
 smile:_tcGlyph('M3 3h18v12l-6 6H3zM15 21v-6h6M8 9h1m5 0h1'),
 term:_tcGlyph('M3 5h18v14H3zM7 9l3 3-3 3m6 0h4'),
 pen:_tcGlyph('M4 16L17 3l4 4L8 20H4zM14 6l4 4M13 20h8'),
 search:_tcGlyph('M16 10a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0zM14 15l6 6'),
 img:_tcGlyph('M3 4h18v16H3zM3 17l6-6 4 4 3-3 5 5M16 8h1'),
 users:_tcGlyph('M2 12l7-7 7 7-7 7zM12 9l3-3 7 7-7 7-3-3'),
 clock:_tcGlyph('M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18zM12 7v5l4 2'),
 wrench:_tcGlyph('M12 2l9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10')
};
function _tcIcon(kind,label){
 if(kind==='commandExecution')return _TC_ICONS.term;
 if(kind==='fileChange')return _TC_ICONS.pen;
 if(kind==='webSearch')return _TC_ICONS.search;
 if(kind==='imageGeneration')return _TC_ICONS.img;
 if(kind==='collabAgentToolCall')return _TC_ICONS.users;
 if(kind==='sleep')return _TC_ICONS.clock;
 if(kind==='mcpToolCall'){
   if(label.indexOf('梦境库')===0)return _TC_ICONS.book;
   if(label.indexOf('心潮')===0)return _TC_ICONS.heart;
   if(label.indexOf('Galatea')===0)return _TC_ICONS.flower;
   if(label.indexOf('Cedar')===0)return _TC_ICONS.leaf;
   if(label.indexOf('贴纸')===0)return _TC_ICONS.smile;
 }
 return _TC_ICONS.wrench;
}
function _tcParseAll(raw){
 var items=[],byId={},last=0,m;
 TC_RE.lastIndex=0;
 while((m=TC_RE.exec(raw))){
   if(m.index>last)items.push({t:'txt',v:raw.slice(last,m.index)});
   var id=m[1];
   if(!byId[id]){byId[id]={t:'tc',id:id};items.push(byId[id])}
   byId[id].st=m[2];byId[id].kind=m[3];byId[id].label=m[4];byId[id].detail=m[5];byId[id].dur=m[6];
   last=m.index+m[0].length;
 }
 if(last<raw.length)items.push({t:'txt',v:raw.slice(last)});
 return items;
}
function _tcLineHtml(it){
 var st=it.st==='err'?'err':(it.st==='ok'?'ok':'run');
 var stTxt=st==='err'?'失败':(st==='ok'?'完成':'进行中');
 var dur='';
 if(it.dur){var d=+it.dur;dur=(isNaN(d)||d===0)?'':(d>=1000?((d/1000).toFixed(1)+'s'):(d+'ms'))}
 var det=_tcEsc(it.detail||'')+(dur?' · 耗时 '+dur:'');
 return '<div class="tc-line st-'+st+'" data-tcid="'+_tcEsc(it.id)+'" role="button" aria-expanded="false"><span class="tc-ic">'+_tcIcon(it.kind,it.label||'')+'</span><span class="tc-name">'+_tcEsc(it.label||'工具')+'</span>'+(dur?'<span class="tc-dur">'+dur+'</span>':'')+'<span class="tc-st">'+stTxt+'</span></div><div class="tc-det" hidden>'+det+'</div>';
}
function _tcRenderRaw(raw){
 var items=_tcParseAll(raw),html='';
 for(var i=0;i<items.length;i++){
   var it=items[i];
   if(it.t==='txt'){if(it.v.trim()===''&&items.length>1)continue;html+='<span class="tc-txt">'+_tcEsc(it.v).replace(/\n/g,'<br>')+'</span>'}
   else html+=_tcLineHtml(it);
 }
 return html;
}
function _tcBindLines(root){
 var lines=root.querySelectorAll('.tc-line');
 for(var i=0;i<lines.length;i++){(function(el){
   if(el.dataset.tcBound)return;el.dataset.tcBound='1';
   el.addEventListener('click',function(e){e.stopPropagation();var d=el.nextElementSibling;if(d&&d.classList.contains('tc-det')){d.hidden=!d.hidden;el.setAttribute('aria-expanded',d.hidden?'false':'true')}});
 })(lines[i])}
}
function _tcMoveOps(thinkB){
 try{
   var row=thinkB.closest('.mrow');if(!row)return;
   var ops=row.querySelectorAll('.ws-op-card:not(.lv-card):not(.ib-wsl)');/* flk1: live-preview card (ws_create html) belongs in the bubble; moving it into think-b every scan fought IBLv.put, reloading its iframe each frame = whole-view flicker while he writes HTML, final render stranded in Thought process */
   if(!ops.length)return;
   var box=thinkB.querySelector(':scope > .tc-ops');
   if(!box){box=document.createElement('div');box.className='tc-ops';thinkB.appendChild(box)}
   for(var i=0;i<ops.length;i++){if(ops[i].parentNode!==box)box.appendChild(ops[i])}
 }catch(e){}
}
function _tcTransformThink(b){
 if(!b)return;
 var raw=b.textContent||'';
 if(raw.indexOf('⟦TC|')!==-1){b.innerHTML=_tcRenderRaw(raw);_tcBindLines(b)}
 _tcMoveOps(b);
 /* tc9: live capped window follows the tail (latest tool row / note line) */
 var w=b.closest?b.closest('.think'):null;
 if(w&&w.classList.contains('tk-live')&&!w.classList.contains('tk-tap')){try{b.scrollTop=b.scrollHeight}catch(e){}}
}
function _tcLegacyBody(el){
 var html=el.innerHTML;
 if(html.indexOf('⟦TC|')===-1)return;
 var items=_tcParseAll(el.textContent||''),byId={};
 for(var i=0;i<items.length;i++){if(items[i].t==='tc')byId[items[i].id]=items[i]}
 var seen={};
 html=html.replace(/⟦TC\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^⟧]*)⟧/g,function(m,id){
   if(seen[id])return '';seen[id]=1;
   var it=byId[id];return it?_tcLineHtml(it):'';
 });
 el.innerHTML=html;
 _tcBindLines(el);
}
// Older subscriptions placed tool markers in the answer instead of thinking.
function _tcFoldBody(el){
 var row=el.closest('.mrow.ai'),lines=el.querySelectorAll('.tc-line');
 if(!row||!lines.length||typeof window.thinkWrapEl!=='function')return;
 var wrap=row.querySelector(':scope > .think:not(.sec)');
 if(!wrap){wrap=window.thinkWrapEl('',false);row.prepend(wrap)}
 var b=wrap.querySelector('.think-b');
 if(!b)return;
 wrap.style.display='';
 lines.forEach(function(line){
   var det=line.nextElementSibling;
   if(!det||!det.classList.contains('tc-det'))return;
   var old=Array.from(b.querySelectorAll('.tc-line')).find(function(x){return x.dataset.tcid===line.dataset.tcid});
   if(!old){b.append(line,det);return}
   if(old.classList.contains('st-run')&&!line.classList.contains('st-run')){
     var prev=old.nextElementSibling;
     if(prev&&prev.classList.contains('tc-det'))prev.replaceWith(det);
     old.replaceWith(line);
   }else{line.remove();det.remove()}
 });
 _tcBindLines(b);
}
function _tcScan(){
 var bs=document.querySelectorAll('#cv-msgs .think-b');
 for(var i=0;i<bs.length;i++)_tcTransformThink(bs[i]);
 var ms=document.querySelectorAll('#cv-msgs .m-text');
 for(var j=0;j<ms.length;j++){_tcLegacyBody(ms[j]);_tcFoldBody(ms[j])}
 var all=document.querySelectorAll('#conv-list .cv-row, .chat-row, .conv-row');
 for(var k=0;k<all.length;k++){
   var t=all[k].textContent||'';
   if(t.indexOf('⟦TC|')===-1)continue;
   var walker=document.createTreeWalker(all[k],NodeFilter.SHOW_TEXT);
   var nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
   for(var q=0;q<nodes.length;q++){if(nodes[q].nodeValue&&nodes[q].nodeValue.indexOf('⟦TC|')!==-1)nodes[q].nodeValue=nodes[q].nodeValue.replace(/⟦TC\|[^⟧]*⟧/g,'')}
 }
}
function _tcInstallThinkWrap(){
 var orig=window.thinkWrapEl;
 if(typeof orig!=='function'||orig._tcWrapped)return typeof orig==='function';
 var wrappedTw=function(txt,open){var w=orig(txt,open);try{var b=w.querySelector('.think-b');if(b)_tcTransformThink(b)}catch(e){}return w};
 wrappedTw._tcWrapped=true;window.thinkWrapEl=wrappedTw;return true;
}
_tcInstallThinkWrap();
var _tcObsTimer=null;
var _tcObsOn=false;
function _tcObserve(){
 if(_tcObsOn)return true;
 var host=document.getElementById('cv-msgs');if(!host)return false;
 var obs=new MutationObserver(function(){if(_tcObsTimer)return;_tcObsTimer=setTimeout(function(){_tcObsTimer=null;_tcScan()},60)});
 obs.observe(host,{childList:true,subtree:true,characterData:true});
 _tcObsOn=true;_tcScan();return true;
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_tcObserve);else _tcObserve();
var _tcBootTries=0;
var _tcBootTimer=setInterval(function(){
 _tcBootTries++;
 var a=_tcInstallThinkWrap(),b=_tcInstallMd(),c=_tcObserve();
 if((a&&b&&c)||_tcBootTries>40)clearInterval(_tcBootTimer);
},500);
setInterval(function(){try{_tcScan()}catch(e){}},2000);
function _tcInstallMd(){
 var _tcOrigMd=window.mdRenderHtml;
 if(typeof _tcOrigMd!=='function')return false;
 if(_tcOrigMd._tcWrapped)return true;
 var wrappedMd=function(text,partial){
   var raw=String(text==null?'':text);
   if(raw.indexOf('⟦TC|')===-1)return _tcOrigMd(text,partial);
   var items=_tcParseAll(raw),byId={};
   for(var i=0;i<items.length;i++){if(items[i].t==='tc')byId[items[i].id]=items[i]}
   var seen={},ph=[],n=0;
   var stripped=raw.replace(TC_RE,function(m,id){if(seen[id])return '';seen[id]=1;var key='@@TCARD'+(n++)+'@@';ph.push([key,id]);return '\n'+key+'\n'});
   var html=_tcOrigMd(stripped,partial);
   for(var j=0;j<ph.length;j++){(function(key,id){
     var it=byId[id];if(!it)return;
     var line=_tcLineHtml(it);
     html=html.replace(new RegExp('<p>\\s*'+key.replace(/@/g,'@')+'\\s*</p>','g'),line);
     html=html.split(key).join(line);
   })(ph[j][0],ph[j][1])}
   return html;
 };
 wrappedMd._tcWrapped=true;window.mdRenderHtml=wrappedMd;
 if(!window._tcClickBound){window._tcClickBound=1;document.addEventListener('click',function(e){var el=e.target&&e.target.closest?e.target.closest('.tc-line'):null;if(!el)return;var d=el.nextElementSibling;if(d&&d.classList.contains('tc-det')){d.hidden=!d.hidden;el.setAttribute('aria-expanded',d.hidden?'false':'true')}})}
 return true;
}
_tcInstallMd();
function _tcStrip(s){return String(s==null?'':s).replace(/⟦TC\|[^⟧]*⟧/g,'')}
window._tcMarkersOnly=function(s){var m=String(s==null?'':s).match(/⟦TC\|[^⟧]*⟧/g);return m?m.join(''):''};
var _tcOrigPrev=window._msgPreview;
if(typeof _tcOrigPrev==='function'&&!_tcOrigPrev._tcWrapped){var wp=function(m){return _tcStrip(_tcOrigPrev(m))};wp._tcWrapped=true;window._msgPreview=wp}
var _tcOrigStrip=window._mdStrip;
if(typeof _tcOrigStrip==='function'&&!_tcOrigStrip._tcWrapped){var ws2=function(s){return _tcOrigStrip(_tcStrip(s))};ws2._tcWrapped=true;window._mdStrip=ws2}

/* flk1: preserve live-preview card node across streaming paints.
   IBLv.put diffs by HTML string; growing text before the solo card made
   it remove + re-insert the card node every frame, destroying/reloading
   the preview iframe and collapsing bubble height (scroll flicker).
   Wrap put: if a solo card already lives in the host, rebuild only the
   text segments around it and never detach the card node. */
function _flkInstallPut(){
 try{
  if(!window.IBLv||typeof window.IBLv.put!=='function')return false;
  if(window.IBLv.put._flkWrapped)return true;
  var origPut=window.IBLv.put;
  var wrapped=function(host,P){
   try{
    var soloIdx=-1;
    if(P&&P.solo){for(var i=0;i<P.length;i++){if(P.solo[i]){soloIdx=i;break}}}
    var card=soloIdx>=0?host.querySelector(':scope > .lv-card, :scope > .ib-wsl'):null;
    if(!card||card.parentNode!==host)return origPut(host,P);
    var mb=host.closest?host.closest('.m'):null;if(mb)mb.classList.add('bs-msg');
    var md=host.classList.contains('mdr');
    /* remove every non-card child; card node itself is never touched */
    var kids=Array.prototype.slice.call(host.childNodes);
    kids.forEach(function(n){if(n!==card)n.remove()});
    host.classList.remove('mdr');
    function segEl(html){
     var g=document.createElement('div');g.className='bs-seg'+(md?' mdr':'');
     try{if(typeof _ibBfObs==='function')_ibBfObs(g)}catch(e){}
     g.innerHTML=html;return g;
    }
    var before=[],after=[];
    for(var j=0;j<P.length;j++){
     if(j===soloIdx)continue;
     if(!P[j]||!String(P[j]).replace(/<br\s*\/?>/gi,'').trim())continue;
     (j<soloIdx?before:after).push(P[j]);
    }
    /* merge consecutive text parts into one segment each side, mirroring
       upstream put() grouping into a single trailing .bs-seg */
    if(before.length)host.insertBefore(segEl(before.join('')),card);
    if(after.length)host.appendChild(segEl(after.join('')));
    host._ibLvD={p:P.slice(),k:P.map(function(){return[]}),n:host.childNodes.length,md:md};
    host._ibStD=null;
   }catch(e){return origPut(host,P)}
  };
  wrapped._flkWrapped=true;
  window.IBLv.put=wrapped;
  return true;
 }catch(e){return false}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_flkInstallPut);else _flkInstallPut();
var _flkTries=0,_flkTimer=setInterval(function(){if(_flkInstallPut()||++_flkTries>40)clearInterval(_flkTimer)},500);
}catch(e){}
})();
</script>"""
if 'id="ib-toolcards-js"' not in html:
    assert "</head>" in html
    html = html.replace("</head>", TC_JS + "\n</head>", 1)

# ---- tc8: rescue tool markers in thinkNote （纸条） mode ----
# IB note mode drops provider reasoning_content wholesale ("纸条写法只放纸条，
# 服务商自带的思考不放"), and adapter tool markers ride reasoning_content,
# so every tool row vanished when thinkNote was on. Keep IB's note thinking,
# but prepend only the markers extracted from the dropped reasoning stream.
_TC8_RESCUE = [
    # streaming live paint
    ("onDelta(_mk8.put(p.reply),_mk8.put(p.thinking))",
     "onDelta(_mk8.put(p.reply),(window._tcMarkersOnly?window._tcMarkersOnly(ak):'')+_mk8.put(p.thinking))"),
    # streaming final
    ("if(_noteM){const p=_parseNoteM(at);ak=p.thinking;at=p.reply}",
     "if(_noteM){const p=_parseNoteM(at);ak=(window._tcMarkersOnly?window._tcMarkersOnly(ak):'')+p.thinking;at=p.reply}"),
    # non-streaming anthropic helper
    ("if(_noteM){var p=_parseNoteM(t);return [p.reply,p.thinking]}",
     "if(_noteM){var p=_parseNoteM(t);return [p.reply,(window._tcMarkersOnly?window._tcMarkersOnly(k):'')+p.thinking]}"),
    # non-streaming final
    ("if(_noteM){const p=_parseNoteM(full.t||'');full.k=p.thinking;full.t=p.reply}",
     "if(_noteM){const p=_parseNoteM(full.t||'');full.k=(window._tcMarkersOnly?window._tcMarkersOnly(full.k||''):'' )+p.thinking;full.t=p.reply}"),
]
for _old8, _new8 in _TC8_RESCUE:
    assert html.count(_old8) == 1, 'tc8 anchor count != 1: ' + _old8[:60]
    html = html.replace(_old8, _new8, 1)

# ---- stk30: raise sticker preset cap 10 -> 30 ----
# Single upstream constant PMAX drives upload guard, count display, add cell
# and the prompt-injection slice. Current preset's name/desc/use list is
# injected into the system prompt, so 30 (not 50) keeps worst-case token
# cost bounded; help texts hardcode the number separately (3 places).
assert html.count("PMAX=10") == 1, "stk PMAX anchor count != 1"
html = html.replace("PMAX=10", "PMAX=30", 1)
assert html.count("每套最多 10 枚") == 3, "stk help text count != 3"
html = html.replace("每套最多 10 枚", "每套最多 30 枚")


# ---- ib-filesend v1: send audio / binary files to veyan adapter ----
def _fsrep(old, new, tag):
    global html
    assert old in html, 'filesend anchor missing: ' + tag
    html = html.replace(old, new, 1)

# A menu item
_fsrep(
    "_it.push({label:'发送文件（文本类）',fn:()=>{if(_pendFiles.length>=8){toast('一次最多 8 个文件');return}document.getElementById('chat-doc-file').click()}});",
    "_it.push({label:'发送文件（文本类）',fn:()=>{if(_pendFiles.length>=8){toast('一次最多 8 个文件');return}document.getElementById('chat-doc-file').click()}});\n  _it.push({label:'发送音频 / 文件 / 原图素材',fn:()=>{if(window._ibFileSendPick)_ibFileSendPick()}});",
    'menu')
# B send guard
_fsrep(
    "if(!t&&!_pendImgs.length&&!_pendFiles.length&&!window._ibPendStk&&!window._ibFwdPend){if(_burstWaitM())",
    "if(!t&&!_pendImgs.length&&!_pendFiles.length&&!window._ibPendStk&&!window._ibFwdPend&&!(window._pendAudios&&_pendAudios.length)&&!(window._pendBinFiles&&_pendBinFiles.length)){if(_burstWaitM())",
    'guard')
# C um build
_fsrep(
    "if(_pendFiles.length)um.files=_pendFiles.map(f=>({fileId:f.fileId,name:f.name,size:f.size,text:f.text}));",
    "if(_pendFiles.length)um.files=_pendFiles.map(f=>({fileId:f.fileId,name:f.name,size:f.size,text:f.text}));\n  if(window._pendAudios&&_pendAudios.length)um.audios=_pendAudios.map(a=>({name:a.name,size:a.size,data:a.data,format:a.format}));\n  if(window._pendBinFiles&&_pendBinFiles.length)um.binFiles=_pendBinFiles.map(f=>({name:f.name,size:f.size,data:f.data}));",
    'um')
# D reset pendings
_fsrep(
    "_pendImgs=[];_pendFiles=[];_pendLink=null;window._ibPendStk=null;drawAttach();",
    "_pendImgs=[];_pendFiles=[];_pendLink=null;window._ibPendStk=null;window._pendAudios=[];window._pendBinFiles=[];drawAttach();",
    'reset')
# E buildHist placeholders
_fsrep(
    "if(m.role==='user'&&Array.isArray(m.files)&&m.files.length){",
    "if(m.role==='user'&&Array.isArray(m.audios)&&m.audios.length){m.audios.forEach(a=>{c+=(c?'\\n\\n':'')+'[音频文件：'+(a.name||'音频')+']'});}\n    if(m.role==='user'&&Array.isArray(m.binFiles)&&m.binFiles.length){m.binFiles.forEach(f=>{c+=(c?'\\n\\n':'')+'[文件：'+(f.name||'文件')+']'});}\n    if(m.role==='user'&&Array.isArray(m.files)&&m.files.length){",
    'hist-placeholder')
# F skip-empty
_fsrep(
    "if(!c&&!imgs.length&&!_mj9.length)return;",
    "if(!c&&!imgs.length&&!_mj9.length&&!(m.audios&&m.audios.length)&&!(m.binFiles&&m.binFiles.length))return;",
    'skip-empty')
# G1 gap push
_fsrep(
    "out.push({role:r,content:c||'（图片）',images:imgs,id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined})}",
    "out.push({role:r,content:c||'（图片）',images:imgs,audios:_fsAudios(m,cfg),binFiles:_fsBin(m,cfg),id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined})}",
    'gap-push')
# G2 merge branch
_fsrep(
    "if(_mj9.length)out[out.length-1].images=(out[out.length-1].images||[]).concat(_mj9)}",
    "if(_mj9.length)out[out.length-1].images=(out[out.length-1].images||[]).concat(_mj9);var _fa=_fsAudios(m,cfg);if(_fa.length)out[out.length-1].audios=(out[out.length-1].audios||[]).concat(_fa);var _fb=_fsBin(m,cfg);if(_fb.length)out[out.length-1].binFiles=(out[out.length-1].binFiles||[]).concat(_fb)}",
    'merge')
# G3 else push
_fsrep(
    "else out.push({role:r,content:c||'（图片）',images:_mj9.length?imgs.concat(_mj9):imgs,id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined});",
    "else out.push({role:r,content:c||'（图片）',images:_mj9.length?imgs.concat(_mj9):imgs,audios:_fsAudios(m,cfg),binFiles:_fsBin(m,cfg),id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined});",
    'else-push')
# H1 _histFor early return
_fsrep(
    "if(!imgs.length&&!_dc9.length){",
    "if(!imgs.length&&!_dc9.length&&!(m.audios&&m.audios.length)&&!(m.binFiles&&m.binFiles.length)){",
    'histfor-early')
# H2 openai parts
_fsrep(
    "const c=imgs.map(u=>({type:'image_url',image_url:{url:u}}));\n    c.push({type:'text',text:m.content});",
    "const c=imgs.map(u=>({type:'image_url',image_url:{url:u}}));\n    (m.audios||[]).forEach(a=>c.push({type:'input_audio',input_audio:{data:a.data,format:a.format||'mp3'},name:a.name||''}));\n    (m.binFiles||[]).forEach(f=>c.push({type:'file',file:{filename:f.name||'file',file_data:f.data}}));\n    c.push({type:'text',text:m.content});",
    'histfor-parts')
# I render audios/binFiles before text-files block
_fsrep(
    "if(Array.isArray(m.files)&&m.files.length){\n    inner+='<div class=\"m-files\">'",
    "if(Array.isArray(m.audios)&&m.audios.length){inner+='<div class=\"m-audios\">'+m.audios.map(a=>'<div class=\"m-audio\"><div class=\"m-audio-name\">'+esc(a.name||'音频')+'</div><audio controls preload=\"metadata\" src=\"'+String(a.data||'').replace(/\"/g,'&quot;')+'\"></audio></div>').join('')+'</div>'}\n  if(Array.isArray(m.binFiles)&&m.binFiles.length){inner+='<div class=\"m-files\">'+m.binFiles.map(f=>'<a class=\"m-file\" href=\"'+String(f.data||'').replace(/\"/g,'&quot;')+'\" download=\"'+esc(f.name||'file')+'\">'+esc(f.name||'文件')+'</a>').join('')+'</div>'}\n  if(Array.isArray(m.files)&&m.files.length){\n    inner+='<div class=\"m-files\">'",
    'render')
# K send-button want()
_fsrep(
    "return !!(String(t9.value||'').trim()||_pendImgs.length||_pendFiles.length||window._ibPendStk||window._ibFwdPend)}catch(e){return false}}",
    "return !!(String(t9.value||'').trim()||_pendImgs.length||_pendFiles.length||window._ibPendStk||window._ibFwdPend||(window._pendAudios&&_pendAudios.length)||(window._pendBinFiles&&_pendBinFiles.length))}catch(e){return false}}",
    'want')

FS_CSS = """<style id="ib-filesend-css">
.m-audios{display:flex;flex-direction:column;gap:6px;margin:4px 0}
.m-audio{background:rgba(120,155,210,.10);border:1px solid var(--think-line,rgba(120,155,210,.4));border-radius:10px;padding:7px 10px;max-width:100%}
.m-audio-name{font-size:.78rem;font-weight:600;color:var(--think,#51678f);margin-bottom:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.m-audio audio{width:100%;height:34px;display:block}
.att-thumb.fs-chip{width:auto;height:auto;padding:5px 9px;font-size:.74rem;color:var(--think,#51678f);background:rgba(120,155,210,.10);border:1px solid var(--think-line,rgba(120,155,210,.4));border-radius:9px;position:relative}
</style>"""
if 'id="ib-filesend-css"' not in html:
    html = html.replace("</head>", FS_CSS + "\n</head>", 1)

FS_JS = r"""<script id="ib-filesend-js">
/* ib-filesend v1 + png1: pick audio/binary files (incl. original PNG/WebP/GIF/SVG
   assets, bypassing the image entry's compressImg->JPEG which drops alpha),
   stage them, hand to sendMsg via um.audios/um.binFiles; adapter saves binFiles
   verbatim to workspace inbox/ and tells Veyan the path. */
(function(){
  window._pendAudios=window._pendAudios||[];
  window._pendBinFiles=window._pendBinFiles||[];
  var MAX=10*1024*1024, MAXN=3;
  var AUDIO_EXT={mp3:1,m4a:1,wav:1,ogg:1,oga:1,opus:1,flac:1,aac:1,amr:1,webm:1,mp4:1,aif:1,aiff:1,caf:1,'3gp':1,'3gpp':1,mpga:1,mpeg:1};
  function extOf(n){var m=String(n||'').toLowerCase().match(/\.([a-z0-9]+)$/);return m?m[1]:''}
  function fmtOf(f){var e=extOf(f.name);if(e==='mp4')return 'm4a';if(e==='oga')return 'ogg';if(e==='mpga'||e==='mpeg')return 'mp3';return e||'mp3'}
  var IMG_EXT={png:1,jpg:1,jpeg:1,webp:1,gif:1,svg:1};
  function isImg(f){return (f.type&&f.type.indexOf('image/')===0)||!!IMG_EXT[extOf(f.name)]}
  function isAudio(f){return !isImg(f)&&((f.type&&f.type.indexOf('audio/')===0)||!!AUDIO_EXT[extOf(f.name)])}
  window._fsAudios=function(m,cfg){try{if(!cfg||String(cfg.endpoint||'').indexOf('ib.sylviacc.xyz')<0)return[];return Array.isArray(m.audios)?m.audios:[]}catch(e){return[]}};
  window._fsBin=function(m,cfg){try{if(!cfg||String(cfg.endpoint||'').indexOf('ib.sylviacc.xyz')<0)return[];return Array.isArray(m.binFiles)?m.binFiles:[]}catch(e){return[]}};
  var input=null;
  function ensureInput(){
    if(input)return input;
    input=document.createElement('input');input.type='file';input.multiple=true;input.hidden=true;
    input.accept='audio/*,image/png,image/jpeg,image/webp,image/gif,image/svg+xml,.png,.jpg,.jpeg,.webp,.gif,.svg,.mp3,.m4a,.wav,.ogg,.opus,.flac,.aac,.amr,.webm,.aif,.aiff,.caf,.pdf,.zip,.rar,.7z,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.epub,.mobi,.mp4,.mov,.md,.markdown,.mdx,.txt,.text,.json,.jsonc,.csv,.tsv,.log,.rst,.org,.tex,.xml,.html,.htm,.css,.js,.ts,.py,.yaml,.yml,.toml,.ini,.sh,.srt,.lrc';
    input.addEventListener('change',async function(){
      var files=Array.from(input.files||[]);input.value='';
      for(var i=0;i<files.length;i++){
        var f=files[i];
        if(window._pendAudios.length+window._pendBinFiles.length>=MAXN){if(window.toast)toast('一次最多 '+MAXN+' 个音频/文件');break}
        if(f.size>MAX){if(window.toast)toast(f.name+'：超过 10MB，发不了');continue}
        var data=await new Promise(function(res){var fr=new FileReader();fr.onload=function(){res(String(fr.result||''))};fr.onerror=function(){res('')};fr.readAsDataURL(f)});
        if(!data){if(window.toast)toast(f.name+'：读取失败');continue}
        if(isAudio(f))window._pendAudios.push({name:f.name,size:f.size,data:data,format:fmtOf(f)});
        else window._pendBinFiles.push({name:f.name,size:f.size,data:data});
      }
      if(window.drawAttach)drawAttach();
    });
    document.body.appendChild(input);
    return input;
  }
  window._ibFileSendPick=function(){ensureInput().click()};
  function chip(label,onx){
    var t=document.createElement('div');t.className='att-thumb fs-chip';
    var s=document.createElement('span');s.textContent=label;t.appendChild(s);
    var x=document.createElement('div');x.className='att-x';x.textContent='✕';
    x.addEventListener('click',function(){onx();if(window.drawAttach)drawAttach()});
    t.appendChild(x);return t;
  }
  function drawChips(){
    var strip=document.getElementById('cv-attach-strip');if(!strip)return;
    strip.querySelectorAll('.fs-chip').forEach(function(el){el.remove()});
    window._pendAudios.forEach(function(a,i){strip.appendChild(chip('🎵 '+a.name,function(){window._pendAudios.splice(i,1)}))});
    window._pendBinFiles.forEach(function(f,i){strip.appendChild(chip((IMG_EXT[extOf(f.name)]?'🖼 原图 ':'📄 ')+f.name,function(){window._pendBinFiles.splice(i,1)}))});
    if(window._pendAudios.length||window._pendBinFiles.length)strip.classList.add('show');
  }
  function _install(){
    if(typeof drawAttach!=='function'||drawAttach._fsWrapped)return;
    var _od=drawAttach;
    var w=function(){_od();drawChips()};
    w._fsWrapped=true;drawAttach=w;
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_install);else _install();
  setTimeout(_install,500);setTimeout(_install,2000);
})();
</script>"""
if 'id="ib-filesend-js"' not in html:
    html = html.replace("</head>", FS_JS + "\n</head>", 1)

# ---- ib-dmp-global v1: Dear My Poison true-global beautification layer ----
DMP_JS = r"""<script id="ib-dmp-global-js">
/* ib-dmp-global v35 (v34 + ib-theme built-in theme switcher: default/candy/mist, theme is base layer under custom bubbles and per-TA backgrounds, pink layer suppressed while a theme is on; v33 + hb-route: Presence proactive messages route to most-recently-actually-chatted topic, quiet time by global last interaction, incognito/quiet excluded; v32 + thread-equal: main thread loses privilege, entering a conversation returns to last-opened topic, topic list sorts main+topics by last-opened with main de-highlighted, toggle default on; v31 + frame-skin bg restore: dark frame fill no longer overrides explicit bright scheme bg (border-image fill dropped, frame keeps border art), frameFillLum single-quote tolerant, unparseable frame makes no pairing verdict; v31 bubble scheme stale-css fix: editing a library scheme in Bubble Lab only repainted the lab preview (adjLive/tgSave never re-ran _pfApply), so chat kept the old per-TA ib-blpf-css colors until re-entering the conversation -- set bright in lab, still dark in chat. check() now re-runs _pfApply for the open conversation each pass (idempotent, textContent only rewritten on change), and fixSide also judges the actual computed text color with a latch so dark-on-dark is caught even when the intended scheme text color looks readable on paper; v30 dashboard 5-hour limit line in detail/card, ring turns brick-red only when 5h is fully used; v29 dashboard fetch latch fix: refresh() returned early on missing key without resetting fetching, so one boot-time race with IB's async IndexedDB open killed stats fetching for the whole page session; now finally-reset + 10s fetch timeout + last-error surfaced in UI): Dear My Poison true-global layer + always-on bubble fixes.
   Pink recoloring follows the Dear My Poison skin (sbx_skin) exactly as v18.
   v20 decouples the bubble-readability fixes from the skin: segmented-bubble
   scheme sync, bold --tx alignment and bg/text pairing correction now run
   whether or not the skin is on, so turning the beautification pack off
   (back to the original IB look) no longer regresses the user's bubble
   scheme after a refresh. Pairing-fix ink is neutral blue-grey, not pink.
   Off switch for the pink layer: apiSettings record dmp_global {off:true}. */
(function(){
var PRESETS={
 velvet:{accL:[169,77,113],accD:[233,167,188],deep:[140,35,73],sheetL:'#FAF0F4',sheetD:'#1E171F',txL:'#2A1B23',tx2L:'#664857',txD:'#F5E9EE',tx2D:'#D4B8C4'},
 berry:{accL:[140,35,73],accD:[216,138,165],deep:[158,35,80],sheetL:'#F8EAF0',sheetD:'#1A1118',txL:'#26151E',tx2L:'#634150',txD:'#F5E9EE',tx2D:'#CCB0BC'},
 cream:{accL:[181,93,128],accD:[240,182,201],deep:[150,49,86],sheetL:'#FDF4F7',sheetD:'#241C25',txL:'#312029',tx2L:'#6F5060',txD:'#FAF0F4',tx2D:'#DEC4CF'}
};
function R(a,x){return 'rgba('+a[0]+','+a[1]+','+a[2]+','+x+')'}
function T(a){return a[0]+','+a[1]+','+a[2]}
function css(p,bub){
 var L='html body.dmp-global:not(.theme-infernal)',D='html body.dmp-global.theme-infernal',B='html body.dmp-global';
 var s='';
 s+=L+'{--acc-rgb:'+T(p.accL)+'!important;--b1:'+T(p.accD)+'!important;--b2:'+T(p.accL)+'!important;--b3:'+T(p.accD)+'!important;--b4:'+T(p.accL)+'!important;--b5:248,220,229!important;--b6:'+T(p.deep)+'!important;--b7:'+T(p.accL)+'!important;--scrim:linear-gradient(180deg,rgba(250,240,244,0.28),rgba(243,220,229,0.55))!important;--sheetSolid:'+p.sheetL+'!important;--card:rgba(255,246,249,0.55)!important;--glass-shadow:0 10px 36px '+R(p.accL,0.16)+'!important;--o2tx:'+p.txL+'!important;--o2tx2:'+p.tx2L+'!important;--o2line:'+R(p.accL,0.3)+'!important;--o2acc:'+R(p.accL,1)+'!important;--topFog:rgba(252,242,246,0.58)!important;--topFogS:rgba(252,242,246,0.94)!important;--bgimg:radial-gradient(60% 50% at 20% 15%,'+R(p.accD,0.5)+',transparent 60%),radial-gradient(55% 45% at 85% 80%,'+R(p.accL,0.35)+',transparent 60%),linear-gradient(180deg,#F8EEF3,#EEDCE5)}';
 s+=D+'{--acc-rgb:'+T(p.accD)+'!important;--b1:'+T(p.accD)+'!important;--b2:'+T(p.deep)+'!important;--b3:'+T(p.accD)+'!important;--b4:'+T(p.deep)+'!important;--b5:'+T(p.accL)+'!important;--b6:'+T(p.deep)+'!important;--b7:'+T(p.accD)+'!important;--scrim:linear-gradient(180deg,rgba(23,14,20,0.5),rgba(16,9,14,0.78))!important;--sheetSolid:'+p.sheetD+'!important;--card:rgba(38,29,37,0.5)!important;--glass-shadow:0 10px 36px rgba(0,0,0,0.35)!important;--lglow:'+R(p.accD,0.55)+'!important;--o2tx:'+p.txD+'!important;--o2tx2:'+p.tx2D+'!important;--o2line:'+R(p.accD,0.3)+'!important;--o2acc:'+R(p.accD,1)+'!important;--topFog:rgba(23,19,24,0.52)!important;--topFogS:rgba(23,19,24,0.93)!important;--bgimg:radial-gradient(60% 50% at 20% 15%,'+R(p.accD,0.28)+',transparent 60%),radial-gradient(55% 45% at 85% 80%,'+R(p.deep,0.4)+',transparent 60%),linear-gradient(180deg,#171318,#261D25)}';
 s+=L+' #conv{--cvFog:rgba(250,240,244,0.58)!important}'+D+' #conv{--cvFog:rgba(23,19,24,0.52)!important}';
 var zones='#topbar.glass,#dock.glass,#gl-selbar.glass,.cv-head.glass,.cv-input.glass,#cv-selbar.glass,#kao-panel.glass,.sub-head.glass,.sub-foot.glass,.ma-head,.ca-head,.brv-top-m,#mini-pw.glass,.sheet,#fw-pick .fw-win,.bsd-panel,.tp-panel,.cvd-panel.glass';
 s+=B+' '+zones.split(',').join(','+B+' ')+'{background:var(--glass)!important}';
 s+=B+' .card,'+B+' .set-card{background:var(--card)!important}';
 s+=L+' #drawer{background:rgba(250,240,244,0.82)!important;border-right:1px dashed '+R(p.accL,0.45)+'}';
 s+=D+' #drawer{background:rgba(23,19,24,0.86)!important;border-right:1px dashed '+R(p.accD,0.45)+'}';
 s+=B+' #drawer .dw-en{color:var(--tx2)!important}'+B+' #drawer .dw-item.active .dw-en{color:var(--tx)!important}';
 s+=L+' #drawer .dw-item.active{background:'+R(p.accL,0.14)+'!important;box-shadow:0 4px 16px '+R(p.accL,0.16)+'!important}';
 s+=D+' #drawer .dw-item.active{background:'+R(p.accD,0.16)+'!important;box-shadow:none!important}';
 s+=B+' #drawer .dw-item.active::before{background:var(--acc)!important}';
 s+=B+' .sheet{border-top:1px dashed '+R(p.accL,0.5)+'}'+B+' .cv-input{border-top:1px dashed '+R(p.accL,0.35)+'}';
 s+=B+' [class*="-scrim"]{background:var(--scrim)!important}';
 s+=L+' #sheet-scrim{background:'+R(p.deep,0.2)+'!important}'+D+' #sheet-scrim{background:rgba(16,9,14,0.5)!important}';
 if(!bub){
  s+=L+' .m:not(.bs-msg),'+L+' .m.bs-msg .bs-seg{background:linear-gradient(160deg,rgba(255,255,255,0.5),rgba(255,255,255,0.18) 55%,rgba(255,255,255,0.28));border-color:'+R(p.accL,0.35)+'}';
  s+=L+' .m.user:not(.bs-msg),'+L+' .m.user.bs-msg .bs-seg{background:'+R(p.accL,0.16)+';border-color:'+R(p.accL,0.45)+'}';
  s+=D+' .m:not(.bs-msg),'+D+' .m.bs-msg .bs-seg{background:linear-gradient(160deg,'+R(p.accD,0.16)+',rgba(38,29,37,0.35) 55%,'+R(p.accD,0.1)+');border-color:'+R(p.accD,0.3)+'}';
  s+=D+' .m.user:not(.bs-msg),'+D+' .m.user.bs-msg .bs-seg{background:'+R(p.accD,0.24)+';border-color:'+R(p.accD,0.4)+'}';
  s+=L+' .m{--tx:'+p.txL+'!important;--tx2:'+p.tx2L+'!important;--tx3:'+p.tx2L+'!important;color:'+p.txL+'!important;text-shadow:none!important}';
  s+=D+' .m{--tx:'+p.txD+'!important;--tx2:'+p.tx2D+'!important;--tx3:'+p.tx2D+'!important;color:'+p.txD+'!important;text-shadow:none!important}';
  s+=L+' #uv-bl-pv .m{background:rgba(255,246,249,0.6)!important;border-color:'+R(p.accL,0.3)+'!important;color:'+p.txL+'!important}'+L+' #uv-bl-pv .m.user{background:'+R(p.accL,0.16)+'!important}';
  s+=D+' #uv-bl-pv .m{background:'+R(p.accD,0.1)+'!important;border-color:'+R(p.accD,0.25)+'!important;color:'+p.txD+'!important}'+D+' #uv-bl-pv .m.user{background:'+R(p.accD,0.26)+'!important}';
  s+=L+' .vm-stack.user .vmsg,'+L+' .vm-stack.user .ibvb{background:'+R(p.accL,0.16)+'!important;border-color:'+R(p.accL,0.45)+'!important;color:'+p.txL+'!important}';
  s+=D+' .vm-stack.user .vmsg,'+D+' .vm-stack.user .ibvb{background:'+R(p.accD,0.26)+'!important;border-color:'+R(p.accD,0.4)+'!important;color:'+p.txD+'!important}';
  s+=L+' #ib-bl-ov .blx-pv .m.user,'+L+' #ib-sx-ov .blx-pv .m.user,'+L+' #ib-bl-ov .blx-m.u,'+L+' #ib-sx-ov .blx-m.u,'+L+' #ib-helper-sheet .hp-m.u{background:'+R(p.accL,0.16)+'!important;border-color:'+R(p.accL,0.4)+'!important}';
  s+=D+' #ib-bl-ov .blx-pv .m.user,'+D+' #ib-sx-ov .blx-pv .m.user,'+D+' #ib-bl-ov .blx-m.u,'+D+' #ib-sx-ov .blx-m.u,'+D+' #ib-helper-sheet .hp-m.u{background:'+R(p.accD,0.26)+'!important;border-color:'+R(p.accD,0.38)+'!important}';
 }
 s+=B+' #uv-bl-pv{border-color:'+R(p.accL,0.3)+'!important}'+B+' #uv-bl-pv::before{background:radial-gradient(42% 56% at 18% 22%,'+R(p.accD,0.3)+',transparent 60%),radial-gradient(46% 62% at 83% 80%,'+R(p.accL,0.22)+',transparent 62%),radial-gradient(30% 42% at 70% 14%,'+R(p.deep,0.14)+',transparent 65%)!important}';
 s+=B+' #sec-profile-cal .sb-ic{box-shadow:0 6px 14px '+R(p.deep,0.18)+',0 0 12px '+R(p.accL,0.35)+',inset 0 1.5px 0 rgba(255,255,255,0.9)}';
 s+=B+' .dock-i.on{color:var(--acc)}'+B+' .dock-i svg{filter:drop-shadow(0 1.5px 3px '+R(p.accL,0.4)+')}';
 s+=B+' #drawer .dw-med{color:var(--acc)}'+B+' #drawer .dw-item.active .dw-med{box-shadow:inset 0 1px 0 rgba(255,255,255,0.6),0 0 14px '+R(p.accL,0.4)+'}'+B+' .dw-item.active .dw-ico{filter:drop-shadow(0 0 6px '+R(p.accL,0.45)+')}';
 s+=B+' .notes-wgt .nw-note{border-color:'+R(p.accL,0.5)+'}'+B+' .pw-bar{background:'+R(p.accL,0.35)+'}';
 s+=B+' ::selection{background:'+R(p.accL,0.35)+'}'+B+' input,'+B+' textarea{accent-color:var(--acc)}';
 s+=B+' .m a,'+B+' #conv a{color:var(--acc)}';
 s+=B+' .think{border-color:var(--think-line)}';
 s+=B+' #drawer .dw-cn{color:var(--tx2)!important}';
 s+=L+' #drawer .dw-med{background:'+R(p.accL,0.12)+'!important}'+D+' #drawer .dw-med{background:'+R(p.accD,0.14)+'!important}';
 s+=L+' #ib-bl-ov,'+L+' #ib-sx-ov{background:linear-gradient(180deg,#FBF3F6 0%,#F6E4EC 62%,#F3DCE6 100%)!important;color:var(--tx)!important}';
 s+=D+' #ib-bl-ov,'+D+' #ib-sx-ov{background:linear-gradient(180deg,#1E171F,#171318)!important;color:var(--tx)!important}';
 s+=L+' #ib-bl-ov .blx-hd,'+L+' #ib-sx-ov .blx-hd{background:rgba(255,246,249,0.8)!important;border-color:'+R(p.accL,0.25)+'!important}';
 s+=D+' #ib-bl-ov .blx-hd,'+D+' #ib-sx-ov .blx-hd{background:rgba(23,19,24,0.9)!important;border-color:'+R(p.accD,0.25)+'!important}';
 s+=B+' input[type=range]::-webkit-slider-runnable-track{background:'+R(p.accL,0.3)+'!important}'+B+' input[type=range]::-webkit-slider-thumb{border-color:'+R(p.accL,0.7)+'!important;box-shadow:0 2px 6px '+R(p.deep,0.2)+'!important}';
 s+=B+' .tab{color:var(--tx2)!important}'+B+' .tab.on{color:var(--acc)!important}'+B+' .dock-i{color:var(--tx2)!important}'+B+' .dock-i.on{color:var(--acc)!important}'+B+' .chip{color:var(--tx2)}'+B+' .chip.on{color:var(--acc)}';
 s+=B+' .blx-send{background:'+R(p.accL,0.2)+'!important;border-color:'+R(p.accL,0.55)+'!important;color:var(--acc)!important}';
 s+=B+' .blx-tabs button.on{background:'+R(p.accL,0.18)+'!important;color:var(--acc)!important}';
 s+=L+' .blx-tabs{background:rgba(255,246,249,0.82)!important;border-color:'+R(p.accL,0.25)+'!important;box-shadow:0 8px 24px '+R(p.deep,0.14)+'!important}';
 s+=D+' .blx-tabs{background:rgba(30,23,31,0.92)!important;border-color:'+R(p.accD,0.25)+'!important}';
 s+=B+' ::-webkit-scrollbar-thumb{background:'+R(p.accL,0.4)+'!important}';
 return s;
}
function bubfixCss(){
 /* v20: scheme color is !important under ID scopes (#conv .m.ai), so fix
    selectors carry matching ID scope to outrank it; .bs-seg carries its
    own copied color and needs its own rule.
    v27: chat surface only (#cv-msgs). Lab preview (#blx-cur) and visual
    preview (#uv-bl-pv) are WYSIWYG -- the scheme text color as set must
    show there; a chat-side pairing verdict must never repaint previews
    (2026-12-26: #F2F7FF scheme text rendered black in lab preview). */
 var s='';
 s+='body.dmp-fix-a #cv-msgs .m:not(.user),body.dmp-fix-a #cv-msgs .m.bs-msg .bs-seg{--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;color:#1F2A38!important;text-shadow:none!important}';
 s+='body.dmp-fix-a-dark #cv-msgs .m:not(.user),body.dmp-fix-a-dark #cv-msgs .m.bs-msg .bs-seg{--tx:#F4F8FD!important;--tx2:#C9D6E8!important;--tx3:#C9D6E8!important;color:#F4F8FD!important;text-shadow:none!important}';
 s+='body.dmp-fix-u #cv-msgs .m.user,body.dmp-fix-u #cv-msgs .m.user.bs-msg .bs-seg{--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;color:#1F2A38!important;text-shadow:none!important}';
 s+='body.dmp-fix-u-dark #cv-msgs .m.user,body.dmp-fix-u-dark #cv-msgs .m.user.bs-msg .bs-seg{--tx:#F4F8FD!important;--tx2:#C9D6E8!important;--tx3:#C9D6E8!important;color:#F4F8FD!important;text-shadow:none!important}';
 return s;
}
var styleEl=null,bubStyleEl=null,curKey='',curBubKey='';
function ensureStyle(){
 if(!styleEl){styleEl=document.createElement('style');styleEl.id='ib-dmp-global-css'}
 if(!bubStyleEl){bubStyleEl=document.createElement('style');bubStyleEl.id='ib-bubfix-css'}
 var uc=document.getElementById('ui-user-css');
 if(!styleEl.parentNode||(uc&&(styleEl.compareDocumentPosition(uc)&4)))document.head.appendChild(styleEl);
 if(!bubStyleEl.parentNode||(uc&&(bubStyleEl.compareDocumentPosition(uc)&4)))document.head.appendChild(bubStyleEl);
}
function presetFromName(nm){if(nm.indexOf('暗莓')>=0)return'berry';if(nm.indexOf('奶油')>=0)return'cream';return'velvet'}
function lsObj(k){try{var v=localStorage.getItem(k);if(!v)return null;var o=JSON.parse(v);return o&&Object.keys(o).length?o:null}catch(e){return null}}
async function bubCustom(){
 try{
  var labIds=['blx-cur-css','ib-bl-adj-css','ib-bl-bb-css','ib-bl-opt-css','ib-bublab-css','ib-blpf-css'];
  for(var i=0;i<labIds.length;i++){var el=document.getElementById(labIds[i]);if(el&&el.textContent&&el.textContent.trim().length>0)return true}
  var uc=document.getElementById('ui-user-css');
  if(uc&&uc.textContent&&(/bs-seg/.test(uc.textContent)||/\.m\{--tx:/.test(uc.textContent)))return true;
  if(lsObj('ib_bl_chat')||lsObj('ib_blpf'))return true;
  var mp=null;
  try{if(typeof _mp!=='undefined'&&_mp)mp=_mp}catch(e){}
  if(!mp){try{mp=await dbGet('apiSettings','mobilePrefs')}catch(e){}}
  if(mp){
   if(mp.blpf&&Object.keys(mp.blpf).length)return true;
   var ui=mp.ui||(mp.data&&mp.data.ui);
   if(ui&&(ui.bubStyle||ui.bubTx))return true;
  }
 }catch(e){}
 return false;
}
function parseRGB(str){var m=/rgba?\(([^)]+)\)/.exec(str||'');if(!m)return null;var p=m[1].split(',').map(function(x){return parseFloat(x)});return{r:p[0],g:p[1],b:p[2],a:(p.length>3?p[3]:1)}}
function lum(c){return (0.2126*c.r+0.7152*c.g+0.0722*c.b)/255}
function frameFillLum(cs,base){
 try{
  var src=cs.borderImageSource||'';
  var m=/url\("data:image\/svg\+xml;charset=utf-8,([^"]+)"\)/.exec(src)||/url\("data:image\/svg\+xml,([^"]+)"\)/.exec(src);
  if(!m)return null;
  var svg=decodeURIComponent(m[1]);
  var fills=[],re=/fill\s*[:=]\s*["']?([^"';\s>]+)/g,mm;
  while((mm=re.exec(svg))){var c=parseRGBA(mm[1]);if(c)fills.push(c)}
  var stops=[],sre=/stop-color\s*[:=]\s*["']?([^"';\s>]+)/g,sm;
  while((sm=sre.exec(svg))){var sc=parseRGBA(sm[1]);if(sc)stops.push(sc)}
  if(!fills.length&&!stops.length)return null;
  var best=null,bestScore=-1;
  var tagRe=/<(rect|path)[^>]*>/g,tm;
  while((tm=tagRe.exec(svg))){
   var tag=tm[0],fm=/fill\s*[:=]\s*["']?([^"';\s>]+)/.exec(tag);
   if(!fm)continue;
   var c2=parseRGBA(fm[1]);if(!c2)continue;
   var wm=/width\s*=\s*"?([\d.]+)%?/.exec(tag),hm=/height\s*=\s*"?([\d.]+)%?/.exec(tag);
   var score=(wm?parseFloat(wm[1]):0)*(hm?parseFloat(hm[1]):0);
   if(tag.indexOf('100%')>=0)score+=100000;
   if(score>bestScore){bestScore=score;best=c2}
  }
  /* v27: gradient frames paint via stop-colors (rect fill=url(#g));
     sparkle fills are tiny, so unless a full-area fill won, judge the
     frame by its gradient stops. */
  if(stops.length&&bestScore<10000){
   var acc={r:0,g:0,b:0,a:1};
   stops.forEach(function(c){acc.r+=c.r;acc.g+=c.g;acc.b+=c.b});
   acc.r/=stops.length;acc.g/=stops.length;acc.b/=stops.length;
   return lum(compositeOver(acc,base));
  }
  if(!best)best=fills[0];
  if(!best)return null;
  return lum(compositeOver(best,base));
 }catch(e){return null}
}
function effBgLum(el){
 try{
  var dark=document.body.classList.contains('theme-infernal');
  var base=dark?{r:20,g:24,b:34}:{r:242,g:247,b:253};
  var cs=getComputedStyle(el),cols=[];
  var bg=parseRGB(cs.backgroundColor);if(bg&&bg.a>0.03)cols.push(bg);
  var gi=cs.backgroundImage||'';
  var re=/rgba?\([^)]+\)/g,mm;
  while((mm=re.exec(gi))){var c=parseRGB(mm[0]);if(c&&c.a>0.03)cols.push(c)}
  var fl=frameFillLum(cs,base);
  if(fl!==null)return fl;
  /* v32: frame skin present but its fill could not be parsed -- return
     null (no verdict) rather than falling back to the light backdrop,
     which flipped white scheme text to dark ink on dark frames. */
  if(/data:image\/svg/.test(cs.borderImageSource||''))return null;
  if(!cols.length){
   var n=el.parentElement;
   while(n&&n!==document.body){var pc=parseRGB(getComputedStyle(n).backgroundColor);if(pc&&pc.a>0.5){cols.push(pc);break}n=n.parentElement}
  }
  if(!cols.length)return lum(base);
  var L=0;cols.forEach(function(c){L+=lum(c)*c.a+lum(base)*(1-c.a)});return L/cols.length;
 }catch(e){return 0.9}
}
function hexLum(h){h=h.replace('#','');if(h.length===3)h=h.split('').map(function(c){return c+c}).join('');var n=parseInt(h.slice(0,6),16);return lum({r:(n>>16)&255,g:(n>>8)&255,b:n&255})}
function intendedTextLum(user){
 try{
  /* v27: worn scheme only. blx-cur-css is the scheme being edited in
     the lab (unworn while browsing the library); judging chat bubbles
     by its text color flips the pairing fix wrongly. */
  var ids=['ib-blpf-css','ib-bublab-css','ui-user-css'];
  var txt='';
  ids.forEach(function(id){var el=document.getElementById(id);if(el&&el.textContent)txt+=el.textContent+'\n'});
  var re=user?/\.m\.user[^{]*\{[^}]*?(?:--tx|(?<![a-z-])color)\s*:\s*(#[0-9a-fA-F]{3,8})/:/\.m(?!\.user)[^{]*\{[^}]*?(?:--tx|(?<![a-z-])color)\s*:\s*(#[0-9a-fA-F]{3,8})/;
  var m=re.exec(txt);
  if(m)return hexLum(m[1]);
  var mp=null;try{if(typeof _mp!=='undefined'&&_mp)mp=_mp}catch(e){}
  var bt=mp&&mp.ui&&mp.ui.bubTx;
  if(bt){if(bt==='light')return 0.97;if(bt==='dark')return 0.1;if(/^#[0-9a-fA-F]{3,8}$/.test(bt))return hexLum(bt)}
 }catch(e){}
 return document.body.classList.contains('theme-infernal')?0.95:0.12;
}
var fixStreak={a:0,u:0},fixLatch={a:null,u:null};
function fixSide(sels,clsL,clsD,user,key){
 var body=document.body,els=[];
 for(var i=0;i<sels.length;i++){var q=document.querySelector(sels[i]);if(q&&q.offsetParent)els.push(q)}
 if(!els.length){body.classList.remove(clsL);body.classList.remove(clsD);fixStreak[key]=0;fixLatch[key]=null;return}
 var segs=els.filter(function(e){return e.classList&&e.classList.contains('bs-seg')});
 if(segs.length)els=segs;
 var lt=intendedTextLum(user),bad=null;
 for(var j=0;j<els.length;j++){
  var lb=effBgLum(els[j]);
  if(lb===null)continue;
  if(Math.abs(lt-lb)<0.35){bad=lb;break}
 }
 /* v31: intended scheme text may look readable while the rendered text
    is not (stale per-TA css, unset tc falling back to global ink).
    Judge the actual computed color too; latch on the bg luminance so
    applying the fix (which changes computed color) does not oscillate. */
 if(bad===null){
  var lb0=effBgLum(els[0]);
  if(lb0===null){body.classList.remove(clsL);body.classList.remove(clsD);fixLatch[key]=null;return}
  if(fixLatch[key]!==null&&Math.abs(lb0-fixLatch[key])<=0.12)bad=fixLatch[key];
  else{
   fixLatch[key]=null;
   if(!body.classList.contains(clsL)&&!body.classList.contains(clsD)){
    var ac=parseRGB(getComputedStyle(els[0]).color);
    if(ac&&Math.abs(lum(ac)-lb0)<0.3){bad=lb0;fixLatch[key]=lb0}
   }
  }
 }
 if(bad===null){
  fixStreak[key]++;
  if(fixStreak[key]>=3){body.classList.remove(clsL);body.classList.remove(clsD)}
  return;
 }
 fixStreak[key]=0;
 if(bad>0.5){body.classList.add(clsL);body.classList.remove(clsD)}
 else{body.classList.add(clsD);body.classList.remove(clsL)}
}
function fixBubbles(){
 try{
  // ribbon3: built-in themes set explicit bubble text colours; sampling
  // their gradient bubbles here flipped dmp-fix-* text colour on a 400ms
  // poll as the first visible bubble changed. Custom scheme keeps fix.
  if(document.body&&document.body.hasAttribute('data-ib-theme')&&!document.body.classList.contains('ib-theme-hascustombubble')){
   ['dmp-fix-a','dmp-fix-a-dark','dmp-fix-u','dmp-fix-u-dark'].forEach(function(c){document.body.classList.remove(c)});
   return;
  }
  fixSide(['#cv-msgs .m.bs-msg .bs-seg','#cv-msgs .m:not(.user)'],'dmp-fix-a','dmp-fix-a-dark',false,'a');
  fixSide(['#cv-msgs .m.user.bs-msg .bs-seg','#cv-msgs .m.user'],'dmp-fix-u','dmp-fix-u-dark',true,'u');
 }catch(e){}
}

function svgFillLum(svg){
 try{
  var stops=[],sre=/stop-color\s*[:=]\s*["']?([^"';\s>]+)/g,sm;
  while((sm=sre.exec(svg))){var sc=parseRGBA(sm[1]);if(sc)stops.push(sc)}
  var fills=[],re=/fill\s*[:=]\s*["']?([^"';\s>]+)/g,mm;
  while((mm=re.exec(svg))){var c=parseRGBA(mm[1]);if(c&&lum(c)<0.92)fills.push(c)}
  var pool=stops.length?stops:fills;
  if(!pool.length)return null;
  var acc={r:0,g:0,b:0};pool.forEach(function(c){acc.r+=c.r;acc.g+=c.g;acc.b+=c.b});
  return lum({r:acc.r/pool.length,g:acc.g/pool.length,b:acc.b/pool.length});
 }catch(e){return null}
}
function frameBgCss(txt,scopes){
 /* v32: frame skin border-image `fill` paints the frame SVG centre over
    the whole bubble and _blCss sets background:transparent, so an explicit
    bright scheme bg stored under a dark frame never shows (lab cards read
    frame-takeover and are disabled). When bg is light and frame fill is
    dark, restore her bg and drop `fill`: frame keeps border/corner art,
    centre becomes her color. Scheme values are not modified. */
 var out='';
 try{
  var re=/([^{}]+)\{([^{}]*)\}/g,m,side={};
  while((m=re.exec(txt))){
   var decl=m[2];
   m[1].split(',').forEach(function(sel){
    var mm=/\.m\.(ai|user)$/.exec(sel.trim());if(!mm)return;
    var d=side[mm[1]]=side[mm[1]]||{};
    /* data URI contains a literal ';charset' -- never split decl on ';' */
    var bgm,bgr=/(?:^|;)\s*background\s*:\s*([^;]+)/g;
    while((bgm=bgr.exec(decl))){var bv=bgm[1].replace(/!important\s*$/,'').trim();
     if(!/^(transparent|none)$/.test(bv)&&!d.bg)d.bg=bv}
    var bim=/border-image\s*:\s*(url\("[^"]+"\)[^;]*)/.exec(decl);
    if(bim)d.bi=bim[1].replace(/!important\s*$/,'').trim();
    var tcm=/(?:^|;)\s*color\s*:\s*([^;!]+)/.exec(decl);
    if(tcm)d.tc=tcm[1].trim();
   });
  }
  ['ai','user'].forEach(function(sd){
   var d=side[sd];if(!d||!d.bg||!d.bi)return;
   var cols=[],cre=/rgba?\([^)]+\)|#[0-9a-fA-F]{3,8}/g,cm;
   while((cm=cre.exec(d.bg))){var c=parseRGBA(cm[0]);if(c)cols.push(lum(c))}
   if(!cols.length)return;
   var bgL=cols.reduce(function(a,b){return a+b},0)/cols.length;
   var um=/url\("data:image\/svg\+xml;charset=utf-8,([^"]+)"\)/.exec(d.bi)||/url\("data:image\/svg\+xml,([^"]+)"\)/.exec(d.bi);
   if(!um)return;
   var fl=svgFillLum(decodeURIComponent(um[1]));
   if(fl===null||bgL<0.6||fl>0.4)return;
   var bi=d.bi.replace(/\bfill\b/,'').replace(/\s+/g,' ');
   var ink='';
   var tc=d.tc&&parseRGBA(d.tc);
   if(tc&&lum(tc)>0.6)ink='color:#1F2A38!important;--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;';
   scopes[sd].forEach(function(sel){
    out+='body '+sel+'{background:'+d.bg+'!important;border-image:'+bi+'!important;'+ink+'}';
   });
  });
 }catch(e){}
 return out;
}
function schemeSegCss(){
 try{
  var ids=['ib-bublab-css','ib-blpf-css'],txt='';
  ids.forEach(function(id){var el=document.getElementById(id);if(el&&el.textContent)txt+=el.textContent+'\n'});
  if(!txt.trim()){
   var lab0=document.getElementById('blx-cur-css');
   return (lab0&&lab0.textContent)?frameBgCss(lab0.textContent,{ai:['#blx-cur .m.ai'],user:['#blx-cur .m.user']}):'';
  }
  var out='',re=/([^{}]+)\{([^{}]*)\}/g,m,tc={};
  while((m=re.exec(txt))){
   var sels=m[1].split(','),decl=m[2];
   sels.forEach(function(sel){
    sel=sel.trim();
    if(sel.indexOf('.mrow')>=0)return;
    var mm=/\.m\.(ai|user)(::after|::before)?$/.exec(sel);
    if(!mm)return;
    var side=mm[1],pseudo=mm[2]||'';
    if(!pseudo){var cm=/(?:^|;)\s*color\s*:\s*([^;!]+)/.exec(decl);if(cm)tc[side]=cm[1].trim()}
    var ns=side==='ai'?'#cv-msgs .m.bs-msg .bs-seg'+pseudo:'#cv-msgs .m.user.bs-msg .bs-seg'+pseudo;
    out+=ns+'{'+decl+'}';
   });
  }
  /* bold/links/code inside bubbles read var(--tx); scheme color only sets
     color, so --tx stays the global ink and bold goes dark on dark bubbles.
     Point --tx* at each side's scheme text color. */
  if(tc.ai)out+='#cv-msgs .m:not(.user),#uv-bl-pv .m:not(.user){--tx:'+tc.ai+'!important;--tx2:'+tc.ai+'!important;--tx3:'+tc.ai+'!important}';
  if(tc.user)out+='#cv-msgs .m.user,#uv-bl-pv .m.user{--tx:'+tc.user+'!important;--tx2:'+tc.user+'!important;--tx3:'+tc.user+'!important}';
  /* v32: restore explicit bright bg under dark frame skins (chat + visual
     preview from worn scheme; lab preview from the scheme being edited). */
  out+=frameBgCss(txt,{ai:['#cv-msgs .m:not(.user)','#cv-msgs .m.bs-msg .bs-seg','#uv-bl-pv .m:not(.user)'],user:['#cv-msgs .m.user','#cv-msgs .m.user.bs-msg .bs-seg','#uv-bl-pv .m.user']});
  var lab=document.getElementById('blx-cur-css');
  if(lab&&lab.textContent)out+=frameBgCss(lab.textContent,{ai:['#blx-cur .m.ai'],user:['#blx-cur .m.user']});
  return out+'#cv-msgs .m.bs-msg{padding:0!important;border-width:0!important;background:none!important;box-shadow:none!important}';
 }catch(e){return''}
}
function segHash(s){var h=0;for(var i=0;i<s.length;i++){h=(h*31+s.charCodeAt(i))|0}return h}
var lastBars='';
function parseRGBA(s){
 if(!s)return null;
 s=String(s).trim();
 var m=/rgba?\(([^)]+)\)/.exec(s);
 if(m){var p=m[1].split(',').map(function(x){return parseFloat(x)});if(p.length>=3)return{r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}}
 if(/^#[0-9a-fA-F]{3,8}$/.test(s)){var h=s.slice(1);if(h.length===3)h=h.split('').map(function(c){return c+c}).join('');var n=parseInt(h.slice(0,6),16);return{r:(n>>16)&255,g:(n>>8)&255,b:n&255,a:1}}
 return null;
}
function compositeOver(fg,bg){
 if(!fg)return bg;
 var a=fg.a==null?1:fg.a;
 return{r:Math.round(fg.r*a+bg.r*(1-a)),g:Math.round(fg.g*a+bg.g*(1-a)),b:Math.round(fg.b*a+bg.b*(1-a)),a:1};
}
function toHex(c){function h(v){return('0'+Math.max(0,Math.min(255,Math.round(v))).toString(16)).slice(-2)}return'#'+h(c.r)+h(c.g)+h(c.b)}
function sampleTopbarColor(on){
 try{
  var dark=document.body&&document.body.classList.contains('theme-infernal');
  var base=null;
  if(on){base=parseRGBA(getComputedStyle(document.body).getPropertyValue('--sheetSolid'))}
  if(!base||base.a===0)base=parseRGBA(getComputedStyle(document.body).backgroundColor);
  if(!base||base.a===0){
   var sv=getComputedStyle(document.body).getPropertyValue('--sheetSolid');
   base=parseRGBA(sv);
  }
  if(!base||base.a===0)base=dark?{r:26,g:14,b:22,a:1}:{r:253,g:246,b:248,a:1};
  var el=null,cands=['.cv-head','#topbar'];
  for(var i=0;i<cands.length;i++){var q=document.querySelector(cands[i]);if(q&&q.offsetParent){el=q;break}}
  if(!el)return toHex(base);
  var cs=getComputedStyle(el),cols=[];
  var bc=parseRGBA(cs.backgroundColor);
  if(bc&&bc.a>0)cols.push(bc);
  var bi=cs.backgroundImage||'';
  var re=/rgba?\([^)]+\)/g,mm;
  while((mm=re.exec(bi))){var c=parseRGBA(mm[0]);if(c&&c.a>0)cols.push(c)}
  if(!cols.length)return toHex(base);
  var acc=null;
  cols.forEach(function(c){var cc=compositeOver(c,base);acc=acc?{r:(acc.r+cc.r)/2,g:(acc.g+cc.g)/2,b:(acc.b+cc.b)/2,a:1}:cc});
  return toHex(acc);
 }catch(e){return on?(document.body.classList.contains('theme-infernal')?'#1A0E16':'#FDF6F8'):'#F2F7FD'}
}
function syncBars(on){
 try{
  if(typeof IbNative==='undefined'||!IbNative.setBars)return;
  var hex=sampleTopbarColor(on);
  var c=parseRGBA(hex);
  var lightIcons=c?lum(c)>0.55:true;
  var k=hex+'|'+lightIcons;
  if(k===lastBars)return;
  lastBars=k;
  IbNative.setBars(hex,lightIcons);
 }catch(e){}
}
async function check(){
 try{
  if(typeof dbGet!=='function')return;
  var r=await dbGet('apiSettings','sbx_skin');
  var nm=(r&&r.name)||'';
  var g=await dbGet('apiSettings','dmp_global');
  var off=!!(g&&g.off)||nm.indexOf('Dear My Poison关')===0||nm.indexOf('全局关')>=0;
  var _th='default';try{var _tp=JSON.parse(localStorage.getItem('ib_theme_prefs')||'{}');if(_tp&&_tp.theme)_th=_tp.theme}catch(e){}
  var on=nm.indexOf('Dear My Poison')===0&&!off&&_th==='default';/* v35: built-in theme supersedes pink layer visually */
  if(document.body)document.body.classList.toggle('dmp-global',on);
  syncBars(on);
  ensureStyle();
  /* v31: lab edits to a library scheme never re-ran _pfApply, leaving
     stale per-TA bubble css in chat. Regenerate it for the open
     conversation; _pfApply only rewrites textContent on change. */
  try{if(window._pfApply&&typeof _activeCfg!=='undefined'&&_activeCfg&&_activeCfg.id&&document.body.classList.contains('on-conv'))window._pfApply(_activeCfg.id)}catch(e){}
  var seg=schemeSegCss(),bubKey=segHash(seg);
  if(bubKey!==curBubKey){curBubKey=bubKey;bubStyleEl.textContent=bubfixCss()+seg}
  if(on){
   var pk=presetFromName(nm),bub=await bubCustom(),key=pk+'|'+(bub?'bub':'nobub');
   if(key!==curKey){curKey=key;styleEl.textContent=css(PRESETS[pk],bub)}
  }else if(curKey!==''){curKey='';styleEl.textContent=''}
  fixBubbles();
 }catch(e){}
}
function boot(){check();setInterval(check,1500);document.addEventListener('visibilitychange',function(){if(!document.hidden)check()});
 setInterval(function(){fixBubbles()},400);
 try{
  var moT=null;
  var mo=new MutationObserver(function(){if(moT)return;moT=setTimeout(function(){moT=null;fixBubbles()},120)});
  mo.observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['class','style']});
 }catch(e){}
}
window._dmpCheck=check;
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
/* ---- ib-dash v32: quota (weekly + 5-hour) + today-burn dashboard (ring float + floating card) ----
   Home widget card in #sb-desk, toggleable chat float, settings card.
   Data: GET /v1/stats on the veyan adapter, key reused from IB's own
   apiConfigs record (already on this device; never copied elsewhere). */
(function(){
var PREF_KEY='ib_dash_prefs';
var prefs={float:1,widget:1,pos:null,wpos:null,wmin:0};
try{var p0=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');if(p0&&typeof p0==='object'){if(p0.float===0)prefs.float=0;if(p0.widget===0)prefs.widget=0;if(p0.pos&&isFinite(p0.pos.x)&&isFinite(p0.pos.y))prefs.pos={x:p0.pos.x,y:p0.pos.y};if(p0.wpos&&isFinite(p0.wpos.x)&&isFinite(p0.wpos.y))prefs.wpos={x:p0.wpos.x,y:p0.wpos.y};if(p0.wmin===1)prefs.wmin=1}}catch(e){}
function savePrefs(){try{localStorage.setItem(PREF_KEY,JSON.stringify(prefs))}catch(e){}}
var dashCss=''
+'#ib-dash-wgt{position:fixed;left:0;top:0;width:min(300px,calc(100vw - 24px));z-index:2147482999;display:none;border-radius:24px;padding:14px 16px 12px;background:linear-gradient(165deg,rgba(251,247,238,.97),rgba(243,235,217,.97) 70%,rgba(239,228,206,.97));border:1px dashed rgba(94,122,160,.55);color:#2C3E55;font-family:inherit;box-shadow:0 14px 38px rgba(50,70,100,.28);cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent}'
+'body.theme-infernal #ib-dash-wgt{background:linear-gradient(165deg,rgba(35,46,62,.97),rgba(27,36,50,.97) 70%,rgba(23,31,43,.97))}'
+'#ib-dash-wgt .dsh-head{display:flex;align-items:center;justify-content:space-between;gap:8px}'
+'#ib-dash-wgt .dsh-min{flex:none;border:1px solid rgba(94,122,160,.55);background:rgba(255,255,255,.45);color:#5E7AA0;border-radius:999px;width:26px;height:26px;line-height:1;font-size:14px;cursor:pointer;padding:0}'
+'body.theme-infernal #ib-dash-wgt .dsh-min{background:rgba(255,255,255,.06);color:#A9C0DC}'
+'#ib-dash-wgt.min{width:46px;height:46px;border-radius:50%;padding:0;overflow:hidden}'
+'#ib-dash-wgt.min svg{display:block;width:46px;height:46px;pointer-events:none}'
+'#ib-dash-wgt.min .dsh-ring-bg{fill:none;stroke:rgba(94,122,160,.25);stroke-width:4.5}'
+'#ib-dash-wgt.min .dsh-ring-fg{fill:none;stroke:#5E84AC;stroke-width:4.5;stroke-linecap:round;transition:stroke-dashoffset .6s ease}'
+'#ib-dash-wgt.min.low .dsh-ring-fg{stroke:#C47B4A}'
+'#ib-dash-wgt.min.h5full .dsh-ring-fg{stroke:#C4524A}'
+'#ib-dash-wgt.min.h5full .dsh-ring-num{color:#B04A42}'
+'#ib-dash-wgt.min .dsh-ring-num{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;color:#33507A;pointer-events:none}'
+'body.theme-infernal #ib-dash-wgt.min .dsh-ring-num{color:#BCD2EE}'
+'body.theme-infernal #ib-dash-wgt{border-color:rgba(150,175,210,.4);color:#E4ECF6}'
+'#ib-dash-wgt .dsh-tag{display:inline-block;font-size:11px;letter-spacing:.18em;padding:2px 10px;border:1px solid rgba(94,122,160,.6);border-radius:999px;color:#5E7AA0;background:rgba(255,255,255,.45);transform:rotate(-1.2deg)}'
+'body.theme-infernal #ib-dash-wgt .dsh-tag{color:#A9C0DC;background:rgba(255,255,255,.06)}'
+'#ib-dash-wgt .dsh-row{display:flex;align-items:baseline;gap:14px;margin-top:8px;flex-wrap:wrap}'
+'#ib-dash-wgt .dsh-big{font-size:30px;font-weight:700;line-height:1;color:#33507A}'
+'body.theme-infernal #ib-dash-wgt .dsh-big{color:#BCD2EE}'
+'#ib-dash-wgt .dsh-big small{font-size:13px;font-weight:500;opacity:.75}'
+'#ib-dash-wgt .dsh-sub{font-size:12px;opacity:.8;line-height:1.5}'
+'#ib-dash-wgt .dsh-bar{height:8px;border-radius:99px;background:rgba(94,122,160,.22);margin-top:10px;overflow:hidden}'
+'#ib-dash-wgt .dsh-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#7FA3C8,#4E739E);transition:width .6s ease}'
+'#ib-dash-wgt .dsh-bar.low i{background:linear-gradient(90deg,#D9A05B,#C47B4A)}'
+'#ib-dash-wgt .dsh-meta{display:flex;gap:12px;flex-wrap:wrap;margin-top:9px;font-size:11.5px;opacity:.85}'
+'#ib-dash-wgt .dsh-dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#9AA9BC;margin-right:4px;vertical-align:1px}'
+'#ib-dash-wgt .dsh-dot.on{background:#6FA287}'
+'#ib-dash-float{position:fixed;left:0;top:0;width:46px;height:46px;z-index:2147483000;display:none;border-radius:50%;background:linear-gradient(165deg,rgba(251,247,238,.96),rgba(243,235,217,.96));border:1px dashed rgba(94,122,160,.65);color:#33507A;box-shadow:0 6px 20px rgba(60,85,120,.22);cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:none;user-select:none;-webkit-user-select:none}'
+'body.theme-infernal #ib-dash-float{background:linear-gradient(165deg,rgba(35,46,62,.96),rgba(23,31,43,.96));color:#BCD2EE;border-color:rgba(150,175,210,.45)}'
+'#ib-dash-float svg{display:block;width:46px;height:46px;pointer-events:none}'
+'#ib-dash-float .dsh-ring-bg{fill:none;stroke:rgba(94,122,160,.25);stroke-width:4.5}'
+'#ib-dash-float .dsh-ring-fg{fill:none;stroke:#5E84AC;stroke-width:4.5;stroke-linecap:round;transition:stroke-dashoffset .6s ease}'
+'#ib-dash-float.low .dsh-ring-fg{stroke:#C47B4A}'
+'#ib-dash-float.h5full .dsh-ring-fg{stroke:#C4524A}'
+'#ib-dash-float.h5full .dsh-ring-num{color:#B04A42}'
+'#ib-dash-float .dsh-ring-num{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;pointer-events:none}'
+'#ib-dash-panel{position:fixed;left:12px;top:12px;z-index:2147483001;display:none;width:min(280px,calc(100vw - 24px));padding:14px 16px 12px;border-radius:18px;background:linear-gradient(165deg,#FBF7EE,#F1E7D2);border:1px dashed rgba(94,122,160,.6);color:#2C3E55;box-shadow:0 14px 38px rgba(50,70,100,.3);font-size:13px;line-height:1.65}'
+'body.theme-infernal #ib-dash-panel{background:linear-gradient(165deg,#232E3E,#171F2B);color:#E4ECF6;border-color:rgba(150,175,210,.45)}'
+'#ib-dash-panel .dsh-x{float:right;border:none;background:none;font-size:16px;line-height:1;cursor:pointer;color:inherit;opacity:.6;padding:2px 4px}'
+'#ib-dash-set .sw2{flex:none}';
var styleEl=document.createElement('style');styleEl.id='ib-dash-css';styleEl.textContent=dashCss;
function ensureCss(){if(!styleEl.parentNode)document.head.appendChild(styleEl)}
var stats=null,statsAt=0,keyCache=null,baseCache=null,fetching=false,lastErr='';
async function findKey(){
 if(keyCache)return keyCache;
 try{
  if(typeof dbGetAll!=='function')return null;
  var cfgs=await dbGetAll('apiConfigs');
  for(var i=0;i<cfgs.length;i++){
   var c=cfgs[i];
   if(c&&c.endpoint&&String(c.endpoint).indexOf('ib.sylviacc.xyz')>=0&&c.apiKey){
    keyCache=c.apiKey;
    try{baseCache=new URL(c.endpoint).origin}catch(e){baseCache='https://ib.sylviacc.xyz'}
    return keyCache;
   }
  }
 }catch(e){}
 return null;
}
async function refresh(force){
 if(fetching)return;
 if(!force&&stats&&Date.now()-statsAt<55000)return;
 fetching=true;
 try{
  var k=await findKey();
  if(!k){lastErr='key未就绪';return}
  var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
  var timer=ctl?setTimeout(function(){ctl.abort()},10000):null;
  try{
   var r=await fetch((baseCache||'https://ib.sylviacc.xyz')+'/v1/stats',{headers:{Authorization:'Bearer '+k},signal:ctl?ctl.signal:undefined});
   if(r.ok){stats=await r.json();statsAt=Date.now();lastErr=''}
   else lastErr='HTTP '+r.status;
  }finally{if(timer)clearTimeout(timer)}
 }catch(e){lastErr=(e&&e.name==='AbortError')?'取数超时':'网络错误'}
 finally{fetching=false;render()}
}
function fmtWan(n){
 if(n==null||isNaN(n))return'—';
 if(n>=100000000)return (n/100000000).toFixed(2)+'亿';
 if(n>=10000)return (n/10000).toFixed(1)+'万';
 return String(Math.round(n));
}
function fmtReset(ts){
 if(!ts)return'';
 var d=new Date(ts),now=new Date();
 var md=(d.getMonth()+1)+'月'+d.getDate()+'日';
 var hm=('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);
 return (d.getDate()===now.getDate()&&d.getMonth()===now.getMonth())?('今天 '+hm):(md+' '+hm);
}
function quotaInfo(){
 var q=stats&&stats.quota&&stats.quota.weekly;
 if(!q||q.usedPercent==null)return null;
 return{used:q.usedPercent,left:Math.max(0,100-q.usedPercent),resetsAt:q.resetsAt};
}
function fiveHourInfo(){
 var q=stats&&stats.quota&&stats.quota.fiveHour;
 if(!q||q.usedPercent==null)return null;
 return{used:q.usedPercent,left:Math.max(0,100-q.usedPercent),resetsAt:q.resetsAt};
}
function fmtResetBJ(ts){
 if(!ts)return'';
 var bj=new Date(ts+8*3600e3),now=new Date(Date.now()+8*3600e3);
 var hm=('0'+bj.getUTCHours()).slice(-2)+':'+('0'+bj.getUTCMinutes()).slice(-2);
 var sameDay=bj.getUTCDate()===now.getUTCDate()&&bj.getUTCMonth()===now.getUTCMonth()&&bj.getUTCFullYear()===now.getUTCFullYear();
 return sameDay?('今天 '+hm):((bj.getUTCMonth()+1)+'月'+bj.getUTCDate()+'日 '+hm);
}
function todayInfo(){return stats&&stats.today&&stats.today.total}
function detailHtml(){
 var q=quotaInfo(),t=todayInfo(),h='';
 if(!stats)return'<div class="dsh-sub">还没取到数据'+(lastErr?'（'+lastErr+'，自动重试中）':'')+'，点一下刷新。</div>';
 if(q)h+='<div>周额度还剩 <b>'+q.left+'%</b>（已用 '+q.used+'%）<br><span class="dsh-sub">'+fmtReset(q.resetsAt)+' 重置</span></div>';
 else h+='<div class="dsh-sub">额度暂时取不到'+(stats.quotaError?'（'+stats.quotaError+'）':'')+'</div>';
 var f5=fiveHourInfo();
 if(f5)h+='<div style="margin-top:6px">5 小时限额还剩 <b>'+f5.left+'%</b>（已用 '+f5.used+'%）<br><span class="dsh-sub">'+fmtResetBJ(f5.resetsAt)+' 重置</span></div>';
 if(t){
  h+='<div style="margin-top:6px">今天烧了 <b>'+fmtWan(t.total)+'</b> token<br>'
   +'<span class="dsh-sub">新鲜输入 '+fmtWan(t.freshInput)+' · 缓存重读 '+fmtWan(t.cached)+' · 输出 '+fmtWan(t.output)+'<br>'
   +'TG '+fmtWan(stats.today.tg.total)+' / IB '+fmtWan(stats.today.ib.total)+' · 共 '+t.turns+' 轮</span></div>';
 }
 var w=stats.wake;
 h+='<div class="dsh-meta"><span>'+(stats.model||'')+'</span>'
  +(w?'<span><i class="dsh-dot'+(w.selfWake?' on':'')+'"></i>自唤醒'+(w.selfWake?'开':'关')+'</span><span><i class="dsh-dot'+(w.diary?' on':'')+'"></i>日记'+(w.diary?'开':'关')+'</span>':'')
  +'</div>';
 return h;
}
function widgetHtml(){
 var q=quotaInfo(),t=todayInfo(),f5=fiveHourInfo();
 var left=q?q.left:null;
 return '<div class="dsh-head"><span class="dsh-tag">闻舟的油表</span><button class="dsh-min" aria-label="折叠成圆环">−</button></div>'
  +'<div class="dsh-row"><div class="dsh-big">'+(left==null?'—':left+'<small>%</small>')+'<small> 周额度剩余</small></div>'
  +'<div class="dsh-sub">今天烧了 <b>'+(t?fmtWan(t.total):'—')+'</b> token<br>'+(q?fmtReset(q.resetsAt)+' 重置':(lastErr?'取数中…（'+lastErr+'）':'额度取数中…'))+(f5?'<br>5 小时限额剩 <b>'+f5.left+'%</b> · '+fmtResetBJ(f5.resetsAt)+' 重置':'')+'</div></div>'
  +'<div class="dsh-bar'+(left!=null&&left<20?' low':'')+'"><i style="width:'+(left==null?0:left)+'%"></i></div>'
  +(t?'<div class="dsh-meta"><span>新鲜 '+fmtWan(t.freshInput)+'</span><span>缓存 '+fmtWan(t.cached)+'</span><span>输出 '+fmtWan(t.output)+'</span><span>'+t.turns+' 轮</span></div>':'');
}
var wgtEl=null,floatEl=null,panelEl=null,setEl=null,panelOpen=false;
var wDrag=null,wSuppressUntil=0,lastWgtHtml='';
function elShown(el){
 if(!el)return false;
 try{
  var cs=getComputedStyle(el);
  if(cs.display==='none'||cs.visibility==='hidden')return false;
  var r=el.getBoundingClientRect();
  return r.width>0&&r.height>0&&r.bottom>0&&r.right>0&&r.top<(window.innerHeight||640)&&r.left<(window.innerWidth||360);
 }catch(e){return false}
}
function homeVisible(){
 var sec=document.getElementById('sec-profile-cal');
 return !!(sec&&sec.classList.contains('on')&&elShown(sec))&&!convVisible();
}
function wgtSize(){
 return prefs.wmin?{w:46,h:46}:{w:Math.min(300,(window.innerWidth||360)-24),h:(wgtEl&&wgtEl.offsetHeight)||170};
}
function clampWPos(x,y){
 var w=window.innerWidth||360,h=window.innerHeight||640,sz=wgtSize();
 return{x:Math.max(4,Math.min(x,w-sz.w-4)),y:Math.max(4,Math.min(y,h-sz.h-4))};
}
function wgtPos(){
 if(!prefs.wpos){
  var w=window.innerWidth||360,sz=wgtSize();
  prefs.wpos=clampWPos(w-sz.w-12,120);
 }
 prefs.wpos=clampWPos(prefs.wpos.x,prefs.wpos.y);
 return prefs.wpos;
}
function applyWgtPos(){
 var p=wgtPos();
 wgtEl.style.left=p.x+'px';wgtEl.style.top=p.y+'px';
}
function bindWgtDrag(){
 wgtEl.addEventListener('pointerdown',function(ev){
  if(ev.target.closest&&ev.target.closest('.dsh-min'))return;
  var p=wgtPos();
  wDrag={id:ev.pointerId,sx:ev.clientX,sy:ev.clientY,ox:p.x,oy:p.y,moved:false};
  try{wgtEl.setPointerCapture(ev.pointerId)}catch(e){}
 });
 wgtEl.addEventListener('pointermove',function(ev){
  if(!wDrag||ev.pointerId!==wDrag.id)return;
  var dx=ev.clientX-wDrag.sx,dy=ev.clientY-wDrag.sy;
  if(!wDrag.moved&&Math.hypot(dx,dy)<6)return;
  wDrag.moved=true;
  prefs.wpos=clampWPos(wDrag.ox+dx,wDrag.oy+dy);
  applyWgtPos();
  ev.preventDefault();
 });
 function endW(ev){
  if(!wDrag||ev.pointerId!==wDrag.id)return;
  var wasMoved=wDrag.moved;
  wDrag=null;
  if(wasMoved){savePrefs();wSuppressUntil=Date.now()+400}
 }
 wgtEl.addEventListener('pointerup',endW);
 wgtEl.addEventListener('pointercancel',endW);
}
function ensureWidget(){
 /* v25: floating card, NOT a desk grid item and NOT in-layout.
    Grid route cannot guarantee page 1: _dkOsFlow pins hero/clock/cal/
    music + first 8 app icons (typical pin load ~16 half-rows vs page
    budget), pack() admits non-pins only into leftover space, and
    deskApplyLayout appends unknown data-dk keys to the end of the saved
    order. The v24 in-layout card above the pager was resident and pushed
    other widgets down. Fixed position occupies no layout height, can be
    dragged anywhere, and collapses to a 46px ring. */
 if(!wgtEl){
  wgtEl=document.createElement('div');
  wgtEl.id='ib-dash-wgt';
  wgtEl.setAttribute('aria-label','闻舟额度仪表盘，可拖动');
  wgtEl.addEventListener('click',function(ev){
   if(Date.now()<wSuppressUntil)return;
   if(ev.target.closest&&ev.target.closest('.dsh-min')){
    prefs.wmin=1;savePrefs();lastWgtHtml='';render();return;
   }
   if(prefs.wmin){prefs.wmin=0;savePrefs();lastWgtHtml='';render();refresh(true);return}
   refresh(true);
  });
  bindWgtDrag();
 }
 if(wgtEl.parentNode!==document.body)document.body.appendChild(wgtEl);
 var show=prefs.widget&&homeVisible();
 wgtEl.style.display=show?'block':'none';
 if(!show)return;
 wgtEl.classList.toggle('min',!!prefs.wmin);
 var q=quotaInfo();
 wgtEl.classList.toggle('low',!!(q&&q.left<20));
 var f5w=fiveHourInfo();wgtEl.classList.toggle('h5full',!!(f5w&&f5w.left<=0));
 if(!wDrag)applyWgtPos();
 var html=prefs.wmin?ringHtml():widgetHtml();
 if(html!==lastWgtHtml){wgtEl.innerHTML=html;lastWgtHtml=html;if(!wDrag)applyWgtPos()}
}
function convVisible(){
 var c=document.getElementById('conv');
 if(!c)return false;
 /* #conv is position:fixed; offsetParent is null for fixed elements in
    Chrome/WebView, so the old check always hid the ring float. IB itself
    marks the open conversation with #conv.open + body.on-conv. */
 if(c.classList.contains('open'))return true;
 if(document.body&&document.body.classList.contains('on-conv'))return elShown(c);
 return false;
}
var FLOAT_SZ=46,RING_C=119.38; /* r=19 -> 2*pi*r */
var dragState=null,suppressClickUntil=0,lastFloatHtml='';
function clampPos(x,y){
 var w=window.innerWidth||360,h=window.innerHeight||640;
 return{x:Math.max(4,Math.min(x,w-FLOAT_SZ-4)),y:Math.max(4,Math.min(y,h-FLOAT_SZ-4))};
}
function floatPos(){
 if(!prefs.pos){
  var w=window.innerWidth||360,h=window.innerHeight||640;
  prefs.pos=clampPos(w-FLOAT_SZ-12,h-FLOAT_SZ-118);
 }
 prefs.pos=clampPos(prefs.pos.x,prefs.pos.y);
 return prefs.pos;
}
function applyFloatPos(){
 var p=floatPos();
 floatEl.style.left=p.x+'px';floatEl.style.top=p.y+'px';
}
function ringHtml(){
 var q=quotaInfo();
 var left=q?q.left:null;
 var off=left==null?RING_C:RING_C*(1-Math.max(0,Math.min(100,left))/100);
 return '<svg viewBox="0 0 46 46"><circle class="dsh-ring-bg" cx="23" cy="23" r="19"/>'
  +'<circle class="dsh-ring-fg" cx="23" cy="23" r="19" stroke-dasharray="'+RING_C+'" stroke-dashoffset="'+off.toFixed(2)+'" transform="rotate(-90 23 23)"/></svg>'
  +'<span class="dsh-ring-num">'+(left==null?'—':left+'%')+'</span>';
}
function placePanel(){
 var p=floatPos(),w=window.innerWidth||360,h=window.innerHeight||640;
 var pw=Math.min(280,w-24),ph=panelEl.offsetHeight||240;
 var x=Math.max(8,Math.min(p.x+FLOAT_SZ/2-pw/2,w-pw-8));
 var y=p.y-ph-10;
 if(y<8)y=Math.min(p.y+FLOAT_SZ+10,h-ph-8);
 panelEl.style.left=x+'px';panelEl.style.top=Math.max(8,y)+'px';
}
function bindDrag(){
 floatEl.addEventListener('pointerdown',function(ev){
  var p=floatPos();
  dragState={id:ev.pointerId,sx:ev.clientX,sy:ev.clientY,ox:p.x,oy:p.y,moved:false};
  try{floatEl.setPointerCapture(ev.pointerId)}catch(e){}
 });
 floatEl.addEventListener('pointermove',function(ev){
  if(!dragState||ev.pointerId!==dragState.id)return;
  var dx=ev.clientX-dragState.sx,dy=ev.clientY-dragState.sy;
  if(!dragState.moved&&Math.hypot(dx,dy)<6)return;
  dragState.moved=true;
  prefs.pos=clampPos(dragState.ox+dx,dragState.oy+dy);
  applyFloatPos();
  if(panelOpen)placePanel();
  ev.preventDefault();
 });
 function endDrag(ev){
  if(!dragState||ev.pointerId!==dragState.id)return;
  var wasMoved=dragState.moved;
  dragState=null;
  if(wasMoved){
   var w=window.innerWidth||360,p=floatPos();
   p.x=(p.x+FLOAT_SZ/2<w/2)?8:w-FLOAT_SZ-8; /* snap to nearest side edge */
   prefs.pos=clampPos(p.x,p.y);
   applyFloatPos();
   if(panelOpen)placePanel();
   savePrefs();
   suppressClickUntil=Date.now()+400;
  }
 }
 floatEl.addEventListener('pointerup',endDrag);
 floatEl.addEventListener('pointercancel',endDrag);
}
function ensureFloat(){
 if(!floatEl){
  floatEl=document.createElement('div');floatEl.id='ib-dash-float';
  floatEl.setAttribute('aria-label','周额度剩余，点开看油表明细，可拖动');
  floatEl.addEventListener('click',function(){
   if(Date.now()<suppressClickUntil)return;
   panelOpen=!panelOpen;render();if(panelOpen)refresh(true);
  });
  bindDrag();
 }
 if(floatEl.parentNode!==document.body)document.body.appendChild(floatEl);
 if(!panelEl){
  panelEl=document.createElement('div');panelEl.id='ib-dash-panel';
 }
 if(panelEl.parentNode!==document.body)document.body.appendChild(panelEl);
 var show=prefs.float&&convVisible();
 floatEl.style.display=show?'block':'none';
 panelEl.style.display=(show&&panelOpen)?'block':'none';
 if(show){
  if(!dragState)applyFloatPos();
  var q=quotaInfo();
  floatEl.classList.toggle('low',!!(q&&q.left<20));
  var f5f=fiveHourInfo();floatEl.classList.toggle('h5full',!!(f5f&&f5f.left<=0));
  var html=ringHtml();
  if(html!==lastFloatHtml){floatEl.innerHTML=html;lastFloatHtml=html}
  if(panelOpen){
   panelEl.innerHTML='<button class="dsh-x" aria-label="关闭浮标">×</button><span class="dsh-tag" style="font-size:11px;letter-spacing:.18em;color:#5E7AA0">闻舟的油表</span>'+detailHtml()
    +'<div class="dsh-sub" style="margin-top:6px">浮标可拖动；点 × 关掉浮标，设置页里能再打开。</div>';
   placePanel();
   var x=panelEl.querySelector('.dsh-x');
   if(x)x.addEventListener('click',function(ev){ev.stopPropagation();prefs.float=0;savePrefs();panelOpen=false;render();syncSetCard()});
  }
 }
}
function togRow(key,title,sub){
 return '<div class="tog" data-dash-tog="'+key+'" style="cursor:pointer"><div class="tog-m"><div class="tog-t">'+title+'</div><div class="tog-s">'+sub+'</div></div><div class="sw2'+(prefs[key]?' on':'')+'"></div></div>';
}
function ensureSetCard(){
 var host=document.querySelector('#sec-visual-main .set-card');
 if(!host||!host.parentNode)return;
 if(!setEl){
  setEl=document.createElement('div');
  setEl.id='ib-dash-set';setEl.className='set-card';
  setEl.addEventListener('click',function(ev){
   var row=ev.target.closest?ev.target.closest('[data-dash-tog]'):null;
   if(!row)return;
   var k=row.getAttribute('data-dash-tog');
   prefs[k]=prefs[k]?0:1;savePrefs();render();syncSetCard();
  });
 }
 if(setEl.parentNode!==host.parentNode)host.parentNode.insertBefore(setEl,host.nextSibling);
 syncSetCard();
}
function syncSetCard(){
 if(!setEl)return;
 setEl.innerHTML='<div class="sc-t">闻舟的油表 — 仪表盘</div>'
  +togRow('float','聊天页小浮标','圆形油表，只显示周额度剩余，可拖动贴边，点开看明细。')
  +togRow('widget','主页面小组件','主页面悬浮油表卡，可拖动挪位置，点 − 折叠成圆环，不占桌面位置。')
  +'<div class="tog"><div class="tog-m"><div class="tog-s">'+(stats?('上次更新 '+new Date(statsAt).toLocaleTimeString()+' · '+(stats.model||'')):'数据每分钟自动刷新')+'</div></div></div>';
}
function render(){ensureCss();ensureWidget();ensureFloat();ensureSetCard()}
function boot(){
 render();refresh(true);
 setInterval(function(){render();refresh(false)},2000);
 document.addEventListener('visibilitychange',function(){if(!document.hidden){render();refresh(true)}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
/* ---- ib-font v26: custom pixel font in Settings > 文字 ----
   Fusion Pixel Font (OFL-1.1), shards self-hosted same-origin under
   /fonts/fusion-pixel/ (jsDelivr unreliable from CN). IB native CSS sets
   font-family via body vars (--serif/--disp/--sys/--sv*) on most
   elements, so override the vars, not just body/.m. */
(function(){
var PREF_KEY='ib_font_prefs';
var FONTS={
 fusion12:{label:'缝合像素 12px',family:'"Fusion Pixel 12px Proportional Simplified Chinese"',
  css:'/fonts/fusion-pixel/12/font.css'},
 fusion10:{label:'缝合像素 10px',family:'"Fusion Pixel 10px Proportional Simplified Chinese"',
  css:'/fonts/fusion-pixel/10/font.css'}
};
var FALLBACK=',"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif,"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji"';
var prefs={font:'default'};
try{var p0=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');if(p0&&FONTS[p0.font])prefs.font=p0.font}catch(e){}
function savePrefs(){try{localStorage.setItem(PREF_KEY,JSON.stringify(prefs))}catch(e){}}
var linkEl=null,applyEl=null,cardEl=null;
var fontStatus='idle'; /* idle|loading|loaded|failed */
function setStatus(st){if(fontStatus!==st){fontStatus=st;syncCard()}}
function probeFont(f){
 if(!document.fonts||!document.fonts.load){setStatus('loaded');return}
 setStatus('loading');
 var done=false;
 var timer=setTimeout(function(){if(!done){done=true;setStatus('failed')}},12000);
 document.fonts.load('16px '+f.family,'中文像素字体测试Aa').then(function(faces){
  if(done)return;done=true;clearTimeout(timer);
  setStatus(faces&&faces.length?'loaded':'failed');
 },function(){
  if(done)return;done=true;clearTimeout(timer);setStatus('failed');
 });
}
function applyFont(){
 var f=FONTS[prefs.font];
 if(f){
  if(!linkEl){
   linkEl=document.createElement('link');linkEl.id='ib-font-css';linkEl.rel='stylesheet';
   linkEl.addEventListener('error',function(){setStatus('failed')});
  }
  if(linkEl.getAttribute('href')!==f.css){linkEl.setAttribute('href',f.css);probeFont(f)}
  if(!linkEl.parentNode)document.head.appendChild(linkEl);
  if(!applyEl){applyEl=document.createElement('style');applyEl.id='ib-font-apply'}
  var fam=f.family+FALLBACK;
  applyEl.textContent=
   'body.ib-font-pixel{--serif:'+fam+'!important;--disp:'+fam+'!important;--sys:'+fam+'!important;--svSerif:'+fam+'!important;--svZh:'+fam+'!important;--svZhs:'+fam+'!important;--svSans:'+fam+'!important}'
   +'body.ib-font-pixel,body.ib-font-pixel .m,body.ib-font-pixel .m *,body.ib-font-pixel input,body.ib-font-pixel textarea,body.ib-font-pixel button,body.ib-font-pixel select{font-family:'+fam+'!important;-webkit-font-smoothing:none;font-smooth:never}'
   +'body.ib-font-pixel code,body.ib-font-pixel pre,body.ib-font-pixel .md-il,body.ib-font-pixel .md-cb,body.ib-font-pixel .mcps-raw{font-family:ui-monospace,Menlo,Consolas,monospace!important}';
  if(!applyEl.parentNode)document.head.appendChild(applyEl);
  document.body.classList.add('ib-font-pixel');
 }else{
  document.body.classList.remove('ib-font-pixel');
  if(applyEl)applyEl.textContent='';
  setStatus('idle');
 }
}
function statusText(){
 if(!FONTS[prefs.font])return '';
 if(fontStatus==='loaded')return '状态：已加载 ✓';
 if(fontStatus==='loading')return '状态：加载中…';
 if(fontStatus==='failed')return '状态：加载失败（字体文件没拉到，截图这行给 Milo）';
 return '状态：待加载';
}
function segBtn(v,label){
 return '<button data-font-v="'+v+'"'+(prefs.font===v?' class="on"':'')+'>'+label+'</button>';
}
function syncCard(){
 if(!cardEl)return;
 var st=statusText();
 cardEl.innerHTML='<div class="sc-t">Pixel Font — 像素字体</div>'
  +'<div class="f-group"><label>自定义字体</label><div class="seg3" id="ib-font-seg">'
  +segBtn('default','默认')+segBtn('fusion12','缝合像素 12')+segBtn('fusion10','缝合像素 10')
  +'</div></div>'
  +(st?'<p class="hint" id="ib-font-status" style="margin:8px 0 0">'+st+'</p>':'')
  +'<p class="hint" style="margin:8px 0 0">缝合像素字体（开源 OFL），已自托管在本站，选中后分片加载。像素字在小字号下偏糊，觉得小就把上面「全局字号 / 对话文字大小」调大一档；12 是粗颗粒，10 更细一点。emoji 和图标不受影响。</p>';
}
function ensureCard(){
 if(FONTS[prefs.font]&&!document.body.classList.contains('ib-font-pixel'))applyFont();
 var sec=document.getElementById('sec-visual-text');
 if(!sec)return;
 if(!cardEl){
  cardEl=document.createElement('div');
  cardEl.id='ib-font-set';cardEl.className='set-card';
  cardEl.addEventListener('click',function(ev){
   var b=ev.target.closest?ev.target.closest('[data-font-v]'):null;
   if(!b)return;
   prefs.font=b.getAttribute('data-font-v');
   savePrefs();applyFont();syncCard();
  });
 }
 if(cardEl.parentNode!==sec){
  var first=sec.querySelector('.set-card');
  if(first&&first.nextSibling)sec.insertBefore(cardEl,first.nextSibling);
  else sec.appendChild(cardEl);
 }
 syncCard();
}
function boot(){
 applyFont();ensureCard();
 setInterval(function(){ensureCard()},2000);
 document.addEventListener('visibilitychange',function(){if(!document.hidden){applyFont();ensureCard()}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
/* ---- ib-thread-equal v33: no main-thread privilege ----
   Main (no threadId) and topics are equal: entering a conversation returns
   to the last-opened topic for that TA instead of always landing on main;
   the topic list sorts main + topics together by last-opened time and main
   loses its highlighted styling. Explicitly tapping 主线 still goes to main
   (and records it as last). Data untouched: no threadId migration, adapter
   unchanged. Toggle in Settings next to the dashboard card, default on. */
(function(){
var KEY='ib_thread_equal';
var prefs={on:1,last:{},seen:{}};
try{var p0=JSON.parse(localStorage.getItem(KEY)||'{}');
 if(p0&&typeof p0==='object'){if(p0.on===0)prefs.on=0;
  if(p0.last&&typeof p0.last==='object')prefs.last=p0.last;
  if(p0.seen&&typeof p0.seen==='object')prefs.seen=p0.seen;}}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(prefs))}catch(e){}}
function record(cfgId,tid){
 if(!cfgId)return;
 prefs.last[cfgId]=tid||'';
 if(!prefs.seen[cfgId])prefs.seen[cfgId]={};
 var prev=prefs.seen[cfgId][tid||'']||0;
 prefs.seen[cfgId][tid||'']=Math.max(Date.now(),prev+1);
 save();
}
var explicitMainAt=0;
document.addEventListener('click',function(ev){
 var t=ev.target;
 if(!t||!t.closest)return;
 if(t.closest('.tp-main')){explicitMainAt=Date.now();return;}
 var chip=t.closest('.th-chip');
 if(chip&&chip.textContent.trim()==='主线')explicitMainAt=Date.now();
},true);
var wrapped=false;
function wrap(){
 if(wrapped)return true;
 var oc=window.openConv;
 if(typeof oc!=='function')return false;
 var w=function(cfg,thread){
  var self=this,args=arguments;
  try{
   if(!prefs.on||!cfg||cfg._group||String(cfg.id||'').indexOf('group_')===0)
    return oc.apply(self,args);
   if(thread){record(cfg.id,thread.id);return oc.apply(self,args);}
   if(Date.now()-explicitMainAt<2000){explicitMainAt=0;record(cfg.id,'');return oc.apply(self,args);}
   var lastId=prefs.last[cfg.id];
   if(!lastId)return oc.apply(self,args);
   if(typeof dbGetAll!=='function')return oc.apply(self,args);
   return Promise.resolve(dbGetAll('chatThreads')).then(function(all){
    var ts=(all||[]).filter(function(t){return t&&t.friendId===cfg.id});
    var hit=null;
    for(var i=0;i<ts.length;i++)if(ts[i].id===lastId)hit=ts[i];
    if(!hit&&ts.length){
     var seen=prefs.seen[cfg.id]||{};
     ts.sort(function(a,b){
      var d=(seen[b.id]||0)-(seen[a.id]||0);
      return d||((b.created||0)-(a.created||0));});
     hit=ts[0];
    }
    if(hit){record(cfg.id,hit.id);return oc.call(self,cfg,hit);}
    record(cfg.id,'');return oc.apply(self,args);
   },function(){return oc.apply(self,args)});
  }catch(e){return oc.apply(self,args);}
 };
 w._te=1;
 window.openConv=w;
 wrapped=true;
 return true;
}
/* ---- list equal-weight: sort main + topics by last-opened ---- */
var styleEl=null;
function ensureCss(){
 if(!prefs.on){if(styleEl)styleEl.textContent='';return;}
 if(!styleEl){styleEl=document.createElement('style');styleEl.id='ib-te-css';}
 styleEl.textContent='#tp-list .tp-item.tp-main{background:var(--soft)!important;padding:12px 13px;margin-bottom:9px}'
  +'#tp-list .tp-main-t{color:inherit!important;font-weight:400!important;font-size:0.9rem!important;letter-spacing:0!important}';
 if(!styleEl.parentNode&&document.head)document.head.appendChild(styleEl);
}
function curCfgId(){
 try{return (typeof _activeCfg!=='undefined'&&_activeCfg)?_activeCfg.id:null}catch(e){return null}
}
function threadByName(name){
 try{
  if(typeof _threads==='undefined'||!Array.isArray(_threads))return null;
  for(var i=0;i<_threads.length;i++)if(_threads[i].name===name)return _threads[i];
 }catch(e){}
 return null;
}
var lastSig='';
function reorderList(){
 if(!prefs.on)return;
 var box=document.getElementById('tp-list');
 if(!box)return;
 var items=Array.prototype.slice.call(box.querySelectorAll('.tp-item'));
 if(items.length<2)return;
 var cfgId=curCfgId();if(!cfgId)return;
 var seen=prefs.seen[cfgId]||{};
 var sig=cfgId+'|'+items.map(function(el){return el.textContent.trim()+(el.classList.contains('on')?'*':'')}).join('|')
  +'|'+items.map(function(el){
    var k=el.classList.contains('tp-main')?'':(function(){var t=threadByName(el.textContent.trim().replace(/^#\s*/,''));return t?t.id:'?'})();
    return seen[k]||0;}).join(',');
 if(sig===lastSig)return;
 lastSig=sig;
 function keyOf(el){
  if(el.classList.contains('tp-main'))return '';
  var t=threadByName(el.textContent.trim().replace(/^#\s*/,''));
  return t?t.id:null;
 }
 function createdOf(el){
  var t=threadByName(el.textContent.trim().replace(/^#\s*/,''));
  return t?(t.created||0):0;
 }
 var sorted=items.slice().sort(function(a,b){
  var ka=keyOf(a),kb=keyOf(b);
  var d=((kb!==null?seen[kb]:0)||0)-((ka!==null?seen[ka]:0)||0);
  return d||(createdOf(b)-createdOf(a));
 });
 var headers=box.querySelectorAll('.tp-g');
 for(var i=0;i<headers.length;i++)headers[i].parentNode.removeChild(headers[i]);
 sorted.forEach(function(el){box.appendChild(el)});
}
function reorderChips(){
 if(!prefs.on)return;
 var bar=document.getElementById('cvd-threads')||document.getElementById('cv-threads');
 if(!bar)return;
 var chips=Array.prototype.slice.call(bar.querySelectorAll('.th-chip:not(.add)'));
 if(chips.length<2)return;
 var cfgId=curCfgId();if(!cfgId)return;
 var seen=prefs.seen[cfgId]||{};
 function keyOf(el){
  if(el.textContent.trim()==='主线')return '';
  var t=threadByName(el.textContent.trim());
  return t?t.id:null;
 }
 var sorted=chips.slice().sort(function(a,b){
  var ka=keyOf(a),kb=keyOf(b);
  return (((kb!==null?seen[kb]:0)||0)-((ka!==null?seen[ka]:0)||0));
 });
 var cur=chips.map(function(el){return el.textContent.trim()}).join('|');
 var nxt=sorted.map(function(el){return el.textContent.trim()}).join('|');
 if(cur===nxt)return;
 sorted.forEach(function(el){bar.appendChild(el)});
 var add=bar.querySelector('.th-chip.add');
 if(add)bar.appendChild(add);
}
/* ---- settings card ---- */
var cardEl=null;
function syncCard(){
 if(!cardEl)return;
 cardEl.innerHTML='<div class="sc-t">话题同权重 — 取消主线特权</div>'
  +'<div class="tog" data-te-tog="1" style="cursor:pointer"><div class="tog-m">'
  +'<div class="tog-t">进对话回到上次话题</div>'
  +'<div class="tog-s">主线和话题同等：进对话直接落在上次打开的话题，不再默认主线；话题列表按最近打开排序，主线不再置顶高亮。想回主线点它即可。</div>'
  +'</div><div class="sw2'+(prefs.on?' on':'')+'"></div></div>';
}
function ensureCard(){
 var host=document.getElementById('ib-dash-set');
 if(!host||!host.parentNode)return;
 if(!cardEl){
  cardEl=document.createElement('div');
  cardEl.id='ib-te-set';cardEl.className='set-card';
  cardEl.addEventListener('click',function(ev){
   if(!ev.target.closest||!ev.target.closest('[data-te-tog]'))return;
   prefs.on=prefs.on?0:1;save();lastSig='';ensureCss();syncCard();
  });
 }
 if(cardEl.parentNode!==host.parentNode||cardEl.previousSibling!==host)
  host.parentNode.insertBefore(cardEl,host.nextSibling);
 syncCard();
}
function tick(){wrap();ensureCss();ensureCard();reorderList();reorderChips()}
function boot(){
 tick();
 setInterval(tick,800);
 document.addEventListener('visibilitychange',function(){if(!document.hidden)tick()});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
/* ---- ib-theme v35 + thbg1 + ribbon3 (珍珠缎带 by 灯灯, cleaned: thbg1 gate restored, no wall/scrim overrides, no content-visibility off, no transition kill): built-in theme switcher (Settings > Visual) ----
   Theme = base layer only. Priority, highest first:
     her own background (per-TA / chatBg / siteBg / skin bgimg) >
     custom bubble scheme / Bubble Lab (all !important) >
     theme (no !important on bubbles) >
     Dear My Poison pink layer (suppressed while a theme is on;
     skin data untouched, returns when theme = default).
   thbg1: v35 put the felt texture on #conv::before with
   background-size:7px/11px — her per-TA background only overrides
   background-image (!important), so the 7px size applied to HER image
   layer and shrank it to an invisible tile. Texture+fog now live on
   ::after, and syncBg() adds body.ib-theme-hasbg whenever she has her
   own background set, which gates off the theme backdrop entirely
   (theme keeps bubbles/deco/thinking/input only).
   Adding a theme later = add one THEMES entry (palette + motif);
   CSS is generated from the entry, the picker renders from the registry.
   Choice persists in localStorage ib_theme_prefs (per device, like the
   dashboard/font/thread-equal prefs). Switching only flips
   body[data-ib-theme]; no data is touched, default fully restores. */
(function(){
var KEY='ib_theme_prefs';
function caneSvg(){
 return '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">'
 +'<path d="M30 4a9 9 0 0 1 9 9v3h-7v-3a2 2 0 0 0-4 0v24a4 4 0 0 1-8 0V20h7v17a1 1 0 0 0 2 0V13a1 1 0 0 1 1-1z" fill="#FFF7EC" stroke="#B03A2E" stroke-width="1.6"/>'
 +'<path d="M20.6 24l6.8-3.4v5L20.6 29zM20.6 34l6.8-3.4v5L20.6 39zM28.4 6.2l6.8 3.2-1.8 4.4-6.6-3.4zM36.4 13.4l2.6 1.2v3.6l-3.4-1.6z" fill="#C0392B"/></svg>';
}
function sockSvg(){
 return '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">'
 +'<path d="M16 4h16v18l9 8a7 7 0 0 1-4.6 12.4L24 40a10 10 0 0 1-8-9.8z" fill="#FFF7EC" stroke="#B03A2E" stroke-width="1.6"/>'
 +'<path d="M16 10h16v5H16zM16 20h16v5H16zM33.4 35.6a7 7 0 0 1-4.8 6.2l-3.4-.9 4.6-8.2z" fill="#C0392B"/>'
 +'<path d="M16 4h16v3H16z" fill="#2E5E43"/></svg>';
}
function watchSvg(){
 return '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">'
 +'<circle cx="24" cy="7" r="4" fill="none" stroke="#8A6D3B" stroke-width="2"/>'
 +'<rect x="21" y="10" width="6" height="4" rx="1.5" fill="#C9A86A"/>'
 +'<circle cx="24" cy="29" r="15" fill="#FBF7EE" stroke="#8A6D3B" stroke-width="2.4"/>'
 +'<circle cx="24" cy="29" r="11.5" fill="none" stroke="#5E7AA0" stroke-width="1" stroke-dasharray="2 3"/>'
 +'<path d="M24 29V20M24 29l6 3.5" stroke="#33507A" stroke-width="2.2" stroke-linecap="round"/>'
 +'<circle cx="24" cy="29" r="1.8" fill="#33507A"/></svg>';
}
function tagSvg(){
 return '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">'
 +'<path d="M8 6h22l12 12-20 20L8 24z" fill="#FBF7EE" stroke="#5E7AA0" stroke-width="1.8"/>'
 +'<circle cx="15" cy="13" r="3" fill="none" stroke="#8A6D3B" stroke-width="1.8"/>'
 +'<path d="M15 24c4-5 9-5 13 0M15 30c4-4 8-4 12 0" fill="none" stroke="#5E7AA0" stroke-width="1.6" stroke-linecap="round"/></svg>';
}
/* Pearl Ribbon: self-contained fabric, lace and jewellery SVGs. */
function pearlBow(dark){
 var p=dark?'#D2A2B3':'#C78EAA',edge=dark?'#A7788D':'#A46B86',shine=dark?'#F1D7DE':'#FFF4F6';
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 48"><defs><linearGradient id="rb" x2=".25" y2="1"><stop stop-color="'+shine+'"/><stop offset=".43" stop-color="'+p+'"/><stop offset="1" stop-color="'+edge+'"/></linearGradient><radialGradient id="rp" cx=".3" cy=".25" r=".8"><stop stop-color="#fff"/><stop offset=".55" stop-color="#F8EFE8"/><stop offset="1" stop-color="#B9A09B"/></radialGradient></defs><g stroke="'+edge+'" stroke-width="1.25" stroke-linejoin="round"><path fill="url(#rb)" d="M35 20 Q15 0 5 6 Q0 20 7 30 Q20 35 35 24 Q51 36 65 31 Q74 19 66 5 Q53 0 37 20Z"/><path fill="url(#rb)" d="M35 23 Q22 30 18 45 L28 40 L34 45 L40 25 Q44 36 56 43 L52 32 L60 33 Q49 29 40 22Z"/><path fill="none" stroke="'+shine+'" opacity=".8" d="M7 12 Q20 9 32 21 M65 12 Q53 9 41 21 M22 30 L20 39 M43 28 L52 37"/></g><circle cx="36" cy="22" r="6.1" fill="url(#rp)" stroke="#C7AAA5" stroke-width="1"/><g fill="url(#rp)" stroke="#C7AAA5" stroke-width=".6"><circle cx="13" cy="35" r="2.6"/><circle cx="20" cy="37" r="2"/><circle cx="60" cy="35" r="2.6"/></g></svg>';
}
function pearlHeart(){
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><defs><radialGradient id="h"><stop stop-color="#FFF8FA"/><stop offset=".55" stop-color="#E8B9CB"/><stop offset="1" stop-color="#A66F86"/></radialGradient></defs><path d="M24 41C19 36 4 26 4 15C4 4 18 1 24 12C30 1 44 4 44 15C44 26 29 36 24 41Z" fill="url(#h)" stroke="#9F7780" stroke-width="1.5"/><g fill="#FFF8EE" stroke="#BCA3A1" stroke-width=".6"><circle cx="8" cy="12" r="2.5"/><circle cx="13" cy="7" r="2.5"/><circle cx="20" cy="8" r="2.5"/><circle cx="28" cy="8" r="2.5"/><circle cx="35" cy="7" r="2.5"/><circle cx="40" cy="12" r="2.5"/><circle cx="41" cy="19" r="2.5"/><circle cx="37" cy="25" r="2.5"/><circle cx="31" cy="31" r="2.5"/><circle cx="24" cy="37" r="2.5"/><circle cx="17" cy="31" r="2.5"/><circle cx="11" cy="25" r="2.5"/><circle cx="7" cy="19" r="2.5"/></g></svg>';
}
function satinBackdrop(dark){
 var c=dark?['#41313B','#30252E','#563B4B','#C49AAE','#B9A2AC','#F9EEE9']:['#FCF5F5','#EBDCE2','#F4E7EB','#B78FA0','#C7A9B4','#FFFAF4'];
 return '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="960" viewBox="0 0 480 960"><defs><linearGradient id="s" x2="1" y2="1"><stop stop-color="'+c[0]+'"/><stop offset=".48" stop-color="'+c[1]+'"/><stop offset="1" stop-color="'+c[2]+'"/></linearGradient><radialGradient id="q"><stop stop-color="'+c[5]+'" stop-opacity=".35"/><stop offset="1" stop-color="'+c[3]+'" stop-opacity=".11"/></radialGradient><radialGradient id="p" cx=".3" cy=".25" r=".8"><stop stop-color="#FFFDF6"/><stop offset=".55" stop-color="#EDE3DC"/><stop offset="1" stop-color="#A78F99"/></radialGradient><pattern id="quilt" width="104" height="104" patternUnits="userSpaceOnUse"><path d="M52 0 104 52 52 104 0 52Z" fill="url(#q)" stroke="'+c[5]+'" stroke-opacity="'+(dark?'.24':'.53')+'" stroke-width="1.2"/><path d="M52 3 101 52 52 101 3 52Z" fill="none" stroke="'+c[3]+'" stroke-opacity="'+(dark?'.10':'.19')+'" stroke-dasharray="1 3"/><circle cx="52" cy="0" r="3.1" fill="url(#p)" opacity="'+(dark?'.4':'.62')+'"/><circle cx="0" cy="52" r="3.1" fill="url(#p)" opacity=".62"/><circle cx="104" cy="52" r="3.1" fill="url(#p)" opacity=".62"/><circle cx="52" cy="104" r="3.1" fill="url(#p)" opacity=".62"/></pattern><pattern id="lace" width="28" height="34" patternUnits="userSpaceOnUse"><path d="M2 0v34M2 0Q30 17 2 34M8 4Q25 17 8 30M4 10q22 7 0 14" fill="none" stroke="'+c[5]+'" stroke-width="1.6" opacity=".64"/><circle cx="12" cy="17" r="2.2" fill="none" stroke="'+c[5]+'" stroke-width="1"/></pattern><pattern id="thread" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 1h4M1 0v4" stroke="'+c[5]+'" stroke-width=".35" opacity="'+(dark?'.055':'.16')+'"/></pattern></defs><rect width="480" height="960" fill="url(#s)"/><rect width="480" height="960" fill="url(#quilt)"/><rect width="480" height="960" fill="url(#thread)"/><path d="M0 0H24V960H0ZM456 0H480V960H456Z" fill="url(#lace)" opacity=".6"/><path d="M0 50Q90 8 190 0M480 910Q390 952 290 960" fill="none" stroke="'+c[5]+'" opacity=".38" stroke-width="18"/><path d="M0 49Q90 8 190 0M480 910Q390 952 290 960" fill="none" stroke="'+c[3]+'" opacity=".36" stroke-width="2" stroke-dasharray="3 5"/></svg>';
}
function satinTile(dark){
 var color=dark?'#F3D9E2':'#B98B9E';
 return '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12"><path d="M0 2h12M0 8h12M2 0v12M8 0v12" stroke="'+color+'" stroke-width=".6" opacity=".12"/><path d="M0 0l12 12M-6 6l12 12M6 -6l12 12" stroke="#fff" stroke-width=".45" opacity=".12"/></svg>';
}
function ribbonTail(fill,stroke,right){
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 20"><g '+(right?'transform="translate(16 0) scale(-1 1)"':'')+'><path d="M15 1 Q10 10 1 17 Q8 19 15 15Z" fill="'+fill+'" stroke="'+stroke+'" stroke-width="1.1" stroke-linejoin="round"/><path d="M15 2V14" stroke="'+fill+'" stroke-width="2"/></g></svg>';
}

var THEMES={
 'default':{name:'默认',sub:'现在的样子 · 美化包与装扮照旧',sw:['#F2F7FD','#A94D71','#5E84AC']},
 candy:{name:'拐棍糖圣诞',sub:'毛毡底 · 撕边纸气泡 · 拐棍糖思考',sw:['#F6EFE3','#C0392B','#2E5E43'],
  think:caneSvg,deco:function(){return sockSvg()+caneSvg()},
  radius:'23px 15px 26px 14px/15px 25px 14px 24px',radiusU:'15px 25px 14px 24px/24px 14px 25px 15px',
  light:{bg:'linear-gradient(180deg,#F7F0E1,#F1E6D2 55%,#EBDCC3)',acc:'#B03A2E',accRgb:'176,58,46',
   sheet:'#FBF5E9',card:'rgba(255,250,240,.82)',tx:'#3B2A22',tx2:'#7A5C4C',line:'rgba(176,58,46,.35)',
   bubAi:'#FFF9EF',bubAiTx:'#3B2A22',bubUser:'#B03A2E',bubUserTx:'#FFF7EC',bubBorder:'rgba(122,92,76,.45)',
   fog:'rgba(247,240,225,.72)',input:'rgba(255,250,240,.92)',tex:'rgba(122,92,76,.10)',tex2:'rgba(176,58,46,.07)'},
  dark:{bg:'linear-gradient(180deg,#1E2B23,#18241C 55%,#121D16)',acc:'#E08A7B',accRgb:'224,138,123',
   sheet:'#223128',card:'rgba(34,49,40,.85)',tx:'#F3E9D7',tx2:'#C4AE97',line:'rgba(224,138,123,.35)',
   bubAi:'#2A3D30',bubAiTx:'#F3E9D7',bubUser:'#8E2F24',bubUserTx:'#FFF1E4',bubBorder:'rgba(196,174,151,.4)',
   fog:'rgba(24,36,28,.72)',input:'rgba(34,49,40,.92)',tex:'rgba(243,233,215,.06)',tex2:'rgba(224,138,123,.06)'}},
 mist:{name:'雾蓝手账',sub:'雾蓝米白 · 撕边纸 · 吊牌与怀表',sw:['#EEF2F7','#33507A','#C9A86A'],
  think:watchSvg,deco:function(){return tagSvg()+watchSvg()},
  radius:'20px 13px 23px 12px/13px 22px 12px 21px',radiusU:'13px 22px 12px 21px/21px 12px 22px 13px',
  light:{bg:'linear-gradient(180deg,#EEF2F7,#E4EBF3 55%,#D9E3EE)',acc:'#33507A',accRgb:'51,80,122',
   sheet:'#FBF7EE',card:'rgba(251,247,238,.85)',tx:'#2C3E55',tx2:'#5E7AA0',line:'rgba(94,122,160,.4)',
   bubAi:'#FBF7EE',bubAiTx:'#2C3E55',bubUser:'#33507A',bubUserTx:'#F4F8FD',bubBorder:'rgba(94,122,160,.5)',
   fog:'rgba(238,242,247,.72)',input:'rgba(251,247,238,.94)',tex:'rgba(94,122,160,.09)',tex2:'rgba(201,168,106,.10)'},
  dark:{bg:'linear-gradient(180deg,#16283F,#122136 55%,#0E1B2C)',acc:'#A9C0DC',accRgb:'169,192,220',
   sheet:'#1B2E47',card:'rgba(27,46,71,.85)',tx:'#E4ECF6',tx2:'#A9C0DC',line:'rgba(169,192,220,.35)',
   bubAi:'#22385A',bubAiTx:'#E4ECF6',bubUser:'#E9DFC9',bubUserTx:'#2C3E55',bubBorder:'rgba(169,192,220,.45)',
   fog:'rgba(18,33,54,.72)',input:'rgba(27,46,71,.94)',tex:'rgba(228,236,246,.05)',tex2:'rgba(201,168,106,.07)'}}
 ,ribbon:{name:'珍珠缎带',sub:'灰玫瑰 · 缎面菱格 · 蕾丝与珍珠',sw:['#F6ECEE','#976478','#D5B5A6'],
  think:pearlHeart,tail:true,deco:function(){return pearlBow(false)+pearlHeart()},
  radius:'17px 21px 20px 9px',radiusU:'21px 17px 9px 20px',
  light:{bg:svgUri(satinBackdrop(false)),acc:'#936276',accRgb:'147,98,118',
   sheet:'#FCF5F4',card:'rgba(253,246,246,.88)',tx:'#44323C',tx2:'#76545F',line:'rgba(151,100,120,.42)',
   bubAi:'#FCF7F5',bubAiTx:'#44323C',bubUser:'#89596D',bubUserTx:'#FFF9F6',bubBorder:'rgba(148,107,120,.53)',
   fog:'rgba(248,236,240,.67)',input:'rgba(253,246,246,.96)',tex:'rgba(151,100,120,.10)',tex2:'rgba(213,181,166,.12)'},
  dark:{bg:svgUri(satinBackdrop(true)),acc:'#D9A9BE',accRgb:'217,169,190',
   sheet:'#392B35',card:'rgba(57,43,53,.88)',tx:'#F6EAF0',tx2:'#D4B8C6',line:'rgba(214,164,188,.43)',
   bubAi:'#493541',bubAiTx:'#F9EEF4',bubUser:'#80566B',bubUserTx:'#FFF3F6',bubBorder:'rgba(214,164,188,.53)',
   fog:'rgba(48,37,46,.74)',input:'rgba(57,43,53,.95)',tex:'rgba(214,164,188,.07)',tex2:'rgba(213,181,166,.09)'}}
};
var prefs={theme:'default'};
try{var p0=JSON.parse(localStorage.getItem(KEY)||'{}');if(p0&&THEMES[p0.theme])prefs.theme=p0.theme}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(prefs))}catch(e){}}
function svgUri(svg){return 'url("data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)+'")'}
/* felt2: plush, not wood. felt1's anisotropic long-fibre layer
   (baseFrequency '0.012 0.32') read as wood grain on cream — removed.
   Now strictly isotropic: large soft light/shadow clouds (low freq)
   + fine grain (high freq), all low alpha, matte absorbent surface.
   soft<1 for bubbles/input so text stays readable. Static data-URI
   tiles, painted once — no animation, no repaint flicker. */
function feltUri(rgb,alpha,freq,seed){
 var svg='<svg xmlns="http://www.w3.org/2000/svg" width="180" height="180">'
 +'<filter id="f"><feTurbulence type="fractalNoise" baseFrequency="'+freq+'" numOctaves="2" seed="'+seed+'" stitchTiles="stitch"/>'
 +'<feColorMatrix type="matrix" values="0 0 0 0 '+rgb[0]+' 0 0 0 0 '+rgb[1]+' 0 0 0 0 '+rgb[2]+' 0 0 0 '+alpha+' 0"/></filter>'
 +'<rect width="180" height="180" filter="url(#f)"/></svg>';
 return svgUri(svg);
}
function feltLayers(dark,soft){
 soft=soft||1;
 var sh=dark?[0.95,0.90,0.80]:[0.42,0.30,0.22];
 var hi=dark?[1,1,1]:[1,0.99,0.96];
 function a(x){return Math.round(x*soft*1000)/1000}
 return feltUri(sh,a(dark?0.07:0.10),'0.011',11)
  +','+feltUri(hi,a(dark?0.06:0.12),'0.014',3)
  +','+feltUri(sh,a(dark?0.05:0.07),'0.9',7)
  +','+feltUri(hi,a(dark?0.04:0.06),'0.65',19);
}
function variantCss(id,t,mode){
 var v=t[mode],dark=mode==='dark';
 var B='body[data-ib-theme="'+id+'"]'+(dark?'.theme-infernal':':not(.theme-infernal)');
 var s='';
 var NB='body[data-ib-theme="'+id+'"]:not(.ib-theme-hasbg)'+(dark?'.theme-infernal':':not(.theme-infernal)');
 s+=B+'{--acc:'+v.acc+';--acc-rgb:'+v.accRgb+';--tx:'+v.tx+';--tx2:'+v.tx2
  +';--sheetSolid:'+v.sheet+';--card:'+v.card+';--topFog:'+v.fog+';--topFogS:'+v.sheet+';--cvFog:'+v.fog
  +';--o2tx:'+v.tx+';--o2tx2:'+v.tx2+';--o2line:'+v.line+';--o2acc:'+v.acc+'}';
 /* theme backdrop only when she has NO background of her own (thbg1).
    Never touch #conv::before sizing: her background-image (!important)
    would inherit our background-size and shrink to a 7px tile. */
 s+=NB+'{--bgimg:'+v.bg+'!important}';
 s+=NB+' #conv::after,'+NB+' #cv-fogbg::after{background-image:'
  +'var(--ib-felt-'+(dark?'d':'l')+'),linear-gradient(180deg,transparent,'+v.fog+')'
  +';background-size:260px 260px,220px 220px,180px 180px,160px 160px,cover}';
 /* torn-paper bubbles: irregular radius + stitch dashed inner line.
    No !important: custom scheme / lab rules (all !important) override. */
 s+=B+' #cv-msgs .m:not(.user):not(.bs-msg),'+B+' #cv-msgs .m.bs-msg:not(.user) .bs-seg{'
  +'background-image:var(--ib-felt-b'+(dark?'d':'l')+');background-color:'+v.bubAi+';color:'+v.bubAiTx+';--tx:'+v.bubAiTx+';--tx2:'+v.tx2
  +';border:1px solid '+v.bubBorder+';border-radius:'+t.radius
  +';box-shadow:0 1px 0 '+v.bubBorder+',0 5px 14px rgba(40,30,20,.20),inset 0 1px 0 rgba(255,255,255,.55),inset 0 0 0 3px '+v.bubAi+',inset 0 0 0 4px '+v.line+';text-shadow:none}';
 s+=B+' #cv-msgs .m.user:not(.bs-msg),'+B+' #cv-msgs .m.user.bs-msg .bs-seg{'
  +'background-image:var(--ib-felt-b'+(dark?'l':'d')+');background-color:'+v.bubUser+';color:'+v.bubUserTx+';--tx:'+v.bubUserTx+';--tx2:'+v.bubUserTx
  +';border:1px solid '+v.bubBorder+';border-radius:'+t.radiusU
  +';box-shadow:0 1px 0 '+v.bubBorder+',0 5px 14px rgba(40,30,20,.24),inset 0 1px 0 rgba(255,255,255,.35),inset 0 0 0 3px '+v.bubUser+',inset 0 0 0 4px rgba(255,255,255,.30);text-shadow:none}';
 /* thinking indicator: motif replaces the ▸ glyph, sways while live */
 s+=B+' .think-t::before{content:"";width:17px;height:17px;flex:none;background:'+svgUri(t.think())+' center/contain no-repeat;transform:none}';
 s+=B+' .think.open .think-t::before{transform:rotate(14deg)}';
 s+=B+' .think.tk-live .think-t::before{animation:ibThemeSway 1.6s ease-in-out infinite;transform-origin:50% 15%}';
 s+=B+' .think-t .think-label{color:'+v.tx2+'}';
 s+=B+' .think-b{border-left:2px dashed '+v.line+';color:'+v.tx+'}';
 /* input + glass zones follow the palette */
 s+=B+' .cv-input{background-image:var(--ib-felt-b'+(dark?'d':'l')+');background-color:'+v.input+';border:1px dashed '+v.line+';border-radius:24px 20px 24px 20px/20px 24px 20px 24px}';
 s+=B+' .cv-input textarea{color:'+v.tx+'}';
 s+=B+' .set-card,'+B+' .card{background:'+v.card+';border:1px dashed '+v.line+'}';
 s+=B+' .sc-t{color:'+v.acc+'}';
 s+=B+' .dock-i.on,'+B+' .tab.on,'+B+' .chip.on{color:'+v.acc+'}';
 s+=B+' ::selection{background:rgba('+v.accRgb+',.3)}';
 return s;
}
function ribbonCss(){
 var out='';
 ['light','dark'].forEach(function(mode){
  var d=mode==='dark',v=THEMES.ribbon[mode],B='body[data-ib-theme="ribbon"]'+(d?'.theme-infernal':':not(.theme-infernal)');
  var NB=B+':not(.ib-theme-hasbg)',CB='html '+B+':not(.ib-theme-hascustombubble)';
  var tile=svgUri(satinTile(d)),stroke=d?'#AF8296':'#C7A3B1';
  out+=B+'{--ib-satin:'+tile+';--glass:'+v.card+';--panel:'+v.card+';--glass-line:'+v.line+';--panel-line:'+v.line+';--line:'+v.line+';--soft:'+ (d?'rgba(102,72,89,.24)':'rgba(224,190,204,.25)')+';--tx3:'+ (d?'#BFA0B2':'#987583')+';--gold:'+(d?'#D6B8AA':'#AA837E')+'}';
  out+=NB+' #conv::after,'+NB+' #cv-fogbg::after{background-image:linear-gradient(180deg,transparent,'+v.fog+');background-size:cover}';
  // ribbon3 anti-flicker: base colour matches theme (no blue-grey flash
  // while #conv slides in), wall layers pinned to 100lvh so keyboard
  // resize does not recompute cover / repaint the full-screen image.
  out+=B+'{background-color:'+v.sheet+'}'+B+' #conv{background-color:'+v.sheet+'}';
  out+=B+' #conv::before,'+B+' #conv::after{height:100lvh;bottom:auto}';
  out+=B+' .set-card,'+B+' .card{background-image:var(--ib-satin);background-size:12px 12px;border:1px solid '+v.line+';box-shadow:inset 0 0 0 3px '+(d?'rgba(255,235,242,.035)':'rgba(255,255,255,.66)')+',0 2px 8px '+(d?'rgba(12,4,14,.19)':'rgba(126,83,105,.10)')+'}';
  out+=B+' .cv-input{background-image:var(--ib-satin);background-size:12px 12px;border:1px solid '+v.line+';border-radius:22px;box-shadow:inset 0 0 0 3px '+(d?'rgba(245,221,233,.05)':'rgba(255,255,255,.6)')+'}';
  ['ai','user'].forEach(function(side){
   var u=side==='user',fill=u?v.bubUser:v.bubAi,edge=u?(d?'#B48699':'#794A60'):stroke;
   var base=CB+' #cv-msgs .m'+(u?'.user':':not(.user)');
   var q=base+':not(.bs-msg)',r=base+'.bs-msg .bs-seg';
   // Preserve normal message/segment sizing, but let tiny ornaments sit outside.
   out+=q+','+r+'{position:relative;overflow:visible;padding:5px 10px 6px!important;line-height:1.42!important;min-width:0!important;width:auto;background-image:linear-gradient(135deg,rgba(255,255,255,.12),transparent 45%,rgba(255,255,255,.06))!important;border:1px solid '+edge+'!important;box-shadow:inset 0 0 0 2px '+fill+',inset 0 0 0 3px '+(u?'rgba(255,245,249,.36)':v.line)+'}';
   // Single outside tail per message; segmented messages use their last segment.
   if(u){
    var U=CB+' #cv-msgs .m.user',tone=d?'#FFF3F6':v.bubUserTx;
    out+=U+','+U+' .m-text,'+U+' .bs-seg{color:'+tone+'!important;--tx:'+tone+'!important;--tx2:'+tone+'!important;--tx3:'+tone+'!important;text-shadow:none!important}';
    out+=U+'.bs-msg .m-text{align-items:flex-end;gap:7px}';
   }
   var tail=q+'::after,'+r+':last-child::after';
   out+=tail+'{content:"";position:absolute;bottom:0px;'+(u?'right:-8px':'left:-8px')+';width:11px;height:13px;background:'+svgUri(ribbonTail(fill,edge,u))+' center/contain no-repeat!important;content:""!important;pointer-events:none;z-index:1;transform:none;border:0}';
   // One satin bow with pearl center and loose pearls; first segment only.
   out+=q+'::before,'+r+':first-child::before{content:"";position:absolute;top:-10px;'+(u?'left:7px':'right:7px')+';width:31px;height:21px;background:'+svgUri(pearlBow(d))+' center/contain no-repeat!important;content:""!important;pointer-events:none;z-index:2;transform:none;border:0}';
  });
  out+=B+' .cv-input textarea::placeholder{color:'+v.tx2+';opacity:.82}';
  out+=B+' .think-b{border-left:2px dotted '+v.line+'}';
 });
 out+='#ib-theme-set .th-row .th-opt{flex:1 1 calc(50% - 4px);min-width:0}';
 out+='body[data-ib-theme="ribbon"] #ib-theme-deco{filter:none}body.on-conv[data-ib-theme="ribbon"] #ib-theme-deco{display:flex}body[data-ib-theme="ribbon"] #ib-theme-deco svg{width:28px;height:28px}body[data-ib-theme="ribbon"] #ib-theme-deco{right:16px;bottom:calc(158px + var(--sab,0px));opacity:.78}';
 out+='@media(prefers-reduced-motion:reduce){body[data-ib-theme="ribbon"] .think.tk-live .think-t::before{animation:none}}';
 return out;
}
function ribbonPearls(d){
 var stroke=d?'#BA96A8':'#C2A3AD';
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 14"><defs><radialGradient id="j" cx=".25" cy=".2" r=".8"><stop stop-color="#FFFFFF"/><stop offset=".55" stop-color="#F8EFEB"/><stop offset="1" stop-color="#C1A2AD"/></radialGradient></defs><g stroke="'+stroke+'" stroke-width=".75" fill="url(#j)"><circle cx="7" cy="7" r="3"/><circle cx="16" cy="6" r="4.6"/><circle cx="26" cy="7" r="3"/></g></svg>';
}
function ribbonLace(d){
 var l=d?'#D9B4C5':'#C898AC';
 return '<svg xmlns="http://www.w3.org/2000/svg" width="21" height="8" viewBox="0 0 21 8"><path d="M0 1H21M0 2Q10.5 13 21 2M3 2Q10.5 9 18 2" fill="none" stroke="'+l+'" stroke-width=".8" opacity=".82"/><circle cx="10.5" cy="3.4" r="1" fill="#FFF7F1" stroke="'+l+'" stroke-width=".45"/></svg>';
}
function ribbonGlobalCss(){
 var s='';
 ['light','dark'].forEach(function(mode){
  var d=mode==='dark',v=THEMES.ribbon[mode],G='html body[data-ib-theme="ribbon"]'+(d?'.theme-infernal':':not(.theme-infernal)');
  var p=d?'#E1BDCE':'#986477',ink=d?'#F5E8F0':'#694455',soft=d?'#523B49':'#F1DCE6',white=d?'rgba(61,45,56,.93)':'rgba(255,249,247,.91)',edge=d?'rgba(218,179,200,.47)':'rgba(169,111,138,.54)',sh=d?'rgba(12,5,11,.34)':'rgba(116,71,94,.18)',shine=d?'rgba(255,223,239,.13)':'rgba(255,255,255,.82)';
  var texture=svgUri(satinTile(d)),lace=svgUri(ribbonLace(d)),pearls=svgUri(ribbonPearls(d));
  var token={acc:v.acc,'acc-rgb':v.accRgb,tx:v.tx,tx2:v.tx2,tx3:d?'#C5A3B5':'#886879',b1:d?'203,156,181':'188,132,158',b2:d?'150,103,130':'140,84,112',b3:d?'225,188,207':'222,169,194',b4:d?'164,115,142':'166,104,137',b5:d?'184,139,165':'198,147,174',b6:d?'122,85,106':'197,141,169',b7:d?'209,167,191':'165,105,134',b8:d?'223,190,206':'230,195,211',gold:d?'#D8BCAF':'#B28B7B',lab:ink,lglow:shine,veil:d?'#3B2C37':'#F6E6EB',chip:white,glass:white,panel:white,soft:d?'rgba(108,77,96,.4)':'rgba(242,220,229,.65)','glass-line':edge,'panel-line':edge,'glass-shadow':'0 6px 16px '+sh,card:white,line:edge,sheet:white,sheetSolid:v.sheet,think:v.tx2,'think-line':edge,topFog:white,topFogS:v.sheet,cvFog:white,o2tx:v.tx,o2tx2:v.tx2,o2acc:v.acc,o2line:edge};
  s+=G+'{'+Object.keys(token).map(function(k){return '--'+k+':'+token[k]+'!important'}).join(';')+'}';
  function sel(q){return q.split(',').map(function(x){return G+' '+x.trim()}).join(',')}
  function rule(q,decl){s+=sel(q)+'{'+decl+'}'}
  // ribbon3: no wall overrides. Native body::before is already fixed
  // 100lvh; forcing filter/transform/size on every wall layer made
  // enter-chat / keyboard / page-switch repaint full-screen layers.
  var satin='background-color:'+white+'!important;background-image:'+texture+',linear-gradient(150deg,'+shine+',transparent 65%)!important;background-size:12px 12px,100% 100%!important;background-repeat:repeat,no-repeat!important;border-color:'+edge+'!important;box-shadow:0 2px 8px '+sh+',inset 0 0 0 2px '+shine+'!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important';
  rule('#topbar.glass,#dock.glass,.cv-head.glass,.cv-input.glass,.sub-head.glass,.sub-foot.glass,#gl-selbar.glass,#cv-selbar.glass,#kao-panel.glass,.ma-head,.ca-head,.brv-top-m,#mini-pw.glass',satin+';color:'+ink+'!important');
  rule('#drawer,.sheet:not(#ib-gz0),#dlg:not(#ib-gz0),.cvd-panel,.bsd-panel,.tp-panel',satin+';color:'+v.tx+'!important');
  // Panels have an embroidered bottom edge. Keep their measured geometry and in-app hit targets intact.
  rule('.card,.set-card,#sec-profile-cal .wgt,#page-profile .wgt',satin+';background-image:'+lace+','+texture+',linear-gradient(150deg,'+shine+',transparent 70%)!important;background-size:21px 8px,12px 12px,100% 100%!important;background-position:left bottom,left top,center!important;background-repeat:repeat-x,repeat,no-repeat!important;border-style:solid!important;');
  rule('#sec-profile-cal .wgt::before','content:""!important;position:absolute!important;inset:auto 5px 1px 5px!important;width:auto!important;height:7px!important;background:'+lace+' left bottom/21px 8px repeat-x!important;opacity:.8!important;pointer-events:none!important;z-index:1!important');
  rule('#sec-profile-cal .wgt::after','content:""!important;position:absolute!important;left:auto!important;top:auto!important;right:8px!important;bottom:5px!important;width:23px!important;height:9px!important;background:'+pearls+' center/contain no-repeat!important;border-radius:0!important;pointer-events:none!important;z-index:1!important;opacity:.86!important');
  rule('.sb-app .sb-ic:not(.sk-img):not([style*="background-image"]):not([style*="background:"])','background-color:'+soft+'!important;background-image:'+texture+',linear-gradient(150deg,'+shine+','+soft+')!important;background-size:12px 12px,100% 100%!important;border:1px solid '+edge+'!important;box-shadow:0 4px 12px '+sh+',inset 0 0 0 2px '+shine+'!important');
  rule('.sb-app .sb-ic:not(.sk-img):not([style*="background-image"]):not([style*="background:"])::after','content:""!important;position:absolute;right:3px;bottom:3px;width:16px;height:7px;background:'+pearls+' center/contain no-repeat!important;pointer-events:none;z-index:1;opacity:.92');
  rule('.sb-app .sb-ic:not(.sk-img) svg','stroke:'+p+'!important;color:'+p+'!important;');
  rule('.sb-t,.sbh-date,.dock-i,.dock-i span,.dw-en,.dw-cn,.tab,.chip,.icon-btn,#tb-title,.cv-name,.sc-t','color:'+ink+'!important;text-shadow:none!important');
  rule('#dock .dock-i,#dock .dock-i span','color:'+ink+'!important;text-shadow:none!important');
  rule('#dock .dock-i.on,#dock .dock-i.on span,.tab.on,.chip.on,.dw-item.active .dw-en,.sc-t','color:'+p+'!important');
  rule('#dock .dock-i svg,.tab svg,.icon-btn svg','stroke:currentColor!important;');
  rule('#drawer .dw-med','background:'+soft+'!important;border-color:'+edge+'!important;color:'+p+'!important;box-shadow:inset 0 0 0 1px '+shine+'!important');
  rule('#drawer .dw-item.active','background:'+soft+'!important;box-shadow:0 3px 10px '+sh+'!important');
  rule('#drawer .dw-item::before','background:'+p+'!important');
  // Keep photographs themselves untouched. Only the avatar frame and heartbeat accents are themed.
  rule('.duo-beat,.duo-sweep','stroke:'+p+'!important');
  rule('.duo-ava,.sbh-duo .duo-ava','border-color:'+edge+'!important;box-shadow:0 0 0 2px '+shine+',0 3px 10px '+sh+'!important');
  rule('.sb-hero .tp-time>span:not(.tp-sh),.sb-hero .tp-time>i','background:linear-gradient(180deg,'+(d?'#F4DCE7,#CA9DB8':'#A96E89,#C999AE')+')!important;background-clip:text!important;-webkit-background-clip:text!important;-webkit-text-fill-color:transparent!important;color:'+p+'!important');
  rule('.sb-hero .tp-time .tp-sh span,.sb-hero .tp-time .tp-sh i','text-shadow:1px 2px 4px '+sh+'!important;color:'+p+'!important');
  rule('#dk-dots2','background:'+white+'!important;border-color:'+edge+'!important');
  rule('#dk-dots2 i,#dk-dots2 span','background-color:'+p+'!important');
  rule('input[type=range]::-webkit-slider-runnable-track','background:'+soft+'!important');
  rule('input[type=range]::-webkit-slider-thumb','border-color:'+edge+'!important;box-shadow:0 2px 6px '+sh+'!important');
  rule('input[type=checkbox],input[type=radio],progress','accent-color:'+p+'!important');
  rule('.sw2.on,.seg3 button.on,.btn.on','background-color:'+p+'!important;border-color:'+edge+'!important');
  rule('.pw-bar,.dsh-tag,.notes-wgt .nw-note,.cal-line','border-color:'+edge+'!important');
  rule('#theme-drop,#chat-side-btn,#blog-side-btn,.theme-drop,.pw-btn,.pw-btn.pw-big','color:'+p+'!important;border-color:'+edge+'!important;background-color:'+soft+'!important');
  rule('#theme-drop svg.ib-T3,#chat-side-btn svg,#blog-side-btn svg,.pw-btn svg','color:'+p+'!important;stroke:currentColor!important;filter:none!important');
  rule('.pw-bar','background:'+soft+'!important');
  rule('.pw-bar i','background:linear-gradient(180deg,'+shine+','+p+')!important;box-shadow:0 0 5px '+sh+'!important');
  rule('.pw-bar i::after','background:radial-gradient(circle at 28% 24%,#fff,#f6e8eb 52%,#caacba)!important;border-color:'+edge+'!important;box-shadow:0 1px 3px '+sh+'!important');
  rule('.pw-vinyl','background-color:'+(d?'#6A4058':'#80546B')+'!important');
  rule('::-webkit-scrollbar-thumb','background:'+p+'!important');
  // The quota indicators had hardcoded blue. Preserve warning red/orange status classes.
  rule('#ib-dash-wgt,#ib-dash-float,#ib-dash-panel','background:'+white+'!important;background-image:'+texture+'!important;border-color:'+edge+'!important;color:'+ink+'!important;box-shadow:0 5px 20px '+sh+'!important');
  rule('#ib-dash-wgt:not(.low):not(.h5full) .dsh-ring-fg,#ib-dash-float:not(.low):not(.h5full) .dsh-ring-fg','stroke:'+p+'!important');
  rule('#ib-dash-wgt .dsh-ring-bg,#ib-dash-float .dsh-ring-bg','stroke:'+soft+'!important');
  rule('#ib-dash-wgt:not(.h5full) .dsh-ring-num,#ib-dash-float:not(.h5full) .dsh-ring-num,#ib-dash-wgt .dsh-big,#ib-dash-wgt .dsh-tag,#ib-dash-wgt .dsh-min','color:'+ink+'!important;border-color:'+edge+'!important');
  rule('#ib-bl-ov,#ib-sx-ov','background:linear-gradient(160deg,'+v.sheet+','+soft+')!important;color:'+v.tx+'!important');
  rule('#ib-bl-ov .blx-hd,#ib-sx-ov .blx-hd,.blx-tabs',satin);
 });
 s+='html:has(>body[data-ib-theme="ribbon"]){background:#F6E9EE}html:has(>body[data-ib-theme="ribbon"].theme-infernal){background:#352833}';
 return s;
}
function ribbonChatSafeCss(){
 var s='';
 ['light','dark'].forEach(function(mode){
  var d=mode==='dark',v=THEMES.ribbon[mode],G='html body[data-ib-theme="ribbon"]'+(d?'.theme-infernal':':not(.theme-infernal)');
  var c=d?'#F5E7EF':'#49333F',muted=d?'#D3B1C4':'#8E667C',surface=d?'#392B35':'#FFF8F7';
  function rule(q,x){s+=q.split(',').map(function(k){return G+' '+k.trim()}).join(',')+'{'+x+'}'}
  // ribbon3: conv wall layers untouched here; height stabilised in ribbonCss.
  // The native input had a special no-backdrop rule for a reason. Use a solid surface,
  // never a translucent compositor above the textarea or native send/mic buttons.
  rule('#conv .cv-input.glass','background:'+surface+'!important;background-image:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;isolation:isolate;transform:none!important;transition:none!important;filter:none!important');
  rule('#conv .cv-input.glass::before,#conv .cv-input.glass::after','content:none!important;display:none!important;background:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;filter:none!important;pointer-events:none!important');
  rule('#conv .cv-head.glass,#conv #cv-selbar.glass','background-color:'+surface+'!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;filter:none!important');
  rule('#conv .cv-head.glass::before,#conv #cv-selbar.glass::before','content:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important');
  rule('#conv .cv-input #cv-ta,#conv .cv-input textarea,#conv .cv-input textarea.sec-ta,#conv .cv-input [contenteditable="true"]','position:relative;z-index:1;color:'+c+'!important;-webkit-text-fill-color:'+c+'!important;caret-color:'+c+'!important;background:transparent!important;border-color:transparent!important;opacity:1!important;visibility:visible!important;filter:none!important;text-shadow:none!important');
  rule('#conv .cv-input #cv-ta::placeholder,#conv .cv-input textarea::placeholder','color:'+muted+'!important;-webkit-text-fill-color:'+muted+'!important;opacity:1!important');
  rule('#conv .cv-input #cv-plus,#conv .cv-input #cv-kao,#conv .cv-input #cv-mic:not(.rec),#conv .cv-input #cv-send:not(.stop),#conv .cv-input .sec-ic:not(.on)','position:relative;z-index:1;color:'+muted+'!important;visibility:visible!important;opacity:1!important;filter:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important');
  rule('#conv .cv-input #cv-plus svg,#conv .cv-input #cv-kao svg,#conv .cv-input #cv-mic:not(.rec) svg,#conv .cv-input #cv-send:not(.stop) svg','stroke:currentColor!important;filter:none!important;opacity:1!important');
  // Opaque native themed text bubbles do not need any backdrop layer at all.
  var C=G+':not(.ib-theme-hascustombubble) #cv-msgs ';
  s+=C+'.m:not(.bs-msg),'+C+'.m.bs-msg .bs-seg{-webkit-backdrop-filter:none!important;backdrop-filter:none!important;transform:none!important;filter:none!important}';
  // Some low/mid performance profiles kept visible rows as blank placeholder layers
  // on Android keyboard resize; repaint these native rows normally for this theme.
  // Preserve existing avatar slot and image; don't add avatars where the app chose not to show one.
  rule('#cv-msgs .mrow.hasava .m-avaslot','position:relative;z-index:2;flex-shrink:0;visibility:visible!important;opacity:1!important');
  rule('#cv-msgs .mrow.hasava .m-avaslot .ava,#cv-msgs .mrow.hasava .m-avaslot .m-ava,#cv-msgs .mrow.hasava .m-avaslot img','visibility:visible!important;opacity:1!important;filter:none!important');
  rule('#cv-msgs .mrow-head .mh-ava,#cv-msgs .mrow-head .mh-ava img','visibility:visible!important;opacity:1!important;filter:none!important');
 });
 return s;
}
function themeCss(){
 var s='body[data-ib-theme]{--ib-felt-l:'+feltLayers(false)+';--ib-felt-d:'+feltLayers(true)+';--ib-felt-bl:'+feltLayers(false,0.45)+';--ib-felt-bd:'+feltLayers(true,0.45)+'}'
  +'@keyframes ibThemeSway{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(11deg)}}'
  +'@media(prefers-reduced-motion:reduce){body[data-ib-theme] .think.tk-live .think-t::before{animation:none}}'
  +'#ib-theme-deco{position:fixed;right:8px;bottom:calc(104px + var(--sab,0px));z-index:6;display:none;gap:2px;pointer-events:none;opacity:.92;filter:drop-shadow(0 3px 6px rgba(40,30,20,.25))}'
  +'#ib-theme-deco svg{width:40px;height:40px}'
  +'body.on-conv[data-ib-theme="candy"] #ib-theme-deco,body.on-conv[data-ib-theme="mist"] #ib-theme-deco,body.on-conv[data-ib-theme="ribbon"] #ib-theme-deco{display:flex}'
  /* font atmosphere: latin display accents only, never message text,
     and never over the pixel font when she has it on */
  +'body[data-ib-theme="mist"]:not(.ib-font-pixel) .sc-t,body[data-ib-theme="mist"]:not(.ib-font-pixel) .dw-en{font-family:"Snell Roundhand","Segoe Script","Brush Script MT",cursive;letter-spacing:.02em}'
  +'body[data-ib-theme="candy"]:not(.ib-font-pixel) .sc-t{font-family:Georgia,"Songti SC","STSong",serif;letter-spacing:.04em}'
  /* picker */
  +'#ib-theme-set .th-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:4px}'
  +'#ib-theme-set .th-opt{flex:1 1 30%;min-width:96px;text-align:left;border:1.5px dashed rgba(120,130,150,.5);border-radius:16px 13px 16px 13px/13px 16px 13px 16px;background:rgba(255,255,255,.35);padding:10px 11px;cursor:pointer;color:inherit;font:inherit}'
  +'body.theme-infernal #ib-theme-set .th-opt{background:rgba(255,255,255,.05)}'
  +'#ib-theme-set .th-opt.on{border-style:solid;border-color:var(--acc,#33507A);box-shadow:0 4px 14px rgba(40,50,80,.16)}'
  +'#ib-theme-set .th-sw{display:flex;gap:4px;margin-bottom:7px}'
  +'#ib-theme-set .th-sw i{width:18px;height:18px;border-radius:6px 5px 6px 5px/5px 6px 5px 6px;border:1px solid rgba(90,90,90,.35)}'
  +'#ib-theme-set .th-nm{font-weight:700;font-size:.92rem}'
  +'#ib-theme-set .th-on{float:right;font-size:.72rem;opacity:.75}'
  +'#ib-theme-set .th-sub{font-size:.74rem;opacity:.78;line-height:1.45;margin-top:2px}';
 Object.keys(THEMES).forEach(function(id){
  var t=THEMES[id];if(!t.light)return;
  s+=variantCss(id,t,'light')+variantCss(id,t,'dark');
 });
 if(THEMES.ribbon.tail)s+=ribbonCss(); /* tail switch: bubble tails + pearl bows */
 s+=ribbonGlobalCss()+ribbonChatSafeCss();
 return s;
}
var styleEl=null,decoEl=null,cardEl=null;
function syncBg(){
 /* thbg1: does she have her own background? per-TA (#ib-blpf-bg),
    global site/chat/page bg (#ui-user-bg), or skin-pack bgimg (inline
    --bgimg on body). If yes the theme backdrop steps aside entirely. */
 var has=false;
 try{
  var a=document.getElementById('ib-blpf-bg');
  if(a&&/#conv::before/.test(a.textContent||''))has=true;
  var b=document.getElementById('ui-user-bg');
  if(b&&/(#conv::before|body::before|--bgimg)/.test(b.textContent||''))has=true;
  if(document.body&&document.body.style&&document.body.style.getPropertyValue('--bgimg'))has=true;
 }catch(e){}
 if(document.body){
  // ribbon3: only touch classes on real change; the 2s poll + head
  // observer must not flip layers / repaint when nothing changed.
  if(syncBg._h!==has){syncBg._h=has;document.body.classList.toggle('ib-theme-hasbg',has)}
  var hc=false;
  ['ib-bublab-css','ib-blpf-css'].forEach(function(k){
   var e=document.getElementById(k),c=e&&e.textContent||'';
   if(/(?:\.m(?:[.:\s{]|$)|\.bs-seg(?:[.:\s{]|$))/.test(c))hc=true;
  });
  if(syncBg._c!==hc){syncBg._c=hc;document.body.classList.toggle('ib-theme-hascustombubble',hc)}
 }
 return has;
}
var bgObs=null;
function watchBg(){
 if(bgObs||typeof MutationObserver==='undefined'||!document.head)return;
 var pend=false;
 bgObs=new MutationObserver(function(){
  if(pend)return;pend=true;
  setTimeout(function(){pend=false;syncBg()},60);
 });
 bgObs.observe(document.head,{childList:true,subtree:true,characterData:true});
}
function apply(){
 syncBg();watchBg();
 if(!styleEl){styleEl=document.createElement('style');styleEl.id='ib-theme-css';styleEl.textContent=themeCss()}
 if(!styleEl.parentNode)document.head.appendChild(styleEl);
 if(!decoEl){decoEl=document.createElement('div');decoEl.id='ib-theme-deco';decoEl.setAttribute('aria-hidden','true')}
 if(decoEl.parentNode!==document.body)document.body.appendChild(decoEl);
 var t=THEMES[prefs.theme];
 if(prefs.theme==='default'){document.body.removeAttribute('data-ib-theme');decoEl.innerHTML=''}
 else{document.body.setAttribute('data-ib-theme',prefs.theme);decoEl.innerHTML=t.deco?t.deco():''}
 /* theme supersedes the pink layer visually; DMP check() also gates on
    the pref, this just makes the switch instant both ways */
 if(prefs.theme!=='default')document.body.classList.remove('dmp-global');
 if(window._dmpCheck)try{window._dmpCheck()}catch(e){}
 syncCard();
}
function syncCard(){
 if(!cardEl)return;
 var h='<div class="sc-t">Theme — 内置主题</div><div class="th-row">';
 Object.keys(THEMES).forEach(function(id){
  var t=THEMES[id],on=prefs.theme===id;
  h+='<button type="button" class="th-opt'+(on?' on':'')+'" data-theme-v="'+id+'" aria-pressed="'+on+'">'
   +'<span class="th-sw">'+t.sw.map(function(c){return '<i style="background:'+c+'"></i>'}).join('')+'</span>'
   +(on?'<span class="th-on">使用中</span>':'')
   +'<div class="th-nm">'+t.name+'</div><div class="th-sub">'+t.sub+'</div></button>';
 });
 h+='</div><p class="hint" style="margin:9px 0 0">点选即时生效、自动记住，不用刷新。主题只是底子：你的自定义气泡、专属装扮和聊天背景优先，不会被盖掉；主题开着时 Dear My Poison 美化包先让位（数据不动），切回「默认」全部恢复原样。明暗按钮照常，明暗各有一套配色。</p>';
 if(cardEl.innerHTML!==h)cardEl.innerHTML=h;
}
function ensureCard(){
 var sec=document.getElementById('sec-visual-main');
 if(!sec)return;
 if(!cardEl){
  cardEl=document.createElement('div');
  cardEl.id='ib-theme-set';cardEl.className='set-card';
  cardEl.addEventListener('click',function(ev){
   var b=ev.target.closest?ev.target.closest('[data-theme-v]'):null;
   if(!b)return;
   var v=b.getAttribute('data-theme-v');
   if(!THEMES[v]||v===prefs.theme)return;
   prefs.theme=v;save();apply();
   try{if(typeof toast==='function')toast('主题：'+THEMES[v].name)}catch(e){}
  });
 }
 if(cardEl.parentNode!==sec){
  var first=sec.querySelector('.set-card');
  if(first)sec.insertBefore(cardEl,first);else sec.appendChild(cardEl);
 }
 syncCard();
}
function boot(){apply();ensureCard();setInterval(function(){ensureCard();syncBg();if(prefs.theme!=='default'&&document.body.getAttribute('data-ib-theme')!==prefs.theme)apply()},2000);
 document.addEventListener('visibilitychange',function(){if(!document.hidden){apply();ensureCard()}})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
window._ibTheme={list:function(){return Object.keys(THEMES)},get:function(){return prefs.theme},
 set:function(v){if(THEMES[v]){prefs.theme=v;save();apply()}}};
})();
/* ---- ib-ph1: fixed input placeholder for the veyan conversation ----
   Her pick, fixed for now: placeholder reads the line below instead of
   the stock one. Dynamic rotation / hidden notes are Veyan's to build
   later (he writes the doc); do not extend this module into rotation.
   Scope: only the veyan TA (model 'veyan' or adapter endpoint), single
   chat, conversation open. Other TAs get the stock placeholder back. */
(function(){
var PH='今天也有话想和你说',orig=null;
function isVeyan(){
 try{
  if(typeof _activeCfg==='undefined'||!_activeCfg||_activeCfg._group)return false;
  var conv=document.getElementById('conv');
  if(!conv||!conv.classList.contains('open'))return false;
  return String(_activeCfg.model||'')==='veyan'||String(_activeCfg.endpoint||'').indexOf('ib.sylviacc.xyz')>=0;
 }catch(e){return false}
}
function sync(){
 try{
  var ta=document.getElementById('cv-ta');if(!ta)return;
  if(orig===null)orig=ta.getAttribute('placeholder')||'';
  var want=isVeyan()?PH:orig;
  if(ta.getAttribute('placeholder')!==want)ta.setAttribute('placeholder',want);
 }catch(e){}
}
function boot(){
 sync();setInterval(sync,800);
 document.addEventListener('visibilitychange',function(){if(!document.hidden)sync()});
 try{
  var conv=document.getElementById('conv');
  if(conv)new MutationObserver(sync).observe(conv,{attributes:true,attributeFilter:['class']});
  var ta=document.getElementById('cv-ta');
  if(ta)new MutationObserver(sync).observe(ta,{attributes:true,attributeFilter:['placeholder']});
 }catch(e){}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
/* ---- ib-dl1: download button for HTML he writes ----
   Upstream only hides a download action inside the expanded op-card
   (.ws-op-acts, create ops only) and the live-preview card bind()
   removes the chevron, so in practice she cannot save the HTML.
   This adds a always-visible button on the live-preview card header
   (source text from card._ibLv: body/txt, or src.get() for edit
   cards) and on html code blocks in message text (pre.md-cb).
   While streaming (card .busy / grow state, or an unclosed html
   code block) the button is disabled. The button lives inside the
   card node; it never moves the card or its iframe (flk1-safe). */
(function(){
var CSS='.ib-dl1-btn{flex:none;display:inline-flex;align-items:center;gap:4px;min-height:34px;padding:5px 12px;border:1px solid var(--line,rgba(120,150,195,.4));border-radius:999px;background:var(--glass,rgba(248,252,255,.6));color:var(--tx2,#456);font:inherit;font-size:.72rem;letter-spacing:.04em;cursor:pointer;-webkit-tap-highlight-color:transparent}'
+'.ib-dl1-btn:active{background:rgba(120,150,195,.16)}'
+'.ib-dl1-btn[disabled]{opacity:.45;cursor:default}'
+'.ib-dl1-btn svg{width:13px;height:13px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}'
+'pre.md-cb.ib-dl1-host{position:relative}'
+'pre.md-cb>.ib-dl1-btn{position:absolute;top:6px;right:6px;z-index:2}';
var ICON='<svg viewBox="0 0 24 24"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg>';
function stamp(){var d=new Date(),p=function(n){return (n<10?'0':'')+n};
 return d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())+'-'+p(d.getHours())+p(d.getMinutes())}
function fname(name,text){
 var base=String(name||'').split(/[\\/]/).pop().trim();
 if(base&&/\.html?$/i.test(base))return base;
 var m=String(text||'').match(/<title[^>]*>([^<]{1,80})<\/title>/i);
 if(m){var t=m[1].replace(/[\\/:*?"<>|\s]+/g,'-').replace(/^-+|-+$/g,'');if(t)return t+'.html'}
 return 'veyan-'+stamp()+'.html'}
function save(text,name){
 var blob=new Blob([String(text)],{type:'text/html;charset=utf-8'});
 var a=document.createElement('a');a.href=URL.createObjectURL(blob);
 a.download=fname(name,text);document.body.appendChild(a);a.click();a.remove();
 setTimeout(function(){try{URL.revokeObjectURL(a.href)}catch(e){}},4000)}
function mkBtn(){var b=document.createElement('button');b.type='button';
 b.className='ib-dl1-btn';b.innerHTML=ICON+'<span>下载 HTML</span>';
 b.setAttribute('aria-label','下载 HTML 文件');return b}
function setState(b,busy){b.disabled=!!busy;
 b.querySelector('span').textContent=busy?'写完可下载':'下载 HTML'}
function cardBusy(card,I){return card.classList.contains('busy')||(I&&I.st==='grow'&&!I.fin)}
function scanCard(card){
 var I=card._ibLv;if(!I||I.kind!=='html')return;
 var b=card.querySelector(':scope>.ib-dl1-btn');
 if(!b){b=mkBtn();b.dataset.dl1='card';
  b.addEventListener('click',function(ev){ev.stopPropagation();ev.preventDefault();
   var cur=card._ibLv;if(!cur||cardBusy(card,cur))return;
   var text=cur.body||cur.txt||'';
   if(text){save(text,cur.name);return}
   if(cur.src&&cur.src.get){b.disabled=true;
    Promise.resolve(cur.src.get()).then(function(g){
     b.disabled=false;
     if(g&&g.txt)save(g.txt,cur.name);
     else if(typeof toast==='function')toast('文件不在 ICode 里，下不了');
    }).catch(function(){b.disabled=false;
     if(typeof toast==='function')toast('下载失败')})}
   else if(typeof toast==='function')toast('还没有可下载的内容')});
  var win=card.querySelector(':scope>.lv-win');
  if(win)card.insertBefore(b,win);else card.appendChild(b)}
 setState(b,cardBusy(card,I))}
function scanPre(pre){
 if(pre.dataset.dl1)return;
 var lang=pre.querySelector('.md-cb-lang');
 var code=pre.querySelector('code');if(!code)return;
 var langTx=lang?lang.textContent.trim().toLowerCase():'';
 var text=code.textContent||'';
 var looksHtml=/^\s*(<!doctype\s+html|<html[\s>])/i.test(text);
 if(langTx!=='html'&&langTx!=='htm'&&!looksHtml){pre.dataset.dl1='skip';return}
 pre.dataset.dl1='pre';pre.classList.add('ib-dl1-host');
 var b=mkBtn();b.dataset.dl1='pre';
 b.addEventListener('click',function(ev){ev.stopPropagation();ev.preventDefault();
  save(code.textContent||'','')});
 pre.appendChild(b);
 setState(b,/<html[\s>]/i.test(text)&&!/<\/html\s*>/i.test(text))}
function scan(){
 try{
  var root=document.getElementById('cv-msgs');if(!root)return;
  root.querySelectorAll('.lv-card').forEach(scanCard);
  root.querySelectorAll('pre.md-cb:not([data-dl1])').forEach(scanPre);
  root.querySelectorAll('pre.md-cb[data-dl1="pre"]>.ib-dl1-btn').forEach(function(b){
   var code=b.parentNode.querySelector('code');if(!code)return;
   var text=code.textContent||'';
   setState(b,/<html[\s>]/i.test(text)&&!/<\/html\s*>/i.test(text))});
 }catch(e){}}
function boot(){
 var st=document.createElement('style');st.id='ib-dl1-css';st.textContent=CSS;
 document.head.appendChild(st);
 scan();setInterval(scan,1000);
 document.addEventListener('visibilitychange',function(){if(!document.hidden)scan()})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
window._ibDl1={scan:scan,fname:fname};
})();
/* ---- ib-full1: fullscreen view for HTML previews ----
   The ICode run sheet (#sheet-icrun) fixes its preview box at 46vh
   with overflow:hidden; pages designed for a full screen (the
   countdown letter) get their bottom cropped and the page itself
   does not scroll. The bubble live-preview card has an upstream
   maximise key but it is a tiny unlabelled icon shown only while
   the preview is open. This adds a labelled 全屏查看 button to the
   run sheet and beside the dl1 download button on live-preview
   cards, opening the same document (existing iframe srcdoc, so the
   injected doc/relative refs are preserved) in a 100dvh overlay
   with the same sandbox. Also raises the sheet preview box. */
(function(){
var CSS='#icr-box{height:56dvh!important;overflow:auto;-webkit-overflow-scrolling:touch}'
+'#ib-full1-ov{position:fixed;inset:0;height:100dvh;z-index:90;display:none;flex-direction:column;background:var(--sheet,#f4f8fd)}'
+'#ib-full1-ov.on{display:flex}'
+'#ib-full1-ov .f1-bar{display:flex;align-items:center;flex:none;height:52px;padding-top:var(--sat,0px);border-bottom:1px solid var(--line,rgba(120,150,195,.35))}'
+'#ib-full1-ov .f1-title{flex:1;min-width:0;padding:0 6px 0 16px;text-align:left;font-size:.86rem;color:var(--tx,#234);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
+'#ib-full1-ov .f1-x{flex:none;width:52px;height:52px;border:0;background:none;color:var(--tx,#234);font-size:26px;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}'
+'#ib-full1-ov iframe{flex:1;min-height:0;width:100%;border:0;background:#fff}'
+'.ib-full1-btn{flex:none;display:inline-flex;align-items:center;gap:4px;min-height:34px;padding:5px 12px;margin-left:6px;border:1px solid var(--line,rgba(120,150,195,.4));border-radius:999px;background:var(--glass,rgba(248,252,255,.6));color:var(--tx2,#456);font:inherit;font-size:.72rem;letter-spacing:.04em;cursor:pointer;-webkit-tap-highlight-color:transparent}'
+'.ib-full1-btn:active{background:rgba(120,150,195,.16)}'
+'.ib-full1-btn[disabled]{opacity:.45;cursor:default}'
+'.ib-full1-btn svg{width:13px;height:13px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}';
var ICON='<svg viewBox="0 0 24 24"><path d="M14 4.5h5.5V10M10 19.5H4.5V14M19.5 4.5 13.6 10.4M4.5 19.5l5.9-5.9"/></svg>';
var ov=null;
function ensureOv(){
 if(ov)return ov;
 ov=document.createElement('div');ov.id='ib-full1-ov';
 ov.innerHTML='<div class="f1-bar"><span class="f1-title"></span><button type="button" class="f1-x" aria-label="关闭全屏">×</button></div>';
 ov.querySelector('.f1-x').addEventListener('click',closeFull);
 document.body.appendChild(ov);return ov}
function openFull(doc,sandbox,title){
 if(!doc){if(typeof toast==='function')toast('还没有可全屏查看的内容');return}
 var o=ensureOv(),old=o.querySelector('iframe');if(old)old.remove();
 o.querySelector('.f1-title').textContent=title||'';
 var fr=document.createElement('iframe');
 fr.setAttribute('sandbox',sandbox||'allow-scripts allow-forms');
 fr.setAttribute('referrerpolicy','no-referrer');
 fr.srcdoc=doc;o.appendChild(fr);o.classList.add('on')}
function closeFull(){if(!ov)return;ov.classList.remove('on');
 var fr=ov.querySelector('iframe');if(fr)fr.remove()}
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeFull()});
function cardBusy(card,I){return card.classList.contains('busy')||(I&&I.st==='grow'&&!I.fin)}
function scanSheet(){
 var again=document.getElementById('icr-again');if(!again)return;
 var row=again.parentNode;if(!row||row.querySelector('.ib-full1-sheet'))return;
 var b=document.createElement('button');b.type='button';
 b.className='btn ib-full1-sheet';b.textContent='全屏查看';b.style.flex='1';
 b.addEventListener('click',function(){
  var fr=document.querySelector('#icr-box iframe');
  var nm=document.getElementById('icr-name');
  openFull(fr?fr.srcdoc:'',fr?fr.getAttribute('sandbox'):'',
   nm?nm.textContent.replace(/^运行\s*·\s*/,''):'')});
 row.insertBefore(b,again)}
function scanCard(card){
 var I=card._ibLv;if(!I||I.kind!=='html')return;
 var b=card.querySelector(':scope>.ib-full1-btn');
 if(!b){b=document.createElement('button');b.type='button';
  b.className='ib-full1-btn';b.innerHTML=ICON+'<span>全屏查看</span>';
  b.setAttribute('aria-label','全屏查看 HTML');
  b.addEventListener('click',function(ev){ev.stopPropagation();ev.preventDefault();
   var cur=card._ibLv;if(!cur||cardBusy(card,cur))return;
   var fr=card.querySelector('.lv-st iframe');
   var title=String(cur.name||'').split(/[\\/]/).pop();
   if(fr&&fr.srcdoc){openFull(fr.srcdoc,fr.getAttribute('sandbox'),title);return}
   var text=cur.body||cur.txt||'';
   if(text){openFull(text,'allow-scripts allow-forms',title);return}
   if(cur.src&&cur.src.get){b.disabled=true;
    Promise.resolve(cur.src.get()).then(function(g){b.disabled=false;
     if(g&&g.txt)openFull(g.txt,'allow-scripts allow-forms',title);
     else if(typeof toast==='function')toast('文件不在 ICode 里，打不开');
    }).catch(function(){b.disabled=false;
     if(typeof toast==='function')toast('打开失败')})}
   else if(typeof toast==='function')toast('还没有可全屏查看的内容')});
  var dl=card.querySelector(':scope>.ib-dl1-btn'),win=card.querySelector(':scope>.lv-win');
  if(dl&&dl.nextSibling)card.insertBefore(b,dl.nextSibling);
  else if(win)card.insertBefore(b,win);else card.appendChild(b)}
 b.disabled=cardBusy(card,I);
 b.querySelector('span').textContent=b.disabled?'写完可全屏':'全屏查看'}
function scan(){try{scanSheet();
 var root=document.getElementById('cv-msgs');if(root)root.querySelectorAll('.lv-card').forEach(scanCard);
}catch(e){}}
function boot(){
 var st=document.createElement('style');st.id='ib-full1-css';st.textContent=CSS;
 document.head.appendChild(st);
 scan();setInterval(scan,1000);
 document.addEventListener('visibilitychange',function(){if(!document.hidden)scan()})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
window._ibFull1={scan:scan,open:openFull,close:closeFull};
})();
</script>"""

# ib-bl-global v2: patch Bubble Lab source for a 全局 adjust mode
BLG_REPL = [('function adjS(){return TG()[ADJ_W]}', "function adjS(){return TG()[ADJ_W==='g'?'u':ADJ_W]}function adjSet(k,v){if(ADJ_W==='g'){TG().u[k]=v;TG().a[k]=v;if(k==='radius'){TG().u.r4=null;TG().a.r4=null}}else{var s=adjS();if(k==='radius'&&s.r4)s.r4=null;s[k]=v}}"), ("if(k==='gap')TG().c.gap=v;else{var s=adjS();if(k==='radius'&&s.r4)s.r4=null;s[k]=v}", "if(k==='gap')TG().c.gap=v;else adjSet(k,v)"), ('onLive:function(h){s[k]=h;adjLive()}', 'onLive:function(h){adjSet(k,h);adjLive()}'), ('onCancel:function(){s[k]=orig;adjLive()}', 'onCancel:function(){adjSet(k,orig);adjLive()}'), ('onPick:function(h){s[k]=h;adjLive();tgSave();adjRedraw()}', 'onPick:function(h){adjSet(k,h);adjLive();tgSave();adjRedraw()}'), ("title:(S==='u'?'我方':'TA')+' · '+d[1]", "title:(S==='g'?'全局':S==='u'?'我方':'TA')+' · '+d[1]"), ("adjS()[x.getAttribute('data-adx')]=''", "adjSet(x.getAttribute('data-adx'),'')"), ('<i\'+(me?\' class="on"\':\'\')+\'>我方</i><i\'+(me?\'\':\' class="on"\')+\'>TA</i></button>', '<i\'+(ADJ_W===\'u\'?\' class="on"\':\'\')+\'>我方</i><i\'+(ADJ_W===\'a\'?\' class="on"\':\'\')+\'>TA</i><i\'+(ADJ_W===\'g\'?\' class="on"\':\'\')+\'>全局</i></button>'), ("if(ii[0])ii[0].classList.toggle('on',ADJ_W==='u');if(ii[1])ii[1].classList.toggle('on',ADJ_W==='a')", "if(ii[0])ii[0].classList.toggle('on',ADJ_W==='u');if(ii[1])ii[1].classList.toggle('on',ADJ_W==='a');if(ii[2])ii[2].classList.toggle('on',ADJ_W==='g')"), ("if(w)w.onclick=function(){ADJ_W=ADJ_W==='u'?'a':'u';adjRedraw()};", "if(w)w.onclick=function(e){var i=e.target&&e.target.closest?e.target.closest('i'):null;var idx=i?Array.prototype.indexOf.call(w.querySelectorAll('i'),i):-1;var prev=ADJ_W;ADJ_W=idx===2?'g':idx===1?'a':'u';if(ADJ_W==='g'&&prev!=='g'){try{localStorage.setItem('ib_blg_snap',JSON.stringify(TG()))}catch(_e){}var f=prev==='a'?'a':'u',t=f==='u'?'a':'u';['bg','bg2','bc','tc','blur','sat','bgo','bga','radius','bw','bo','shadow','maxw','ts','px','py'].forEach(function(k){TG()[t][k]=TG()[f][k]});TG()[t].r4=null;adjLive();tgSave()}adjRedraw()};"), ("function adjWhoL(){var me=ADJ_W==='u';return '现在调'+(me?'我方':' TA ')+'的气泡，点一下换成'+(me?' TA ':'我方')}", "function adjWhoL(){if(ADJ_W==='g')return '全局模式：调整同时应用到我方和 TA';var me=ADJ_W==='u';return '现在调'+(me?'我方':' TA ')+'的气泡，点「全局」可两边一起调'}"), ("{who:ADJ_W==='u'?'我方':'TA'}", "{who:ADJ_W==='g'?'全局（两边）':ADJ_W==='u'?'我方':'TA'}"), ('aria-label="\'+(me?\'我方\':\'TA\')+\' · \'+d[1]+\'"', 'aria-label="\'+(ADJ_W===\'g\'?\'全局\':me?\'我方\':\'TA\')+\' · \'+d[1]+\'"'), ("var h='';/* 手机端 v878", 'var h=\'\';if(ADJ_W===\'g\')h+=\'<div style="font-size:.68rem;line-height:1.5;opacity:.75;margin:0 2px 8px;color:var(--acc,#3f74ad)">全局已开：颜色与拉条的调整会同时应用到我方和 TA（相框与装饰仍各边独立）。点「我方」或「TA」退出全局。</div><div class="blx-sb" style="margin:0 0 8px"><button type="button" data-blgundo="1">恢复到开全局之前</button></div>\';/* 手机端 v878'), ('if(b.dataset.undo){if(r){if(TGS0){r.cfg=JSON.parse(JSON.stringify(TGS0));tgSave(true);edDraw();toast(CP.t_undone)}return}', "if(b.dataset.blgundo){var _sn=null;try{_sn=JSON.parse(localStorage.getItem('ib_blg_snap')||'null')}catch(_e){}if(!_sn){toast('没有开全局之前的存档');return}var _tg=TG();_tg.u=_sn.u;_tg.a=_sn.a;_tg.c=_sn.c;tgSave(true);edDraw();toast('已恢复到开全局之前');return}\n      if(b.dataset.undo){if(r){if(TGS0){r.cfg=JSON.parse(JSON.stringify(TGS0));tgSave(true);edDraw();toast(CP.t_undone)}return}")]
for _old, _new in BLG_REPL:
    if _old in html:
        html = html.replace(_old, _new, 1)
    else:
        print('BLG repl missing:', _old[:60])


# ---- ib-hb-route v34: Presence proactive messages go to the most recently
#      ACTUALLY-chatted topic (not last-opened, not hard-coded main) ----
# Veyan's refinement of option A: target = topic (main included, equal weight)
# with the latest real interaction message; browsing a topic does not count.
# Quiet time = global last interaction across all topics. Incognito and
# quiet topics are excluded as targets. Context/seal/clash follow target.
HB_JS = r"""<script id="ib-hb-route-js">
/* ib-hb-route v34: proactive routing to most-recently-chatted topic */
window._hbRoute=(function(){
 function real(m){return !!(m&&(m.role==='user'||m.role==='assistant')&&!m.proactive&&!m.mark&&!m.callFold&&!m.sys)}
 async function scan(cfg){
  var out={threadId:'',thread:null,seal:Number((cfg&&cfg.sealTimestamp)||0),globalLast:0,msgs:[]};
  try{
   var threads=[];try{threads=(await dbGetAll('chatThreads')).filter(function(t){return t&&t.friendId===cfg.id})}catch(e){}
   var byId={};threads.forEach(function(t){byId[t.id]=t});
   var msgs=[];try{msgs=await dbGetByIndex('chatMessages','byFriend',cfg.id)}catch(e){}
   out.msgs=msgs;
   var best={}; /* threadId('' = main) -> latest real ts */
   msgs.forEach(function(m){
    if(!real(m))return;
    var ts=m.timestamp||0;if(ts>out.globalLast)out.globalLast=ts;
    var tid=m.threadId||'';
    if(tid){var t=byId[tid];if(!t||t.incognito||t.quiet)return}
    if(ts>(best[tid]||0))best[tid]=ts;
   });
   var win='',winTs=-1;
   Object.keys(best).forEach(function(tid){if(best[tid]>winTs){winTs=best[tid];win=tid}});
   out.threadId=win;out.thread=win?(byId[win]||null):null;
   out.seal=out.thread?Number(out.thread.sealTimestamp||0):Number((cfg&&cfg.sealTimestamp)||0);
  }catch(e){}
  return out;
 }
 async function target(cfg){return scan(cfg)}
 async function globalLast(cfg){var s=await scan(cfg);return s.globalLast||0}
 async function hist(cfg,n){
  var s=await scan(cfg);
  var h=s.msgs.filter(function(m){return (m.threadId||'')===s.threadId&&(m.timestamp||0)>s.seal})
   .sort(function(a,b){return (a.timestamp||0)-(b.timestamp||0)}).slice(-(n||8));
  return {hist:h,threadId:s.threadId,seal:s.seal};
 }
 async function clash(cfg,t0){
  try{
   if(typeof _sending!=='undefined'&&_sending)return true;
   var s=await scan(cfg);
   return s.globalLast>t0;
  }catch(e){return false}
 }
 function open(cfg,tid){
  try{return !!(_activeCfg&&_activeCfg.id===cfg.id&&((_activeThread&&_activeThread.id)||'')===(tid||''))}catch(e){return false}
 }
 async function previewLast(fid){
  try{
   var threads=[];try{threads=(await dbGetAll('chatThreads')).filter(function(t){return t&&t.friendId===fid&&t.incognito})}catch(e){}
   var inc={};threads.forEach(function(t){inc[t.id]=1});
   var msgs=[];try{msgs=await dbGetByIndex('chatMessages','byFriend',fid)}catch(e){}
   var best=null;
   msgs.forEach(function(m){if(m&&!(m.threadId&&inc[m.threadId])&&(!best||(m.timestamp||0)>(best.timestamp||0)))best=m});
   return best;
  }catch(e){return null}
 }
 return {scan:scan,target:target,globalLast:globalLast,hist:hist,clash:clash,open:open,previewLast:previewLast,real:real};
})();
</script>"""

HB_REPL = [
 # 4. ib_hb_lastconv: record TA on opening any topic, not only main
 ("if(cfg&&String(cfg.id||'').indexOf('group_')!==0&&!thread)localStorage.setItem('ib_hb_lastconv',cfg.id)",
  "if(cfg&&String(cfg.id||'').indexOf('group_')!==0)localStorage.setItem('ib_hb_lastconv',cfg.id)"),
 # clash: global last real interaction
 ("var lm=await dbLastByFriend(cfg.id);/* v211-p：只读主线最新一条，不再整仓 getAll */\n    if(lm&&(lm.timestamp||0)>t0)return true;",
  "if(await _hbRoute.clash(cfg,t0))return true;/* hb-route v34：撞车按全局最后互动 */"),
 # _hbNoteTry: resolve target early, stamp threadId, render if that topic open
 ("async function _hbNoteTry(cfgArg){\n  try{\n    var cfg=cfgArg||_activeCfg;if(!cfg||!cfg.apiKey)return false;",
  "async function _hbNoteTry(cfgArg){\n  try{\n    var cfg=cfgArg||_activeCfg;if(!cfg||!cfg.apiKey)return false;\n    var _rt=await _hbRoute.target(cfg);/* hb-route v34 */"),
 ("var am={id:'msg_'+Date.now()+'_hn',role:'assistant',content:t.slice(0,600),friendId:cfg.id,senderName:cfgName(cfg),timestamp:Date.now(),proactive:true};",
  "var am={id:'msg_'+Date.now()+'_hn',role:'assistant',content:t.slice(0,600),friendId:cfg.id,senderName:cfgName(cfg),timestamp:Date.now(),proactive:true};if(_rt.threadId)am.threadId=_rt.threadId;/* hb-route v34 */"),
 ("if(_activeCfg&&_activeCfg.id===cfg.id&&(typeof _activeThread==='undefined'||!_activeThread)){_msgs.push(am);var bx=convEl('cv-msgs');bx.appendChild(buildMsgEl(am,_msgs[_msgs.length-2]||null));bx.scrollTop=bx.scrollHeight}\n    Promise.resolve(procMemOps(cfg,am))",
  "if(_hbRoute.open(cfg,_rt.threadId)){_msgs.push(am);var bx=convEl('cv-msgs');bx.appendChild(buildMsgEl(am,_msgs[_msgs.length-2]||null));bx.scrollTop=bx.scrollHeight}\n    Promise.resolve(procMemOps(cfg,am))"),
 # _ibfAutoOnce context from target topic
 ("var _seal=(cfg.sealTimestamp||0);/* v117-p：#6 封档线之上不再进定时推送/自动发布上下文 */\n  var hist=[];try{hist=(await dbGetByIndex('chatMessages','byFriend',cfg.id)).filter(function(m){return !m.threadId&&(m.timestamp||0)>_seal}).sort(function(a,b){return (a.timestamp||0)-(b.timestamp||0)}).slice(-8)}catch(e){}\n  if(hist.length){ctx+='\\n【最近的聊天记录】\\n';hist.forEach(function(m){ctx+=(m.gift?_giftLineM(m):(m.role==='user'&&m.nb)?String(m.content||'').slice(0,160):((m.role==='user'?((about&&about.name)||'用户'):cfgName(cfg))+'：'+String(m.content||(m.voice?'[语音消息]':'')).slice(0,100)))+'\\n'})}/* v73-m r4 */",
  "var hist=[];try{hist=(await _hbRoute.hist(cfg,8)).hist}catch(e){}/* hb-route v34：取材跟最近实际聊天话题 */\n  if(hist.length){ctx+='\\n【最近的聊天记录】\\n';hist.forEach(function(m){ctx+=(m.gift?_giftLineM(m):(m.role==='user'&&m.nb)?String(m.content||'').slice(0,160):((m.role==='user'?((about&&about.name)||'用户'):cfgName(cfg))+'：'+String(m.content||(m.voice?'[语音消息]':'')).slice(0,100)))+'\\n'})}/* v73-m r4 */"),
 # _hbPickTarget quiet time = global last interaction
 ("var lm=null;try{lm=await dbLastByFriend(c.id)}catch(e){}/* v211-p：只读主线最新一条 */\n  if(!lm)return null;\n  return {cfg:c,lastTs:lm.timestamp||0};",
  "var _gl=0;try{_gl=await _hbRoute.globalLast(c)}catch(e){}/* hb-route v34：安静时长按全局最后互动 */\n  if(!_gl)return null;\n  return {cfg:c,lastTs:_gl};"),
 # _hbFireFor context/seal from target topic, remember threadId
 ("var _seal=(cfg.sealTimestamp||0);/* v117-p：#6 封档线之上不再进定时推送/自动发布上下文 */\n  var hist=[];try{hist=(await dbGetByIndex('chatMessages','byFriend',cfg.id)).filter(function(m){return !m.threadId&&(m.timestamp||0)>_seal}).sort(function(a,b){return (a.timestamp||0)-(b.timestamp||0)}).slice(-8)}catch(e){}",
  "var _rt=await _hbRoute.target(cfg);/* hb-route v34：投递到最近实际聊天的话题 */\n  var hist=[];try{hist=(await _hbRoute.hist(cfg,8)).hist}catch(e){}"),
 # call-invite message stamp + render
 ("var _am9={id:'msg_'+Date.now()+'_hb',role:'assistant',content:'<ws_call say=\"'+_say9.replace(/\"/g,'”')+'\"'+(_vk9?' kind=\"video\"':'')+'/>',friendId:cfg.id,senderName:cfgName(cfg),timestamp:Date.now(),proactive:true,wsResults:[{type:'call',ok:true,label:(_vk9?'视频':'')+'来电邀请已送达',say:_say9,video:_vk9}]};/* v164-p：视频来电 */",
  "var _am9={id:'msg_'+Date.now()+'_hb',role:'assistant',content:'<ws_call say=\"'+_say9.replace(/\"/g,'”')+'\"'+(_vk9?' kind=\"video\"':'')+'/>',friendId:cfg.id,senderName:cfgName(cfg),timestamp:Date.now(),proactive:true,wsResults:[{type:'call',ok:true,label:(_vk9?'视频':'')+'来电邀请已送达',say:_say9,video:_vk9}]};if(_rt.threadId)_am9.threadId=_rt.threadId;/* hb-route v34 */"),
 ("if(_activeCfg&&_activeCfg.id===cfg.id&&(typeof _activeThread==='undefined'||!_activeThread)){_msgs.push(_am9);var _bx9=convEl('cv-msgs');_bx9.appendChild(buildMsgEl(_am9,_msgs[_msgs.length-2]||null));_bx9.scrollTop=_bx9.scrollHeight}",
  "if(_hbRoute.open(cfg,_rt.threadId)){_msgs.push(_am9);var _bx9=convEl('cv-msgs');_bx9.appendChild(buildMsgEl(_am9,_msgs[_msgs.length-2]||null));_bx9.scrollTop=_bx9.scrollHeight}"),
 # proactive parts stamp + render
 ("var am={id:'msg_'+(base+pi)+'_hb',role:'assistant',content:parts[pi].slice(0,600),friendId:cfg.id,senderName:cfgName(cfg),timestamp:base+pi,proactive:true};",
  "var am={id:'msg_'+(base+pi)+'_hb',role:'assistant',content:parts[pi].slice(0,600),friendId:cfg.id,senderName:cfgName(cfg),timestamp:base+pi,proactive:true};if(_rt.threadId)am.threadId=_rt.threadId;/* hb-route v34 */"),
 ("if(_activeCfg&&_activeCfg.id===cfg.id&&(typeof _activeThread==='undefined'||!_activeThread)){_msgs.push(am);var bx=convEl('cv-msgs');bx.appendChild(buildMsgEl(am,_msgs[_msgs.length-2]||null));bx.scrollTop=bx.scrollHeight}\n    (function(am)",
  "if(_hbRoute.open(cfg,_rt.threadId)){_msgs.push(am);var bx=convEl('cv-msgs');bx.appendChild(buildMsgEl(am,_msgs[_msgs.length-2]||null));bx.scrollTop=bx.scrollHeight}\n    (function(am)"),
 # wake path quiet time global
 ("var lastTs=0;try{var lm=await dbLastByFriend(c.id);lastTs=(lm&&lm.timestamp)||0}catch(e){}/* v211-p：只读主线最新一条 */",
  "var lastTs=0;try{lastTs=await _hbRoute.globalLast(c)}catch(e){}/* hb-route v34 */"),
 # patrol: open topic counts as in-conversation; quiet time global
 ("if(typeof _activeCfg!=='undefined'&&_activeCfg&&!(typeof _activeThread!=='undefined'&&_activeThread)&&String(_activeCfg.id||'').indexOf('group_')!==0){",
  "if(typeof _activeCfg!=='undefined'&&_activeCfg&&String(_activeCfg.id||'').indexOf('group_')!==0){/* hb-route v34：开着话题也算在会话里 */"),
 ("if(inConv){try{var mm=(typeof _msgs!=='undefined'&&_msgs&&_msgs.length)?_msgs[_msgs.length-1]:null;lastTs=(mm&&mm.timestamp)||0}catch(e){}}",
  "if(inConv){try{lastTs=await _hbRoute.globalLast(cfg)}catch(e){}}/* hb-route v34：安静时长按全局最后互动 */"),
 # friend list preview: latest across topics (incognito excluded)
 ("const lasts=await Promise.all(_cfgs.map(c=>dbLastByFriend(c.id).catch(()=>null)));",
  "const lasts=await Promise.all(_cfgs.map(c=>_hbRoute.previewLast(c.id).catch(()=>null)));/* hb-route v34：预览看全话题最新（无痕除外） */"),
]
for _old, _new in HB_REPL:
    assert _old in html, 'HB anchor missing: ' + _old[:70]
    html = html.replace(_old, _new, 1)
print('hb-route v34 anchors applied:', len(HB_REPL))
if 'id="ib-hb-route-js"' not in html:
    html = html.replace("</head>", HB_JS + "\n</head>", 1)


if 'id="ib-dmp-global-js"' not in html:
    html = html.replace("</head>", DMP_JS + "\n</head>", 1)

idx.write_text(html, encoding="utf-8")
final_html = idx.read_text(encoding="utf-8")
print("index.html patched:", tag in final_html and tag2 in final_html)
print("ib-imgedit.js in site:", (SITE / "ib-imgedit.js").exists())

swp = SITE / "ib-sw.js"
sw = swp.read_text(encoding="utf-8")
sw = re.sub(r"const IB_CACHE='[^']*';", "const IB_CACHE='ib-cache-v11-sync1-img1-tc9-stk30-fs4-dmp35-blg4-up23-flk1-hx1-thbg1-felt1-ph1-felt2-dl1-full1-png1-ribbon3';", sw, count=1)
anchor = "  if(u.origin!==self.location.origin)return;"
assert anchor in sw, "SW anchor missing"
if "/sync/" not in sw:
    sw = sw.replace(anchor, anchor + "\n  if(u.pathname.indexOf('/sync/')===0)return;/* ib-sync: never cache sync API */", 1)
if "/ib-imgedit.js" not in sw:
    sw = sw.replace(anchor, anchor + "\n  if(u.pathname==='/ib-imgedit.js')return;/* ib-imgedit: always fresh */", 1)
race_old = "      var fast=new Promise(function(res){setTimeout(function(){res(cached)},FAST_FALLBACK)});\n      return Promise.race([withTimeout(net,NAV_TIMEOUT).catch(function(){return cached}),fast]);"
if race_old in sw:
    sw = sw.replace(race_old, "      return cached;/* cache-first: instant open, net revalidates cache in background (waitUntil above) */", 1)
swp.write_text(sw, encoding="utf-8")
print("ib-sw.js patched:", "ib-cache-v11-sync1-img1-tc9-stk30-fs4-dmp35-blg4-up23-flk1-hx1-thbg1-felt1" in sw and "/sync/" in sw and "/ib-imgedit.js" in sw)
