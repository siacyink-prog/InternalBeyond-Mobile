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
