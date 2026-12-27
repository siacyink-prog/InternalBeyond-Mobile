#!/usr/bin/env python3
"""Build dmp_global_v26.js from v25: fix pixel font not taking effect.

Root causes found by inspecting IB native CSS (site/index.html, global
layer stripped):
1. IB sets font-family explicitly on most elements via CSS vars defined
   on body: var(--serif) x133, var(--disp) x113, var(--sys) x36,
   var(--svSerif) x26, var(--svZh) x13, var(--svSans) x7... v22 only
   forced font-family on body/.m/input/textarea/button/select, so all
   var-driven descendants kept the serif/display fonts (body !important
   does not override descendants' own rules). Fix: override the vars
   themselves under body.ib-font-pixel + .m descendants.
2. Font CSS/shards came from cdn.jsdelivr.net, unreliable from mainland
   China. Fix: self-host shards same-origin at /fonts/fusion-pixel/
   (deploy copies them into site/, apply-patch re-copies on rebuild).
Also: status line on the font card (loading/loaded/failed via
document.fonts.load), and periodic re-assert of the body class."""
import pathlib

SRC = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v25.js'
DST = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v26.js'
s = SRC.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, 'NOT FOUND: ' + old[:90]
    s = s.replace(old, new, n)

rep('/* ib-dmp-global v25 (v24 + draggable floating home widget card)',
    '/* ib-dmp-global v26 (v25 + pixel font fix: self-hosted + var override)')
rep('/* ---- ib-dash v25: quota + today-burn dashboard (ring float + floating card) ----',
    '/* ---- ib-dash v26: quota + today-burn dashboard (ring float + floating card) ----')

# --- ib-font section rewrite ---
old_font = s[s.index('/* ---- ib-font v22'):s.index('</script>')]
new_font = '''/* ---- ib-font v26: custom pixel font in Settings > 文字 ----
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
'''
s = s.replace(old_font, new_font, 1)
assert 'cdn.jsdelivr' not in s, 'CDN reference remains'
assert '/fonts/fusion-pixel/12/font.css' in s
DST.write_text(s)
print('built', DST, len(s))
