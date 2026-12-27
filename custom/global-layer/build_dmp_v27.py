#!/usr/bin/env python3
"""Build dmp_global_v27.js from v26: bubble-lab preview text turned black.

Report (2026-12-26 15:14 screenshot): scheme 2 user side text color set to
#F2F7FF (near white), frame skin takes over bg/gradient/border, but the
lab preview's dark-blue user bubbles rendered black text.

Root cause (evidence from IB source on server + v26 code):
- IB _blCss(cfg,'#blx-cur ') emits `#blx-cur .m.user{...color:#F2F7FF
  !important}` for the preview, so the scheme color IS applied there.
- The only rule that can outrank it is our pairing fix:
  `body.dmp-fix-u #blx-cur .m.user{color:#1F2A38!important}` (extra body
  class wins specificity), plus the unscoped `body.dmp-fix-u .m.user`.
  Pink layer `.m` color has no ID scope and cannot override the scheme.
- dmp-fix-u got switched on wrongly because fixSide() sampled chat +
  lab preview + visual preview together against ONE intended text color,
  and intendedTextLum() read blx-cur-css first -- the UNWORN library
  scheme being edited (adjLive only updates preview when editing a
  library scheme; chat still wears the old scheme). Light chat bubble vs
  near-white intended color -> "bad pairing, light bg" -> dark ink forced
  everywhere, including the dark-framed lab preview.
- Frame bubbles make it worse: bg is transparent, color lives in the
  border-image SVG; frameFillLum only parsed fill= attrs, so a gradient
  frame (rect fill=url(#g), dark stop-colors, white sparkles) read as
  light/no fill and the sampler fell back to the light preview backdrop.

Fix v27:
1. Pairing correction applies to the chat surface only (#cv-msgs):
   bubfixCss selectors and fixSide sampling drop #blx-cur / #uv-bl-pv
   and the unscoped generic selector. Lab/visual previews are WYSIWYG
   and must show the scheme color as set.
2. intendedTextLum reads only worn-scheme CSS (ib-blpf-css per-TA,
   ib-bublab-css global, ui-user-css), never blx-cur-css (unworn scheme
   being edited in the lab).
3. frameFillLum also parses gradient stop-colors, so dark gradient
   frames are judged by their real fill in chat (generating bubble).
Chat fixes (segment sync, bold --tx alignment, pairing) unchanged."""
import pathlib

SRC = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v26.js'
DST = pathlib.Path.home() / 'workspace/ib-toolcards/dmp_global_v27.js'
s = SRC.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, 'NOT FOUND: ' + old[:100]
    s = s.replace(old, new, n)

rep('/* ib-dmp-global v26 (v25 + pixel font fix: self-hosted + var override)',
    '/* ib-dmp-global v27 (v26 + bubble-lab preview respects scheme text color)')
rep('/* ---- ib-dash v26: quota + today-burn dashboard (ring float + floating card) ----',
    '/* ---- ib-dash v27: quota + today-burn dashboard (ring float + floating card) ----')

# --- 1. bubfixCss: chat surface only, previews excluded ---
old_bub = """function bubfixCss(){
 /* v20: scheme color is !important under ID scopes (#blx-cur .m.ai,
    #conv .m.ai), so fix selectors carry matching ID scope to outrank it;
    .bs-seg carries its own copied color and needs its own rule. */
 var s='';
 s+='body.dmp-fix-a .m:not(.user),body.dmp-fix-a #cv-msgs .m:not(.user),body.dmp-fix-a #cv-msgs .m.bs-msg .bs-seg,body.dmp-fix-a #blx-cur .m.ai,body.dmp-fix-a #uv-bl-pv .m:not(.user){--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;color:#1F2A38!important;text-shadow:none!important}';
 s+='body.dmp-fix-a-dark .m:not(.user),body.dmp-fix-a-dark #cv-msgs .m:not(.user),body.dmp-fix-a-dark #cv-msgs .m.bs-msg .bs-seg,body.dmp-fix-a-dark #blx-cur .m.ai,body.dmp-fix-a-dark #uv-bl-pv .m:not(.user){--tx:#F4F8FD!important;--tx2:#C9D6E8!important;--tx3:#C9D6E8!important;color:#F4F8FD!important;text-shadow:none!important}';
 s+='body.dmp-fix-u .m.user,body.dmp-fix-u #cv-msgs .m.user,body.dmp-fix-u #cv-msgs .m.user.bs-msg .bs-seg,body.dmp-fix-u #blx-cur .m.user,body.dmp-fix-u #uv-bl-pv .m.user{--tx:#1F2A38!important;--tx2:#52627A!important;--tx3:#52627A!important;color:#1F2A38!important;text-shadow:none!important}';
 s+='body.dmp-fix-u-dark .m.user,body.dmp-fix-u-dark #cv-msgs .m.user,body.dmp-fix-u-dark #cv-msgs .m.user.bs-msg .bs-seg,body.dmp-fix-u-dark #blx-cur .m.user,body.dmp-fix-u-dark #uv-bl-pv .m.user{--tx:#F4F8FD!important;--tx2:#C9D6E8!important;--tx3:#C9D6E8!important;color:#F4F8FD!important;text-shadow:none!important}';
 return s;
}"""
new_bub = """function bubfixCss(){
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
}"""
rep(old_bub, new_bub)

# --- 2. fixSide sampling: chat only ---
rep("fixSide(['#cv-msgs .m.bs-msg .bs-seg','#cv-msgs .m:not(.user)','#blx-cur .m:not(.user)','#uv-bl-pv .m:not(.user)'],'dmp-fix-a','dmp-fix-a-dark',false,'a');",
    "fixSide(['#cv-msgs .m.bs-msg .bs-seg','#cv-msgs .m:not(.user)'],'dmp-fix-a','dmp-fix-a-dark',false,'a');")
rep("fixSide(['#cv-msgs .m.user.bs-msg .bs-seg','#cv-msgs .m.user','#blx-cur .m.user','#uv-bl-pv .m.user'],'dmp-fix-u','dmp-fix-u-dark',true,'u');",
    "fixSide(['#cv-msgs .m.user.bs-msg .bs-seg','#cv-msgs .m.user'],'dmp-fix-u','dmp-fix-u-dark',true,'u');")

# --- 3. intendedTextLum: worn scheme only, never the lab's unworn scheme ---
rep("var ids=['blx-cur-css','ib-bl-adj-css','ib-bl-bb-css','ib-bl-opt-css','ib-blpf-css','ib-bublab-css','ui-user-css'];",
    "/* v27: worn scheme only. blx-cur-css is the scheme being edited in\n     the lab (unworn while browsing the library); judging chat bubbles\n     by its text color flips the pairing fix wrongly. */\n  var ids=['ib-blpf-css','ib-bublab-css','ui-user-css'];")

# --- 4. frameFillLum: gradient stop-colors ---
rep("""  var fills=[],re=/fill\\s*[:=]\\s*"?([^";\\s>]+)/g,mm;
  while((mm=re.exec(svg))){var c=parseRGBA(mm[1]);if(c)fills.push(c)}
  if(!fills.length)return null;""",
    """  var fills=[],re=/fill\\s*[:=]\\s*"?([^";\\s>]+)/g,mm;
  while((mm=re.exec(svg))){var c=parseRGBA(mm[1]);if(c)fills.push(c)}
  var stops=[],sre=/stop-color\\s*[:=]\\s*"?([^";\\s>]+)/g,sm;
  while((sm=sre.exec(svg))){var sc=parseRGBA(sm[1]);if(sc)stops.push(sc)}
  if(!fills.length&&!stops.length)return null;""")
rep("""  if(!best)best=fills[0];
  return lum(compositeOver(best,base));""",
    """  /* v27: gradient frames paint via stop-colors (rect fill=url(#g));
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
  return lum(compositeOver(best,base));""")

assert '#blx-cur .m' not in s and '#uv-bl-pv .m:not' not in s.split('schemeSegCss')[0], 'preview still in pairing fix'
assert 'body.dmp-fix-u #cv-msgs .m.user' in s
assert 'stop-color' in s
assert 'ib-dash-wgt' in s and 'ib-font-set' in s and '/fonts/fusion-pixel/12/font.css' in s
DST.write_text(s)
print('built', DST, len(s))
