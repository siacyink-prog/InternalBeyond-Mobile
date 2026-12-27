#!/usr/bin/env python3
"""Build dmp_global_v25.js from v24: home widget card becomes a draggable
floating card (collapsible to ring) instead of a resident in-layout card
above the desk pager.

Why not a Desk OS grid widget: _dkOsFlow pins hero/clock/cal/music + first
8 app icons to page 1 (typical pin load ~16 half-rows, near/over the page
budget); pack() only admits non-pin items if space remains without
displacing pins, and deskApplyLayout appends unknown data-dk keys to the
END of the saved order. First-screen visibility cannot be guaranteed.
A fixed-position floating card occupies no layout height, pushes nothing,
and can be dragged anywhere / collapsed to a 46px ring."""
import pathlib

SRC = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v24.js'
DST = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v25.js'
s = SRC.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, 'NOT FOUND: ' + old[:90]
    s = s.replace(old, new, n)

# --- version headers ---
rep('/* ib-dmp-global v24 (v22 + ring float + home widget above desk)',
    '/* ib-dmp-global v25 (v24 + draggable floating home widget card)')
rep('/* ---- ib-dash v24: quota + today-burn dashboard (ring float) ----',
    '/* ---- ib-dash v25: quota + today-burn dashboard (ring float + floating card) ----')

# --- prefs: widget position + collapsed state ---
rep("""var prefs={float:1,widget:1,pos:null};
try{var p0=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');if(p0&&typeof p0==='object'){if(p0.float===0)prefs.float=0;if(p0.widget===0)prefs.widget=0;if(p0.pos&&isFinite(p0.pos.x)&&isFinite(p0.pos.y))prefs.pos={x:p0.pos.x,y:p0.pos.y}}}catch(e){}""",
"""var prefs={float:1,widget:1,pos:null,wpos:null,wmin:0};
try{var p0=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');if(p0&&typeof p0==='object'){if(p0.float===0)prefs.float=0;if(p0.widget===0)prefs.widget=0;if(p0.pos&&isFinite(p0.pos.x)&&isFinite(p0.pos.y))prefs.pos={x:p0.pos.x,y:p0.pos.y};if(p0.wpos&&isFinite(p0.wpos.x)&&isFinite(p0.wpos.y))prefs.wpos={x:p0.wpos.x,y:p0.wpos.y};if(p0.wmin===1)prefs.wmin=1}}catch(e){}""")

# --- CSS: in-layout card -> fixed floating card + collapsed ring ---
rep("""+'#ib-dash-wgt{margin:10px 12px 2px;border-radius:24px;padding:14px 16px 12px;background:linear-gradient(165deg,#FBF7EE,#F3EBD9 70%,#EFE4CE);border:1px dashed rgba(94,122,160,.55);color:#2C3E55;font-family:inherit}'""",
"""+'#ib-dash-wgt{position:fixed;left:0;top:0;width:min(300px,calc(100vw - 24px));z-index:2147482999;display:none;border-radius:24px;padding:14px 16px 12px;background:linear-gradient(165deg,rgba(251,247,238,.97),rgba(243,235,217,.97) 70%,rgba(239,228,206,.97));border:1px dashed rgba(94,122,160,.55);color:#2C3E55;font-family:inherit;box-shadow:0 14px 38px rgba(50,70,100,.28);cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent}'
+'body.theme-infernal #ib-dash-wgt{background:linear-gradient(165deg,rgba(35,46,62,.97),rgba(27,36,50,.97) 70%,rgba(23,31,43,.97))}'
+'#ib-dash-wgt .dsh-head{display:flex;align-items:center;justify-content:space-between;gap:8px}'
+'#ib-dash-wgt .dsh-min{flex:none;border:1px solid rgba(94,122,160,.55);background:rgba(255,255,255,.45);color:#5E7AA0;border-radius:999px;width:26px;height:26px;line-height:1;font-size:14px;cursor:pointer;padding:0}'
+'body.theme-infernal #ib-dash-wgt .dsh-min{background:rgba(255,255,255,.06);color:#A9C0DC}'
+'#ib-dash-wgt.min{width:46px;height:46px;border-radius:50%;padding:0;overflow:hidden}'
+'#ib-dash-wgt.min svg{display:block;width:46px;height:46px;pointer-events:none}'
+'#ib-dash-wgt.min .dsh-ring-bg{fill:none;stroke:rgba(94,122,160,.25);stroke-width:4.5}'
+'#ib-dash-wgt.min .dsh-ring-fg{fill:none;stroke:#5E84AC;stroke-width:4.5;stroke-linecap:round;transition:stroke-dashoffset .6s ease}'
+'#ib-dash-wgt.min.low .dsh-ring-fg{stroke:#C47B4A}'
+'#ib-dash-wgt.min .dsh-ring-num{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;color:#33507A;pointer-events:none}'
+'body.theme-infernal #ib-dash-wgt.min .dsh-ring-num{color:#BCD2EE}'""")
# drop the now-duplicated dark background line that followed (kept above in new block)
rep("""+'body.theme-infernal #ib-dash-wgt{background:linear-gradient(165deg,#232E3E,#1B2432 70%,#171F2B);border-color:rgba(150,175,210,.4);color:#E4ECF6}'""",
"""+'body.theme-infernal #ib-dash-wgt{border-color:rgba(150,175,210,.4);color:#E4ECF6}'""")

# --- widgetHtml: header row with collapse button ---
rep(""" return '<span class="dsh-tag">闻舟的油表</span>'""",
""" return '<div class="dsh-head"><span class="dsh-tag">闻舟的油表</span><button class="dsh-min" aria-label="折叠成圆环">−</button></div>'""")

# --- ensureWidget: full rewrite ---
old_ensure = """var wgtEl=null,floatEl=null,panelEl=null,setEl=null,panelOpen=false;
function ensureWidget(){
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
}"""
new_ensure = """var wgtEl=null,floatEl=null,panelEl=null,setEl=null,panelOpen=false;
var wDrag=null,wSuppressUntil=0,lastWgtHtml='';
function homeVisible(){
 var sec=document.getElementById('sec-profile-cal');
 return !!(sec&&sec.offsetParent)&&!convVisible();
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
  document.body.appendChild(wgtEl);
 }
 var show=prefs.widget&&homeVisible();
 wgtEl.style.display=show?'block':'none';
 if(!show)return;
 wgtEl.classList.toggle('min',!!prefs.wmin);
 var q=quotaInfo();
 wgtEl.classList.toggle('low',!!(q&&q.left<20));
 if(!wDrag)applyWgtPos();
 var html=prefs.wmin?ringHtml():widgetHtml();
 if(html!==lastWgtHtml){wgtEl.innerHTML=html;lastWgtHtml=html;if(!wDrag)applyWgtPos()}
}"""
rep(old_ensure, new_ensure)

# ringHtml is defined after ensureWidget in v24 (function declaration, hoisted) - fine.
# settings copy update
rep("""  +togRow('widget','主页面小组件','在桌面挂件区显示油表卡片，点卡片刷新。')""",
"""  +togRow('widget','主页面小组件','主页面悬浮油表卡，可拖动挪位置，点 − 折叠成圆环，不占桌面位置。')""")

DST.write_text(s)
print('built', DST, len(s))
