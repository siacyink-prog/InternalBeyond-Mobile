<script id="ib-bl-global-js">
/* ib-bl-global v1: adds a 全局 mode to the Bubble Lab side switch.
   In 全局 mode, color + slider adjustments mirror to both sides. */
(function(){
'use strict';
var KEYS=['bg','bg2','bc','tc','blur','sat','bgo','bga','radius','bw','bo','shadow','maxw','ts','px','py'];
var gOn=false,snap=null;
function curCfg(){
 try{
  var t=document.querySelector('.blx-tile.cur');
  if(t&&window._ibBlPf&&window._ibBlPf.list){
   var sid=t.getAttribute('data-sid'),L=window._ibBlPf.list()||[];
   for(var i=0;i<L.length;i++)if(L[i].sid===sid)return L[i].cfg;
  }
  if(window._bl&&window._bl.cfg)return window._bl.cfg;
 }catch(e){}
 return null;
}
function snapOf(cfg){
 var o={u:{},a:{}};
 KEYS.forEach(function(k){o.u[k]=cfg.u?cfg.u[k]:undefined;o.a[k]=cfg.a?cfg.a[k]:undefined});
 return o;
}
function refresh(cfg){
 try{
  var st=document.getElementById('blx-cur-css');
  if(st&&window._blCss)st.textContent=window._blCss(cfg,'#blx-cur ');
  var t=document.querySelector('.blx-tile.cur');
  if(!t&&window._blApply)window._blApply();
  var r=document.querySelector('#blx-adj input[type="range"]');
  if(r){var ev=document.createEvent('Event');ev.initEvent('change',true,false);r.dispatchEvent(ev)}
 }catch(e){}
}
function shownSide(){
 var w=document.getElementById('blx-who');
 if(!w)return 'u';
 var ii=w.querySelectorAll('i:not([data-blg])');
 return (ii[1]&&ii[1].classList.contains('on'))?'a':'u';
}
function enterGlobal(){
 var cfg=curCfg();if(!cfg||!cfg.u||!cfg.a)return;
 var from=shownSide(),to=from==='u'?'a':'u';
 KEYS.forEach(function(k){cfg[to][k]=cfg[from][k]});
 cfg[to].r4=null;
 refresh(cfg);
 snap=snapOf(cfg);
}
function syncTick(){
 var cfg=curCfg();if(!cfg||!cfg.u||!cfg.a)return;
 if(!snap){snap=snapOf(cfg);return}
 var changed=false;
 KEYS.forEach(function(k){
  var uv=cfg.u[k],av=cfg.a[k];
  if(uv!==snap.u[k]&&av===snap.a[k]){cfg.a[k]=uv;changed=true}
  else if(av!==snap.a[k]&&uv===snap.u[k]){cfg.u[k]=av;changed=true}
  else if(uv!==snap.u[k]&&av!==snap.a[k]&&uv!==av){cfg.a[k]=uv;changed=true}
  if(k==='radius'&&changed){cfg.u.r4=null;cfg.a.r4=null}
 });
 if(changed)refresh(cfg);
 snap=snapOf(cfg);
}
function ensureUI(){
 var w=document.getElementById('blx-who');
 if(!w)return;
 var gi=w.querySelector('[data-blg]');
 if(!gi){
  gi=document.createElement('i');
  gi.setAttribute('data-blg','1');
  gi.textContent='全局';
  w.appendChild(gi);
 }
 var ii=w.querySelectorAll('i');
 ii.forEach(function(el){
  if(el.hasAttribute('data-blg'))el.classList.toggle('on',gOn);
  else if(gOn)el.classList.remove('on');
 });
 var adh=w.closest('.blx-adh');
 if(adh){
  var hint=adh.parentElement.querySelector('.blx-ghint');
  if(gOn&&!hint){
   hint=document.createElement('div');
   hint.className='blx-ghint';
   hint.textContent='全局已开：颜色与拉条的调整会同时应用到我方和 TA（相框与装饰仍各边独立）。点「我方」或「TA」退出全局。';
   hint.style.cssText='font-size:.68rem;line-height:1.5;opacity:.75;margin:0 2px 8px;color:var(--acc,#3f74ad)';
   adh.parentElement.insertBefore(hint,adh.nextSibling);
  }else if(!gOn&&hint)hint.remove();
 }
}
document.addEventListener('click',function(e){
 var i=e.target&&e.target.closest?e.target.closest('#blx-who i'):null;
 if(!i)return;
 if(i.hasAttribute('data-blg')){
  e.preventDefault();e.stopPropagation();
  gOn=true;
  enterGlobal();
  ensureUI();
 }else{
  gOn=false;snap=null;
 }
},true);
setInterval(function(){
 try{
  ensureUI();
  if(gOn)syncTick();
 }catch(e){}
},300);
})();
</script>
