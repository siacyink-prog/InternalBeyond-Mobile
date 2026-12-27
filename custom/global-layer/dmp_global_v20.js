<script id="ib-dmp-global-js">
/* ib-dmp-global v20: Dear My Poison true-global layer + always-on bubble fixes.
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
 /* v20: scheme color is !important under ID scopes (#blx-cur .m.ai,
    #conv .m.ai), so fix selectors carry matching ID scope to outrank it;
    .bs-seg carries its own copied color and needs its own rule. */
 var s='';
 s+='body.dmp-fix-a .m:not(.user),body.dmp-fix-a #cv-msgs .m:not(.user),body.dmp-fix-a #cv-msgs .m.bs-msg .bs-seg,body.dmp-fix-a #blx-cur .m.ai,body.dmp-fix-a #uv-bl-pv .m:not(.user){--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;color:#1F2A38!important;text-shadow:none!important}';
 s+='body.dmp-fix-a-dark .m:not(.user),body.dmp-fix-a-dark #cv-msgs .m:not(.user),body.dmp-fix-a-dark #cv-msgs .m.bs-msg .bs-seg,body.dmp-fix-a-dark #blx-cur .m.ai,body.dmp-fix-a-dark #uv-bl-pv .m:not(.user){--tx:#F4F8FD!important;--tx2:#C9D6E8!important;--tx3:#C9D6E8!important;color:#F4F8FD!important;text-shadow:none!important}';
 s+='body.dmp-fix-u .m.user,body.dmp-fix-u #cv-msgs .m.user,body.dmp-fix-u #cv-msgs .m.user.bs-msg .bs-seg,body.dmp-fix-u #blx-cur .m.user,body.dmp-fix-u #uv-bl-pv .m.user{--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;color:#1F2A38!important;text-shadow:none!important}';
 s+='body.dmp-fix-u-dark .m.user,body.dmp-fix-u-dark #cv-msgs .m.user,body.dmp-fix-u-dark #cv-msgs .m.user.bs-msg .bs-seg,body.dmp-fix-u-dark #blx-cur .m.user,body.dmp-fix-u-dark #uv-bl-pv .m.user{--tx:#F4F8FD!important;--tx2:#C9D6E8!important;--tx3:#C9D6E8!important;color:#F4F8FD!important;text-shadow:none!important}';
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
  var fills=[],re=/fill\s*[:=]\s*"?([^";\s>]+)/g,mm;
  while((mm=re.exec(svg))){var c=parseRGBA(mm[1]);if(c)fills.push(c)}
  if(!fills.length)return null;
  var best=null,bestScore=-1;
  var tagRe=/<(rect|path)[^>]*>/g,tm;
  while((tm=tagRe.exec(svg))){
   var tag=tm[0],fm=/fill\s*[:=]\s*"?([^";\s>]+)/.exec(tag);
   if(!fm)continue;
   var c2=parseRGBA(fm[1]);if(!c2)continue;
   var wm=/width\s*=\s*"?([\d.]+)%?/.exec(tag),hm=/height\s*=\s*"?([\d.]+)%?/.exec(tag);
   var score=(wm?parseFloat(wm[1]):0)*(hm?parseFloat(hm[1]):0);
   if(tag.indexOf('100%')>=0)score+=100000;
   if(score>bestScore){bestScore=score;best=c2}
  }
  if(!best)best=fills[0];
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
  var ids=['blx-cur-css','ib-bl-adj-css','ib-bl-bb-css','ib-bl-opt-css','ib-blpf-css','ib-bublab-css','ui-user-css'];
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
var fixStreak={a:0,u:0};
function fixSide(sels,clsL,clsD,user,key){
 var body=document.body,els=[];
 for(var i=0;i<sels.length;i++){var q=document.querySelector(sels[i]);if(q&&q.offsetParent)els.push(q)}
 if(!els.length){body.classList.remove(clsL);body.classList.remove(clsD);fixStreak[key]=0;return}
 var segs=els.filter(function(e){return e.classList&&e.classList.contains('bs-seg')});
 if(segs.length)els=segs;
 var lt=intendedTextLum(user),bad=null;
 for(var j=0;j<els.length;j++){
  var lb=effBgLum(els[j]);
  if(Math.abs(lt-lb)<0.35){bad=lb;break}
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
  fixSide(['#cv-msgs .m.bs-msg .bs-seg','#cv-msgs .m:not(.user)','#blx-cur .m:not(.user)','#uv-bl-pv .m:not(.user)'],'dmp-fix-a','dmp-fix-a-dark',false,'a');
  fixSide(['#cv-msgs .m.user.bs-msg .bs-seg','#cv-msgs .m.user','#blx-cur .m.user','#uv-bl-pv .m.user'],'dmp-fix-u','dmp-fix-u-dark',true,'u');
 }catch(e){}
}
function schemeSegCss(){
 try{
  var ids=['ib-bublab-css','ib-blpf-css'],txt='';
  ids.forEach(function(id){var el=document.getElementById(id);if(el&&el.textContent)txt+=el.textContent+'\n'});
  if(!txt.trim())return'';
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
  var on=nm.indexOf('Dear My Poison')===0&&!off;
  if(document.body)document.body.classList.toggle('dmp-global',on);
  syncBars(on);
  ensureStyle();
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
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
</script>
