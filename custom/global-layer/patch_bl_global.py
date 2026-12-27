import pathlib

p = pathlib.Path("/srv/racknerd-telegram/ib-sync/apply-patch.py")
src = p.read_text()

# Remove the superseded ib-bl-global injection (closure-internal lab code
# cannot be driven from outside; patch the lab source directly instead).
import re
src, n = re.subn(r'BLG_JS = r"""(.*?)"""\n\n', '', src, count=1, flags=re.S)
print("BLG_JS removed:", n)
old_inj = "if 'id=\"ib-bl-global-js\"' not in html:\n    html = html.replace(\"</head>\", BLG_JS + \"\\n</head>\", 1)\n"
if old_inj in src:
    src = src.replace(old_inj, "", 1)

REPL = [
    # adjS + adjSet helper
    ("function adjS(){return TG()[ADJ_W]}",
     "function adjS(){return TG()[ADJ_W==='g'?'u':ADJ_W]}function adjSet(k,v){if(ADJ_W==='g'){TG().u[k]=v;TG().a[k]=v;if(k==='radius'){TG().u.r4=null;TG().a.r4=null}}else{var s=adjS();if(k==='radius'&&s.r4)s.r4=null;s[k]=v}}"),
    # slider write
    ("if(k==='gap')TG().c.gap=v;else{var s=adjS();if(k==='radius'&&s.r4)s.r4=null;s[k]=v}",
     "if(k==='gap')TG().c.gap=v;else adjSet(k,v)"),
    # color pick writes
    ("onLive:function(h){s[k]=h;adjLive()}",
     "onLive:function(h){adjSet(k,h);adjLive()}"),
    ("onCancel:function(){s[k]=orig;adjLive()}",
     "onCancel:function(){adjSet(k,orig);adjLive()}"),
    ("onPick:function(h){s[k]=h;adjLive();tgSave();adjRedraw()}",
     "onPick:function(h){adjSet(k,h);adjLive();tgSave();adjRedraw()}"),
    ("title:(S==='u'?'我方':'TA')+' · '+d[1]",
     "title:(S==='g'?'全局':S==='u'?'我方':'TA')+' · '+d[1]"),
    # color clear
    ("adjS()[x.getAttribute('data-adx')]=''",
     "adjSet(x.getAttribute('data-adx'),'')"),
    # who button: three segments
    ("<i'+(me?' class=\"on\"':'')+'>我方</i><i'+(me?'':' class=\"on\"')+'>TA</i></button>",
     "<i'+(ADJ_W==='u'?' class=\"on\"':'')+'>我方</i><i'+(ADJ_W==='a'?' class=\"on\"':'')+'>TA</i><i'+(ADJ_W==='g'?' class=\"on\"':'')+'>全局</i></button>"),
    # redraw toggle third segment
    ("if(ii[0])ii[0].classList.toggle('on',ADJ_W==='u');if(ii[1])ii[1].classList.toggle('on',ADJ_W==='a')",
     "if(ii[0])ii[0].classList.toggle('on',ADJ_W==='u');if(ii[1])ii[1].classList.toggle('on',ADJ_W==='a');if(ii[2])ii[2].classList.toggle('on',ADJ_W==='g')"),
    # who click: pick segment; entering global syncs shown side to the other
    ("if(w)w.onclick=function(){ADJ_W=ADJ_W==='u'?'a':'u';adjRedraw()};",
     "if(w)w.onclick=function(e){var i=e.target&&e.target.closest?e.target.closest('i'):null;var idx=i?Array.prototype.indexOf.call(w.querySelectorAll('i'),i):-1;var prev=ADJ_W;ADJ_W=idx===2?'g':idx===1?'a':'u';if(ADJ_W==='g'&&prev!=='g'){try{localStorage.setItem('ib_blg_snap',JSON.stringify(TG()))}catch(_e){}var f=prev==='a'?'a':'u',t=f==='u'?'a':'u';['bg','bg2','bc','tc','blur','sat','bgo','bga','radius','bw','bo','shadow','maxw','ts','px','py'].forEach(function(k){TG()[t][k]=TG()[f][k]});TG()[t].r4=null;adjLive();tgSave()}adjRedraw()};"),
    # who aria label
    ("function adjWhoL(){var me=ADJ_W==='u';return '现在调'+(me?'我方':' TA ')+'的气泡，点一下换成'+(me?' TA ':'我方')}",
     "function adjWhoL(){if(ADJ_W==='g')return '全局模式：调整同时应用到我方和 TA';var me=ADJ_W==='u';return '现在调'+(me?'我方':' TA ')+'的气泡，点「全局」可两边一起调'}"),
    # header note who
    ("{who:ADJ_W==='u'?'我方':'TA'}",
     "{who:ADJ_W==='g'?'全局（两边）':ADJ_W==='u'?'我方':'TA'}"),
    # color aria labels in global mode
    ("aria-label=\"'+(me?'我方':'TA')+' · '+d[1]+'\"",
     "aria-label=\"'+(ADJ_W==='g'?'全局':me?'我方':'TA')+' · '+d[1]+'\""),
    # global hint + restore-pre-global button
    ("var h='';/* 手机端 v878",
     "var h='';if(ADJ_W==='g')h+='<div style=\"font-size:.68rem;line-height:1.5;opacity:.75;margin:0 2px 8px;color:var(--acc,#3f74ad)\">全局已开：颜色与拉条的调整会同时应用到我方和 TA（相框与装饰仍各边独立）。点「我方」或「TA」退出全局。</div><div class=\"blx-sb\" style=\"margin:0 0 8px\"><button type=\"button\" data-blgundo=\"1\">恢复到开全局之前</button></div>';/* 手机端 v878"),
    # handle restore button in host click (next to dataset.undo handling)
    ("if(b.dataset.undo){if(r){if(TGS0){r.cfg=JSON.parse(JSON.stringify(TGS0));tgSave(true);edDraw();toast(CP.t_undone)}return}",
     "if(b.dataset.blgundo){var _sn=null;try{_sn=JSON.parse(localStorage.getItem('ib_blg_snap')||'null')}catch(_e){}if(!_sn){toast('没有开全局之前的存档');return}var _tg=TG();_tg.u=_sn.u;_tg.a=_sn.a;_tg.c=_sn.c;tgSave(true);edDraw();toast('已恢复到开全局之前');return}\n      if(b.dataset.undo){if(r){if(TGS0){r.cfg=JSON.parse(JSON.stringify(TGS0));tgSave(true);edDraw();toast(CP.t_undone)}return}"),
]

block = "\n# ib-bl-global v2: patch Bubble Lab source for a 全局 adjust mode\nBLG_REPL = " + repr(REPL) + "\nfor _old, _new in BLG_REPL:\n    if _old in html:\n        html = html.replace(_old, _new, 1)\n    else:\n        print('BLG repl missing:', _old[:60])\n"

if "BLG_REPL" not in src:
    anchor = "if 'id=\"ib-dmp-global-js\"' not in html:"
    assert anchor in src
    src = src.replace(anchor, block + "\n" + anchor, 1)
else:
    src, n = re.subn(r"BLG_REPL = \[.*?\]\n", lambda m: "BLG_REPL = " + repr(REPL) + "\n", src, count=1, flags=re.S)
    assert n == 1

src = src.replace("tc4b-fs4-dmp18-blg3", "tc4b-fs4-dmp18-blg4")
p.write_text(src)
print("bl-global v2 patch applied:", "adjSet" in src)
