import pathlib, shutil, datetime
p = pathlib.Path("/srv/racknerd-telegram/ib-sync/apply-patch.py")
s = p.read_text(encoding="utf-8")
bak = p.with_name("apply-patch.py.bak-20261226-pretc5")
if not bak.exists():
    shutil.copy2(p, bak)

# 1) strip loop: only conversation-list previews, never chat rows (was eating markers)
old = "var all=document.querySelectorAll('#cv-msgs .mrow, #conv-list .cv-row, .chat-row, .conv-row');"
new = "var all=document.querySelectorAll('#conv-list .cv-row, .chat-row, .conv-row');"
assert old in s; s = s.replace(old, new, 1)

# 2) deferred wrapper install + observer retry + periodic rescan (tc script runs in <head>,
#    native thinkWrapEl/mdRenderHtml are defined later in body, wrappers never installed)
old_wrap = """var _tcOrigThinkWrap=window.thinkWrapEl;
if(typeof _tcOrigThinkWrap==='function'&&!_tcOrigThinkWrap._tcWrapped){
 var wrappedTw=function(txt,open){var w=_tcOrigThinkWrap(txt,open);try{var b=w.querySelector('.think-b');if(b)_tcTransformThink(b)}catch(e){}return w};
 wrappedTw._tcWrapped=true;window.thinkWrapEl=wrappedTw;
}"""
new_wrap = """function _tcInstallThinkWrap(){
 var orig=window.thinkWrapEl;
 if(typeof orig!=='function'||orig._tcWrapped)return typeof orig==='function';
 var wrappedTw=function(txt,open){var w=orig(txt,open);try{var b=w.querySelector('.think-b');if(b)_tcTransformThink(b)}catch(e){}return w};
 wrappedTw._tcWrapped=true;window.thinkWrapEl=wrappedTw;return true;
}
_tcInstallThinkWrap();"""
assert old_wrap in s; s = s.replace(old_wrap, new_wrap, 1)

old_obs = """function _tcObserve(){
 var host=document.getElementById('cv-msgs');if(!host)return;
 var obs=new MutationObserver(function(){if(_tcObsTimer)return;_tcObsTimer=setTimeout(function(){_tcObsTimer=null;_tcScan()},60)});
 obs.observe(host,{childList:true,subtree:true,characterData:true});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_tcObserve);else _tcObserve();"""
new_obs = """var _tcObsOn=false;
function _tcObserve(){
 if(_tcObsOn)return true;
 var host=document.getElementById('cv-msgs');if(!host)return false;
 var obs=new MutationObserver(function(){if(_tcObsTimer)return;_tcObsTimer=setTimeout(function(){_tcObsTimer=null;_tcScan()},60)});
 obs.observe(host,{childList:true,subtree:true,characterData:true});
 _tcObsOn=true;_tcScan();return true;
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_tcObserve);else _tcObserve();
var _tcBootTries=0;
var _tcBootTimer=setInterval(function(){
 _tcBootTries++;
 var a=_tcInstallThinkWrap(),b=_tcInstallMd(),c=_tcObserve();
 if((a&&b&&c)||_tcBootTries>40)clearInterval(_tcBootTimer);
},500);
setInterval(function(){try{_tcScan()}catch(e){}},2000);"""
assert old_obs in s; s = s.replace(old_obs, new_obs, 1)

# 3) mdRenderHtml wrapper -> installable function (same late-definition problem)
old_md = """var _tcOrigMd=window.mdRenderHtml;
if(typeof _tcOrigMd==='function'&&!_tcOrigMd._tcWrapped){
 var wrappedMd=function(text,partial){"""
new_md = """function _tcInstallMd(){
 var _tcOrigMd=window.mdRenderHtml;
 if(typeof _tcOrigMd!=='function')return false;
 if(_tcOrigMd._tcWrapped)return true;
 var wrappedMd=function(text,partial){"""
assert old_md in s; s = s.replace(old_md, new_md, 1)

old_md_end = """ wrappedMd._tcWrapped=true;window.mdRenderHtml=wrappedMd;
 document.addEventListener('click',function(e){var el=e.target&&e.target.closest?e.target.closest('.tc-line'):null;if(!el)return;var d=el.nextElementSibling;if(d&&d.classList.contains('tc-det')){d.hidden=!d.hidden;el.setAttribute('aria-expanded',d.hidden?'false':'true')}});
}"""
new_md_end = """ wrappedMd._tcWrapped=true;window.mdRenderHtml=wrappedMd;
 if(!window._tcClickBound){window._tcClickBound=1;document.addEventListener('click',function(e){var el=e.target&&e.target.closest?e.target.closest('.tc-line'):null;if(!el)return;var d=el.nextElementSibling;if(d&&d.classList.contains('tc-det')){d.hidden=!d.hidden;el.setAttribute('aria-expanded',d.hidden?'false':'true')}})}
 return true;
}
_tcInstallMd();"""
assert old_md_end in s; s = s.replace(old_md_end, new_md_end, 1)

# 4) SW cache bump tc4b -> tc5 (force phones to pull new index)
assert "tc4b-fs4-dmp27" in s
s = s.replace("tc4b-fs4-dmp27", "tc5-fs4-dmp27")

p.write_text(s, encoding="utf-8")
print("patched ok, backup:", bak)
