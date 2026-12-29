#!/usr/bin/env python3
"""Build dmp_global_v32.js from v31: frame skin dark fill overrides the
user's bright bubble bg; chat text flipped dark on the dark frame.

Evidence (2026-12-29 16:10 screenshots): per-TA assignment is follow-global
both sides. Lab (bright theme, scheme 4, editing TA): preview TA bubble
dark-teal bg + white text; cards bg/gradient/border = frame-skin takeover,
text #F2F7FF, bg swatches pale (her bright bg IS stored). Chat: dark-teal
bg + dark unreadable text.

Root causes (IB _blCss + v31 code):
A. Frame skin: _blCss emits background:<her bg> then, when frame.on,
   background:transparent + border-image:url(svg) slice fill / w stretch.
   The `fill` keyword paints the SVG centre over the whole bubble, so the
   frame's own dark-teal fill replaces her bright bg everywhere (lab too);
   adjWhy() disables the bg cards while a frame is on, so she cannot win
   it back from the UI.
B. Pairing flip: frameFillLum regexes only accepted fill="..." / fill:...
   with double quotes. Frame SVGs using single-quoted attrs parse to no
   fills -> effBgLum falls back to the light page backdrop -> intended
   white text vs judged-light bg -> dmp-fix-a forces dark ink in chat.
   Lab preview is excluded from pairing (v27), hence white there.

Fix v32:
1. frameBgCss(): parse worn scheme css (ib-bublab-css/ib-blpf-css) and lab
   css (blx-cur-css); when a side has an explicit LIGHT bg but a DARK frame
   fill, emit overrides restoring her bg and dropping `fill` from
   border-image (frame keeps border/corner art, centre = her bg), in chat,
   segmented bubbles, lab and visual preview. Light scheme text on the
   restored light bg gets dark ink in the same override (chat pairing
   would do it anyway; lab must match). Scheme values untouched.
2. frameFillLum quote-tolerant (single quotes too).
3. Unparseable frame svg -> effBgLum returns null and fixSide makes no
   verdict (trusts scheme text color) instead of guessing light backdrop.
"""
import pathlib

HERE = pathlib.Path(__file__).parent
SRC = HERE / 'dmp_global_v31.js'
DST = HERE / 'dmp_global_v32.js'
s = SRC.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, 'NOT FOUND: ' + old[:100]
    s = s.replace(old, new, n)

rep('/* ib-dmp-global v31 (v30 + bubble scheme stale-css fix:',
    '/* ib-dmp-global v32 (v31 + frame-skin bg restore: dark frame fill no longer overrides explicit bright scheme bg (border-image fill dropped, frame keeps border art), frameFillLum single-quote tolerant, unparseable frame makes no pairing verdict; v31 bubble scheme stale-css fix:')
rep('/* ---- ib-dash v31:', '/* ---- ib-dash v32:')

# --- B1: quote-tolerant frame parsing ---
rep(r"""var fills=[],re=/fill\s*[:=]\s*"?([^";\s>]+)/g,mm;""",
    r"""var fills=[],re=/fill\s*[:=]\s*["']?([^"';\s>]+)/g,mm;""")
rep(r"""var stops=[],sre=/stop-color\s*[:=]\s*"?([^";\s>]+)/g,sm;""",
    r"""var stops=[],sre=/stop-color\s*[:=]\s*["']?([^"';\s>]+)/g,sm;""")
rep(r"""var tag=tm[0],fm=/fill\s*[:=]\s*"?([^";\s>]+)/.exec(tag);""",
    r"""var tag=tm[0],fm=/fill\s*[:=]\s*["']?([^"';\s>]+)/.exec(tag);""")

# --- B2: unparseable frame -> no verdict, never light-backdrop guess ---
rep("""  var fl=frameFillLum(cs,base);
  if(fl!==null)return fl;""",
    """  var fl=frameFillLum(cs,base);
  if(fl!==null)return fl;
  /* v32: frame skin present but its fill could not be parsed -- return
     null (no verdict) rather than falling back to the light backdrop,
     which flipped white scheme text to dark ink on dark frames. */
  if(/data:image\\/svg/.test(cs.borderImageSource||''))return null;""")
rep(""" for(var j=0;j<els.length;j++){
  var lb=effBgLum(els[j]);
  if(Math.abs(lt-lb)<0.35){bad=lb;break}
 }""",
    """ for(var j=0;j<els.length;j++){
  var lb=effBgLum(els[j]);
  if(lb===null)continue;
  if(Math.abs(lt-lb)<0.35){bad=lb;break}
 }""")
rep(""" if(bad===null){
  var lb0=effBgLum(els[0]);""",
    """ if(bad===null){
  var lb0=effBgLum(els[0]);
  if(lb0===null){body.classList.remove(clsL);body.classList.remove(clsD);fixLatch[key]=null;return}""")

# --- A: frameBgCss + integration into schemeSegCss ---
frame_fn = r'''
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
'''
rep('function schemeSegCss(){', frame_fn + 'function schemeSegCss(){')

rep("""  if(tc.user)out+='#cv-msgs .m.user,#uv-bl-pv .m.user{--tx:'+tc.user+'!important;--tx2:'+tc.user+'!important;--tx3:'+tc.user+'!important}';
  return out+'#cv-msgs .m.bs-msg{padding:0!important;border-width:0!important;background:none!important;box-shadow:none!important}';""",
    """  if(tc.user)out+='#cv-msgs .m.user,#uv-bl-pv .m.user{--tx:'+tc.user+'!important;--tx2:'+tc.user+'!important;--tx3:'+tc.user+'!important}';
  /* v32: restore explicit bright bg under dark frame skins (chat + visual
     preview from worn scheme; lab preview from the scheme being edited). */
  out+=frameBgCss(txt,{ai:['#cv-msgs .m:not(.user)','#cv-msgs .m.bs-msg .bs-seg','#uv-bl-pv .m:not(.user)'],user:['#cv-msgs .m.user','#cv-msgs .m.user.bs-msg .bs-seg','#uv-bl-pv .m.user']});
  var lab=document.getElementById('blx-cur-css');
  if(lab&&lab.textContent)out+=frameBgCss(lab.textContent,{ai:['#blx-cur .m.ai'],user:['#blx-cur .m.user']});
  return out+'#cv-msgs .m.bs-msg{padding:0!important;border-width:0!important;background:none!important;box-shadow:none!important}';""")

# schemeSegCss early-return when no worn css would skip lab override
rep("""  if(!txt.trim())return'';""",
    """  if(!txt.trim()){
   var lab0=document.getElementById('blx-cur-css');
   return (lab0&&lab0.textContent)?frameBgCss(lab0.textContent,{ai:['#blx-cur .m.ai'],user:['#blx-cur .m.user']}):'';
  }""")

assert 'ib-dmp-global v32' in s and 'frameBgCss' in s and 'svgFillLum' in s
assert "fill\\s*[:=]\\s*[\"']?" in s
assert 'fiveHourInfo' in s and 'window._pfApply(_activeCfg.id)' in s and 'fixLatch' in s
DST.write_text(s)
pathlib.Path.home().joinpath('workspace/ib-toolcards/dmp_global_v32.js').write_text(s)
print('built', DST, len(s))
