import pathlib, re
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()

TC_CSS = """<style id="ib-toolcards-css">
.tc-line{display:flex;align-items:center;gap:7px;padding:2px 2px;margin:2px 0;font-size:.84rem;line-height:1.5;color:var(--think,#51678f);cursor:pointer;border-radius:6px;-webkit-tap-highlight-color:transparent}
.tc-line:active{background:rgba(120,155,210,.12)}
.tc-ic{display:inline-flex;flex:none;width:15px;height:15px;opacity:.85}
.tc-ic svg{width:15px;height:15px}
.tc-line.st-run .tc-ic{animation:tcardPulse 1.1s ease-in-out infinite}
.tc-line.st-err{color:#b5504f}
.tc-name{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tc-dur{font-size:.72rem;opacity:.7;flex:none}
.tc-st{font-size:.72rem;opacity:.8;flex:none}
.tc-det{padding:1px 2px 4px 24px;font-size:.74rem;opacity:.8;line-height:1.5}
.tc-txt{white-space:pre-wrap;word-break:break-word}
.tc-ops{margin-top:2px}
@keyframes tcardPulse{0%,100%{opacity:.35}50%{opacity:1}}
#cv-msgs .ws-op-card{background:transparent!important;border:none!important;border-radius:6px;padding:2px 2px;margin:2px 0;max-width:none;box-shadow:none!important}
#cv-msgs .ws-op-card::before{display:none}
#cv-msgs .ws-op-card .ws-op-text{font-size:.84rem}
#cv-msgs .ws-op-card .ws-op-detail{padding-left:24px}
</style>"""

TC_JS = r"""<script id="ib-toolcards-js">
(function(){
try{
var TC_RE=/⟦TC\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^|⟧]*)\|([^⟧]*)⟧/g;
function _tcEsc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
var _TC_ICONS={
 book:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V4a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 0 4 4.5v15z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></svg>',
 heart:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M19.5 12.6 12 20l-7.5-7.4A5 5 0 1 1 12 6.1a5 5 0 1 1 7.5 6.5z"/></svg>',
 flower:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 2.5c1.8 2 1.8 4.5 0 6.5-1.8-2-1.8-4.5 0-6.5zM12 21.5c-1.8-2-1.8-4.5 0-6.5 1.8 2 1.8 4.5 0 6.5zM2.5 12c2-1.8 4.5-1.8 6.5 0-2 1.8-4.5 1.8-6.5 0zM21.5 12c-2 1.8-4.5 1.8-6.5 0 2-1.8 4.5-1.8 6.5 0z"/></svg>',
 leaf:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 19C5 10 12 4 20 4c0 8-5 15-14 15"/><path d="M5 19c3-6 7-9 11-11"/></svg>',
 smile:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8.5 14.5c1 1.3 2.2 2 3.5 2s2.5-.7 3.5-2"/><path d="M9 9.5h.01M15 9.5h.01"/></svg>',
 term:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M12.5 15H17"/></svg>',
 pen:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.8 2.8 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>',
 search:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
 img:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg>',
 users:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5M16 5.2a3.5 3.5 0 0 1 0 5.9M18.5 14.9c1.6.7 2.5 2.2 2.5 4.1"/></svg>',
 wrench:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a4.5 4.5 0 0 0-6 6L3 18l3 3 5.7-5.7a4.5 4.5 0 0 0 6-6L14 13l-3-3 3.7-3.7z"/></svg>'
};
function _tcIcon(kind,label){
 if(kind==='commandExecution')return _TC_ICONS.term;
 if(kind==='fileChange')return _TC_ICONS.pen;
 if(kind==='webSearch')return _TC_ICONS.search;
 if(kind==='imageGeneration')return _TC_ICONS.img;
 if(kind==='collabAgentToolCall')return _TC_ICONS.users;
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
   var ops=row.querySelectorAll('.ws-op-card');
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
}
function _tcScan(){
 var bs=document.querySelectorAll('#cv-msgs .think-b');
 for(var i=0;i<bs.length;i++)_tcTransformThink(bs[i]);
}
var _tcOrigThinkWrap=window.thinkWrapEl;
if(typeof _tcOrigThinkWrap==='function'&&!_tcOrigThinkWrap._tcWrapped){
 var wrappedTw=function(txt,open){var w=_tcOrigThinkWrap(txt,open);try{var b=w.querySelector('.think-b');if(b)_tcTransformThink(b)}catch(e){}return w};
 wrappedTw._tcWrapped=true;window.thinkWrapEl=wrappedTw;
}
var _tcObsTimer=null;
function _tcObserve(){
 var host=document.getElementById('cv-msgs');if(!host)return;
 var obs=new MutationObserver(function(){if(_tcObsTimer)return;_tcObsTimer=setTimeout(function(){_tcObsTimer=null;_tcScan()},60)});
 obs.observe(host,{childList:true,subtree:true,characterData:true});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_tcObserve);else _tcObserve();
var _tcOrigMd=window.mdRenderHtml;
if(typeof _tcOrigMd==='function'&&!_tcOrigMd._tcWrapped){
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
 document.addEventListener('click',function(e){var el=e.target&&e.target.closest?e.target.closest('.tc-line'):null;if(!el)return;var d=el.nextElementSibling;if(d&&d.classList.contains('tc-det')){d.hidden=!d.hidden;el.setAttribute('aria-expanded',d.hidden?'false':'true')}});
}
function _tcStrip(s){return String(s==null?'':s).replace(/⟦TC\|[^⟧]*⟧/g,'')}
var _tcOrigPrev=window._msgPreview;
if(typeof _tcOrigPrev==='function'&&!_tcOrigPrev._tcWrapped){var wp=function(m){return _tcStrip(_tcOrigPrev(m))};wp._tcWrapped=true;window._msgPreview=wp}
var _tcOrigStrip=window._mdStrip;
if(typeof _tcOrigStrip==='function'&&!_tcOrigStrip._tcWrapped){var ws2=function(s){return _tcOrigStrip(_tcStrip(s))};ws2._tcWrapped=true;window._mdStrip=ws2}
}catch(e){}
})();
</script>"""

# replace TC_CSS block
m = re.search(r'TC_CSS = """.*?"""', s, re.S)
assert m, 'TC_CSS anchor'
s = s[:m.start()] + 'TC_CSS = """' + TC_CSS + '"""' + s[m.end():]

m = re.search(r'TC_JS = r""".*?"""', s, re.S)
assert m, 'TC_JS anchor'
s = s[:m.start()] + 'TC_JS = r"""' + TC_JS + '"""' + s[m.end():]

s = s.replace('ib-cache-v9-sync1-img1-tc3-fs3', 'ib-cache-v10-sync1-img1-tc4-fs3')
p.write_text(s)
print('frontend tc4 ok')
