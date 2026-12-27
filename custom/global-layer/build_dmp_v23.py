#!/usr/bin/env python3
"""Build dmp_global_v24.js from v22: dash float becomes a small draggable
circular ring gauge showing only weekly quota left; click opens detail panel."""
import pathlib

SRC = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v22.js'
DST = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v24.js'
s = SRC.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, 'NOT FOUND: ' + old[:90]
    s = s.replace(old, new, n)

# --- version header ---
rep('/* ib-dmp-global v22 (v21 + ib-font pixel font)',
    '/* ib-dmp-global v24 (v22 + ring float + home widget above desk)')
rep('/* ---- ib-dash v21: quota + today-burn dashboard ----',
    '/* ---- ib-dash v24: quota + today-burn dashboard (ring float) ----')

# --- prefs: add persisted float position ---
rep("""var prefs={float:1,widget:1};
try{var p0=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');if(p0&&typeof p0==='object'){if(p0.float===0)prefs.float=0;if(p0.widget===0)prefs.widget=0}}catch(e){}""",
"""var prefs={float:1,widget:1,pos:null};
try{var p0=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');if(p0&&typeof p0==='object'){if(p0.float===0)prefs.float=0;if(p0.widget===0)prefs.widget=0;if(p0.pos&&isFinite(p0.pos.x)&&isFinite(p0.pos.y))prefs.pos={x:p0.pos.x,y:p0.pos.y}}}catch(e){}""")

# --- CSS: capsule float -> 46px circular ring gauge ---
rep("""+'#ib-dash-float{position:fixed;right:12px;bottom:118px;z-index:2147483000;display:none;align-items:center;gap:7px;padding:7px 12px;border-radius:999px;background:linear-gradient(165deg,rgba(251,247,238,.94),rgba(243,235,217,.94));border:1px dashed rgba(94,122,160,.65);color:#33507A;font-size:12.5px;font-weight:600;box-shadow:0 6px 20px rgba(60,85,120,.22);cursor:pointer;-webkit-tap-highlight-color:transparent}'
+'body.theme-infernal #ib-dash-float{background:linear-gradient(165deg,rgba(35,46,62,.94),rgba(23,31,43,.94));color:#BCD2EE;border-color:rgba(150,175,210,.45)}'
+'#ib-dash-float .dsh-fbar{width:44px;height:6px;border-radius:99px;background:rgba(94,122,160,.25);overflow:hidden}'
+'#ib-dash-float .dsh-fbar i{display:block;height:100%;background:#5E84AC}'""",
"""+'#ib-dash-float{position:fixed;left:0;top:0;width:46px;height:46px;z-index:2147483000;display:none;border-radius:50%;background:linear-gradient(165deg,rgba(251,247,238,.96),rgba(243,235,217,.96));border:1px dashed rgba(94,122,160,.65);color:#33507A;box-shadow:0 6px 20px rgba(60,85,120,.22);cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:none;user-select:none;-webkit-user-select:none}'
+'body.theme-infernal #ib-dash-float{background:linear-gradient(165deg,rgba(35,46,62,.96),rgba(23,31,43,.96));color:#BCD2EE;border-color:rgba(150,175,210,.45)}'
+'#ib-dash-float svg{display:block;width:46px;height:46px;pointer-events:none}'
+'#ib-dash-float .dsh-ring-bg{fill:none;stroke:rgba(94,122,160,.25);stroke-width:4.5}'
+'#ib-dash-float .dsh-ring-fg{fill:none;stroke:#5E84AC;stroke-width:4.5;stroke-linecap:round;transition:stroke-dashoffset .6s ease}'
+'#ib-dash-float.low .dsh-ring-fg{stroke:#C47B4A}'
+'#ib-dash-float .dsh-ring-num{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;pointer-events:none}'""")

# panel: position now set from JS; keep size/style, drop fixed right/bottom anchor
rep("+'#ib-dash-wgt{padding:14px 16px 12px;",
    "+'#ib-dash-wgt{margin:10px 12px 2px;border-radius:24px;padding:14px 16px 12px;")
rep("+'#ib-dash-panel{position:fixed;right:12px;bottom:162px;",
    "+'#ib-dash-panel{position:fixed;left:12px;top:12px;")

# --- float logic: ring render + drag + panel placement ---
old_float = """function ensureFloat(){
 if(!floatEl){
  floatEl=document.createElement('div');floatEl.id='ib-dash-float';
  floatEl.addEventListener('click',function(){panelOpen=!panelOpen;render();if(panelOpen)refresh(true)});
  document.body.appendChild(floatEl);
 }
 if(!panelEl){
  panelEl=document.createElement('div');panelEl.id='ib-dash-panel';
  document.body.appendChild(panelEl);
 }
 var show=prefs.float&&convVisible();
 floatEl.style.display=show?'flex':'none';
 panelEl.style.display=(show&&panelOpen)?'block':'none';
 if(show){
  var q=quotaInfo(),t=todayInfo();
  floatEl.innerHTML='<span>'+(q?q.left+'%':'—')+'</span><span class="dsh-fbar"><i style="width:'+(q?q.left:0)+'%"></i></span><span>今日 '+(t?fmtWan(t.total):'—')+'</span>';
  if(panelOpen){
   panelEl.innerHTML='<button class="dsh-x" aria-label="关闭浮标">×</button><span class="dsh-tag" style="font-size:11px;letter-spacing:.18em;color:#5E7AA0">闻舟的油表</span>'+detailHtml()
    +'<div class="dsh-sub" style="margin-top:6px">点 × 关掉浮标，设置页里能再打开。</div>';
   var x=panelEl.querySelector('.dsh-x');
   if(x)x.addEventListener('click',function(ev){ev.stopPropagation();prefs.float=0;savePrefs();panelOpen=false;render();syncSetCard()});
  }
 }
}"""

new_float = """var FLOAT_SZ=46,RING_C=119.38; /* r=19 -> 2*pi*r */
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
  document.body.appendChild(floatEl);
 }
 if(!panelEl){
  panelEl=document.createElement('div');panelEl.id='ib-dash-panel';
  document.body.appendChild(panelEl);
 }
 var show=prefs.float&&convVisible();
 floatEl.style.display=show?'block':'none';
 panelEl.style.display=(show&&panelOpen)?'block':'none';
 if(show){
  if(!dragState)applyFloatPos();
  var q=quotaInfo();
  floatEl.classList.toggle('low',!!(q&&q.left<20));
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
}"""
rep(old_float, new_float)

# settings copy for the float toggle
rep("togRow('float','聊天页小浮标','在对话里显示额度剩余与今日烧量，点开看明细。')",
    "togRow('float','聊天页小浮标','圆形油表，只显示周额度剩余，可拖动贴边，点开看明细。')")

# --- home widget: move out of desk grid, above the pager ---
rep("""function ensureWidget(){
 var desk=document.getElementById('sb-desk');
 if(!desk)return;
 if(!prefs.widget){if(wgtEl&&wgtEl.parentNode)wgtEl.parentNode.removeChild(wgtEl);return}
 if(!wgtEl){
  wgtEl=document.createElement('div');
  wgtEl.id='ib-dash-wgt';wgtEl.className='wgt dk-full';wgtEl.setAttribute('data-dk','ibdash');
  wgtEl.setAttribute('aria-label','闻舟额度仪表盘');
  wgtEl.addEventListener('click',function(){refresh(true)});
 }
 if(wgtEl.parentNode!==desk){
  var hero=desk.querySelector('[data-dk="hero"]');
  if(hero)desk.insertBefore(wgtEl,hero.nextSibling);
  else desk.insertBefore(wgtEl,desk.firstChild);
 }
 wgtEl.innerHTML=widgetHtml();
}""",
"""function ensureWidget(){
 /* v24: card lives ABOVE the desk pager inside #sec-profile-cal, not as a
    desk grid item. The Desk OS paging engine packs [data-dk] items into
    pages (pinned hero/clock/cal/music first); a 12x4 unknown widget lands
    on page 2+ and the old 2s reinsert fought the engine, leaving it
    clipped below page 1 row budget. Outside .sb-desk it is always
    visible on the home screen and untouched by paging. */
 var sec=document.getElementById('sec-profile-cal');
 if(!sec)return;
 if(!prefs.widget){if(wgtEl&&wgtEl.parentNode)wgtEl.parentNode.removeChild(wgtEl);return}
 if(!wgtEl){
  wgtEl=document.createElement('div');
  wgtEl.id='ib-dash-wgt';wgtEl.className='wgt';
  wgtEl.setAttribute('aria-label','闻舟额度仪表盘');
  wgtEl.addEventListener('click',function(){refresh(true)});
 }
 var anchor=document.getElementById('dk-osw')||document.getElementById('sb-desk');
 if(anchor&&anchor.parentNode===sec){
  if(wgtEl.parentNode!==sec||wgtEl.nextSibling!==anchor)sec.insertBefore(wgtEl,anchor);
 }else if(wgtEl.parentNode!==sec){
  sec.insertBefore(wgtEl,sec.firstChild);
 }
 wgtEl.innerHTML=widgetHtml();
}""")

DST.write_text(s)
print('written', DST, len(s))
