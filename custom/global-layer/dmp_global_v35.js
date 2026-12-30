<script id="ib-dmp-global-js">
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
/* ---- ib-theme v35: built-in theme switcher (Settings > Visual) ----
   Theme = base layer only. Priority, highest first:
     per-TA chat background (#conv::before !important) >
     custom bubble scheme / Bubble Lab (all !important) >
     theme (no !important on bubbles) >
     Dear My Poison pink layer (suppressed while a theme is on;
     skin data untouched, returns when theme = default).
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
var THEMES={
 'default':{name:'默认',sub:'现在的样子 · 美化包与装扮照旧',sw:['#F2F7FD','#A94D71','#5E84AC']},
 candy:{name:'拐棍糖圣诞',sub:'毛毡底 · 撕边纸气泡 · 拐棍糖思考',sw:['#F6EFE3','#C0392B','#2E5E43'],
  think:caneSvg,deco:function(){return sockSvg()+caneSvg()},
  radius:'18px 22px 20px 24px/22px 18px 24px 20px',radiusU:'22px 18px 24px 20px/18px 24px 20px 22px',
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
  radius:'16px 20px 18px 22px/20px 16px 22px 18px',radiusU:'20px 16px 22px 18px/16px 22px 18px 20px',
  light:{bg:'linear-gradient(180deg,#EEF2F7,#E4EBF3 55%,#D9E3EE)',acc:'#33507A',accRgb:'51,80,122',
   sheet:'#FBF7EE',card:'rgba(251,247,238,.85)',tx:'#2C3E55',tx2:'#5E7AA0',line:'rgba(94,122,160,.4)',
   bubAi:'#FBF7EE',bubAiTx:'#2C3E55',bubUser:'#33507A',bubUserTx:'#F4F8FD',bubBorder:'rgba(94,122,160,.5)',
   fog:'rgba(238,242,247,.72)',input:'rgba(251,247,238,.94)',tex:'rgba(94,122,160,.09)',tex2:'rgba(201,168,106,.10)'},
  dark:{bg:'linear-gradient(180deg,#16283F,#122136 55%,#0E1B2C)',acc:'#A9C0DC',accRgb:'169,192,220',
   sheet:'#1B2E47',card:'rgba(27,46,71,.85)',tx:'#E4ECF6',tx2:'#A9C0DC',line:'rgba(169,192,220,.35)',
   bubAi:'#22385A',bubAiTx:'#E4ECF6',bubUser:'#E9DFC9',bubUserTx:'#2C3E55',bubBorder:'rgba(169,192,220,.45)',
   fog:'rgba(18,33,54,.72)',input:'rgba(27,46,71,.94)',tex:'rgba(228,236,246,.05)',tex2:'rgba(201,168,106,.07)'}}
};
var prefs={theme:'default'};
try{var p0=JSON.parse(localStorage.getItem(KEY)||'{}');if(p0&&THEMES[p0.theme])prefs.theme=p0.theme}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(prefs))}catch(e){}}
function svgUri(svg){return 'url("data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)+'")'}
function variantCss(id,t,mode){
 var v=t[mode],dark=mode==='dark';
 var B='body[data-ib-theme="'+id+'"]'+(dark?'.theme-infernal':':not(.theme-infernal)');
 var s='';
 s+=B+'{--bgimg:'+v.bg+'!important;--acc:'+v.acc+';--acc-rgb:'+v.accRgb+';--tx:'+v.tx+';--tx2:'+v.tx2
  +';--sheetSolid:'+v.sheet+';--card:'+v.card+';--topFog:'+v.fog+';--topFogS:'+v.sheet+';--cvFog:'+v.fog
  +';--o2tx:'+v.tx+';--o2tx2:'+v.tx2+';--o2line:'+v.line+';--o2acc:'+v.acc+'}';
 /* felt / paper texture on the chat backdrop; per-TA background
    (#conv::before background-image !important) still wins over this */
 s+=B+' #conv::before,'+B+' #cv-fogbg::before{background-image:'
  +'radial-gradient('+v.tex+' 1px,transparent 1.4px),radial-gradient('+v.tex2+' 1px,transparent 1.4px),'+v.bg
  +';background-size:7px 7px,11px 11px,cover;background-position:0 0,3px 5px,center}';
 s+=B+' #conv::after{background:linear-gradient(180deg,transparent,'+v.fog+')}';
 /* torn-paper bubbles: irregular radius + stitch dashed inner line.
    No !important: custom scheme / lab rules (all !important) override. */
 s+=B+' #cv-msgs .m:not(.user):not(.bs-msg),'+B+' #cv-msgs .m.bs-msg:not(.user) .bs-seg{'
  +'background:'+v.bubAi+';color:'+v.bubAiTx+';--tx:'+v.bubAiTx+';--tx2:'+v.tx2
  +';border:1px solid '+v.bubBorder+';border-radius:'+t.radius
  +';box-shadow:0 3px 10px rgba(40,30,20,.14),inset 0 0 0 3px '+v.bubAi+',inset 0 0 0 4px '+v.line+';text-shadow:none}';
 s+=B+' #cv-msgs .m.user:not(.bs-msg),'+B+' #cv-msgs .m.user.bs-msg .bs-seg{'
  +'background:'+v.bubUser+';color:'+v.bubUserTx+';--tx:'+v.bubUserTx+';--tx2:'+v.bubUserTx
  +';border:1px solid '+v.bubBorder+';border-radius:'+t.radiusU
  +';box-shadow:0 3px 10px rgba(40,30,20,.18),inset 0 0 0 3px '+v.bubUser+',inset 0 0 0 4px rgba(255,255,255,.35);text-shadow:none}';
 /* thinking indicator: motif replaces the ▸ glyph, sways while live */
 s+=B+' .think-t::before{content:"";width:17px;height:17px;flex:none;background:'+svgUri(t.think())+' center/contain no-repeat;transform:none}';
 s+=B+' .think.open .think-t::before{transform:rotate(14deg)}';
 s+=B+' .think.tk-live .think-t::before{animation:ibThemeSway 1.6s ease-in-out infinite;transform-origin:50% 15%}';
 s+=B+' .think-t .think-label{color:'+v.tx2+'}';
 s+=B+' .think-b{border-left:2px dashed '+v.line+';color:'+v.tx+'}';
 /* input + glass zones follow the palette */
 s+=B+' .cv-input{background:'+v.input+';border:1px dashed '+v.line+';border-radius:24px 20px 24px 20px/20px 24px 20px 24px}';
 s+=B+' .cv-input textarea{color:'+v.tx+'}';
 s+=B+' .set-card,'+B+' .card{background:'+v.card+';border:1px dashed '+v.line+'}';
 s+=B+' .sc-t{color:'+v.acc+'}';
 s+=B+' .dock-i.on,'+B+' .tab.on,'+B+' .chip.on{color:'+v.acc+'}';
 s+=B+' ::selection{background:rgba('+v.accRgb+',.3)}';
 return s;
}
function themeCss(){
 var s='@keyframes ibThemeSway{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(11deg)}}'
  +'@media(prefers-reduced-motion:reduce){body[data-ib-theme] .think.tk-live .think-t::before{animation:none}}'
  +'#ib-theme-deco{position:fixed;right:8px;bottom:calc(104px + var(--sab,0px));z-index:6;display:none;gap:2px;pointer-events:none;opacity:.92;filter:drop-shadow(0 3px 6px rgba(40,30,20,.25))}'
  +'#ib-theme-deco svg{width:40px;height:40px}'
  +'body.on-conv[data-ib-theme="candy"] #ib-theme-deco,body.on-conv[data-ib-theme="mist"] #ib-theme-deco{display:flex}'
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
 return s;
}
var styleEl=null,decoEl=null,cardEl=null;
function apply(){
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
function boot(){apply();ensureCard();setInterval(function(){ensureCard();if(prefs.theme!=='default'&&document.body.getAttribute('data-ib-theme')!==prefs.theme)apply()},2000);
 document.addEventListener('visibilitychange',function(){if(!document.hidden){apply();ensureCard()}})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
window._ibTheme={list:function(){return Object.keys(THEMES)},get:function(){return prefs.theme},
 set:function(v){if(THEMES[v]){prefs.theme=v;save();apply()}}};
})();
</script>
