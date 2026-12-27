import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()

# bump SW cache
s = s.replace('ib-cache-v7-sync1-img1-tc2', 'ib-cache-v8-sync1-img1-tc2-fs1')

anchor = 'idx.write_text(html, encoding="utf-8")'
assert anchor in s

inject = r'''
# ---- ib-filesend v1: send audio / binary files to veyan adapter ----
def _fsrep(old, new, tag):
    global html
    assert old in html, 'filesend anchor missing: ' + tag
    html = html.replace(old, new, 1)

# A menu item
_fsrep(
    "_it.push({label:'发送文件（文本类）',fn:()=>{if(_pendFiles.length>=8){toast('一次最多 8 个文件');return}document.getElementById('chat-doc-file').click()}});",
    "_it.push({label:'发送文件（文本类）',fn:()=>{if(_pendFiles.length>=8){toast('一次最多 8 个文件');return}document.getElementById('chat-doc-file').click()}});\n  _it.push({label:'发送音频 / 文件',fn:()=>{if(window._ibFileSendPick)_ibFileSendPick()}});",
    'menu')
# B send guard
_fsrep(
    "if(!t&&!_pendImgs.length&&!_pendFiles.length&&!window._ibPendStk&&!window._ibFwdPend){if(_burstWaitM())",
    "if(!t&&!_pendImgs.length&&!_pendFiles.length&&!window._ibPendStk&&!window._ibFwdPend&&!(window._pendAudios&&_pendAudios.length)&&!(window._pendBinFiles&&_pendBinFiles.length)){if(_burstWaitM())",
    'guard')
# C um build
_fsrep(
    "if(_pendFiles.length)um.files=_pendFiles.map(f=>({fileId:f.fileId,name:f.name,size:f.size,text:f.text}));",
    "if(_pendFiles.length)um.files=_pendFiles.map(f=>({fileId:f.fileId,name:f.name,size:f.size,text:f.text}));\n  if(window._pendAudios&&_pendAudios.length)um.audios=_pendAudios.map(a=>({name:a.name,size:a.size,data:a.data,format:a.format}));\n  if(window._pendBinFiles&&_pendBinFiles.length)um.binFiles=_pendBinFiles.map(f=>({name:f.name,size:f.size,data:f.data}));",
    'um')
# D reset pendings
_fsrep(
    "_pendImgs=[];_pendFiles=[];_pendLink=null;window._ibPendStk=null;drawAttach();",
    "_pendImgs=[];_pendFiles=[];_pendLink=null;window._ibPendStk=null;window._pendAudios=[];window._pendBinFiles=[];drawAttach();",
    'reset')
# E buildHist placeholders
_fsrep(
    "if(m.role==='user'&&Array.isArray(m.files)&&m.files.length){",
    "if(m.role==='user'&&Array.isArray(m.audios)&&m.audios.length){m.audios.forEach(a=>{c+=(c?'\\n\\n':'')+'[音频文件：'+(a.name||'音频')+']'});}\n    if(m.role==='user'&&Array.isArray(m.binFiles)&&m.binFiles.length){m.binFiles.forEach(f=>{c+=(c?'\\n\\n':'')+'[文件：'+(f.name||'文件')+']'});}\n    if(m.role==='user'&&Array.isArray(m.files)&&m.files.length){",
    'hist-placeholder')
# F skip-empty
_fsrep(
    "if(!c&&!imgs.length&&!_mj9.length)return;",
    "if(!c&&!imgs.length&&!_mj9.length&&!(m.audios&&m.audios.length)&&!(m.binFiles&&m.binFiles.length))return;",
    'skip-empty')
# G1 gap push
_fsrep(
    "out.push({role:r,content:c||'（图片）',images:imgs,id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined})}",
    "out.push({role:r,content:c||'（图片）',images:imgs,audios:_fsAudios(m,cfg),binFiles:_fsBin(m,cfg),id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined})}",
    'gap-push')
# G2 merge branch
_fsrep(
    "if(_mj9.length)out[out.length-1].images=(out[out.length-1].images||[]).concat(_mj9)}",
    "if(_mj9.length)out[out.length-1].images=(out[out.length-1].images||[]).concat(_mj9);var _fa=_fsAudios(m,cfg);if(_fa.length)out[out.length-1].audios=(out[out.length-1].audios||[]).concat(_fa);var _fb=_fsBin(m,cfg);if(_fb.length)out[out.length-1].binFiles=(out[out.length-1].binFiles||[]).concat(_fb)}",
    'merge')
# G3 else push
_fsrep(
    "else out.push({role:r,content:c||'（图片）',images:_mj9.length?imgs.concat(_mj9):imgs,id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined});",
    "else out.push({role:r,content:c||'（图片）',images:_mj9.length?imgs.concat(_mj9):imgs,audios:_fsAudios(m,cfg),binFiles:_fsBin(m,cfg),id:m.id,sent:(typeof m.sent==='string')?m.sent:undefined,_eph:_ep9||undefined});",
    'else-push')
# H1 _histFor early return
_fsrep(
    "if(!imgs.length&&!_dc9.length){",
    "if(!imgs.length&&!_dc9.length&&!(m.audios&&m.audios.length)&&!(m.binFiles&&m.binFiles.length)){",
    'histfor-early')
# H2 openai parts
_fsrep(
    "const c=imgs.map(u=>({type:'image_url',image_url:{url:u}}));\n    c.push({type:'text',text:m.content});",
    "const c=imgs.map(u=>({type:'image_url',image_url:{url:u}}));\n    (m.audios||[]).forEach(a=>c.push({type:'input_audio',input_audio:{data:a.data,format:a.format||'mp3'},name:a.name||''}));\n    (m.binFiles||[]).forEach(f=>c.push({type:'file',file:{filename:f.name||'file',file_data:f.data}}));\n    c.push({type:'text',text:m.content});",
    'histfor-parts')
# I render audios/binFiles before text-files block
_fsrep(
    "if(Array.isArray(m.files)&&m.files.length){\n    inner+='<div class=\"m-files\">'",
    "if(Array.isArray(m.audios)&&m.audios.length){inner+='<div class=\"m-audios\">'+m.audios.map(a=>'<div class=\"m-audio\"><div class=\"m-audio-name\">'+esc(a.name||'音频')+'</div><audio controls preload=\"metadata\" src=\"'+String(a.data||'').replace(/\"/g,'&quot;')+'\"></audio></div>').join('')+'</div>'}\n  if(Array.isArray(m.binFiles)&&m.binFiles.length){inner+='<div class=\"m-files\">'+m.binFiles.map(f=>'<a class=\"m-file\" href=\"'+String(f.data||'').replace(/\"/g,'&quot;')+'\" download=\"'+esc(f.name||'file')+'\">'+esc(f.name||'文件')+'</a>').join('')+'</div>'}\n  if(Array.isArray(m.files)&&m.files.length){\n    inner+='<div class=\"m-files\">'",
    'render')
# K send-button want()
_fsrep(
    "return !!(String(t9.value||'').trim()||_pendImgs.length||_pendFiles.length||window._ibPendStk||window._ibFwdPend)}catch(e){return false}}",
    "return !!(String(t9.value||'').trim()||_pendImgs.length||_pendFiles.length||window._ibPendStk||window._ibFwdPend||(window._pendAudios&&_pendAudios.length)||(window._pendBinFiles&&_pendBinFiles.length))}catch(e){return false}}",
    'want')

FS_CSS = """<style id="ib-filesend-css">
.m-audios{display:flex;flex-direction:column;gap:6px;margin:4px 0}
.m-audio{background:rgba(120,155,210,.10);border:1px solid var(--think-line,rgba(120,155,210,.4));border-radius:10px;padding:7px 10px;max-width:100%}
.m-audio-name{font-size:.78rem;font-weight:600;color:var(--think,#51678f);margin-bottom:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.m-audio audio{width:100%;height:34px;display:block}
.att-thumb.fs-chip{width:auto;height:auto;padding:5px 9px;font-size:.74rem;color:var(--think,#51678f);background:rgba(120,155,210,.10);border:1px solid var(--think-line,rgba(120,155,210,.4));border-radius:9px;position:relative}
</style>"""
if 'id="ib-filesend-css"' not in html:
    html = html.replace("</head>", FS_CSS + "\n</head>", 1)

FS_JS = r"""<script id="ib-filesend-js">
/* ib-filesend v1: pick audio/binary files, stage them, hand to sendMsg via um.audios/um.binFiles */
(function(){
  window._pendAudios=window._pendAudios||[];
  window._pendBinFiles=window._pendBinFiles||[];
  var MAX=10*1024*1024, MAXN=3;
  var AUDIO_EXT={mp3:1,m4a:1,wav:1,ogg:1,oga:1,opus:1,flac:1,aac:1,amr:1,webm:1,mp4:1,aif:1,aiff:1,caf:1,3gp:1,3gpp:1,mpga:1,mpeg:1};
  function extOf(n){var m=String(n||'').toLowerCase().match(/\.([a-z0-9]+)$/);return m?m[1]:''}
  function fmtOf(f){var e=extOf(f.name);if(e==='mp4')return 'm4a';if(e==='oga')return 'ogg';if(e==='mpga'||e==='mpeg')return 'mp3';return e||'mp3'}
  function isAudio(f){return (f.type&&f.type.indexOf('audio/')===0)||!!AUDIO_EXT[extOf(f.name)]}
  window._fsAudios=function(m,cfg){try{if(!cfg||String(cfg.endpoint||'').indexOf('ib.sylviacc.xyz')<0)return[];return Array.isArray(m.audios)?m.audios:[]}catch(e){return[]}};
  window._fsBin=function(m,cfg){try{if(!cfg||String(cfg.endpoint||'').indexOf('ib.sylviacc.xyz')<0)return[];return Array.isArray(m.binFiles)?m.binFiles:[]}catch(e){return[]}};
  var input=null;
  function ensureInput(){
    if(input)return input;
    input=document.createElement('input');input.type='file';input.multiple=true;input.hidden=true;
    input.accept='audio/*,.mp3,.m4a,.wav,.ogg,.opus,.flac,.aac,.amr,.webm,.aif,.aiff,.caf,.pdf,.zip,.rar,.7z,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.epub,.mobi,.mp4,.mov,.md,.markdown,.mdx,.txt,.text,.json,.jsonc,.csv,.tsv,.log,.rst,.org,.tex,.xml,.html,.htm,.css,.js,.ts,.py,.yaml,.yml,.toml,.ini,.sh,.srt,.lrc';
    input.addEventListener('change',async function(){
      var files=Array.from(input.files||[]);input.value='';
      for(var i=0;i<files.length;i++){
        var f=files[i];
        if(window._pendAudios.length+window._pendBinFiles.length>=MAXN){if(window.toast)toast('一次最多 '+MAXN+' 个音频/文件');break}
        if(f.size>MAX){if(window.toast)toast(f.name+'：超过 10MB，发不了');continue}
        var data=await new Promise(function(res){var fr=new FileReader();fr.onload=function(){res(String(fr.result||''))};fr.onerror=function(){res('')};fr.readAsDataURL(f)});
        if(!data){if(window.toast)toast(f.name+'：读取失败');continue}
        if(isAudio(f))window._pendAudios.push({name:f.name,size:f.size,data:data,format:fmtOf(f)});
        else window._pendBinFiles.push({name:f.name,size:f.size,data:data});
      }
      if(window.drawAttach)drawAttach();
    });
    document.body.appendChild(input);
    return input;
  }
  window._ibFileSendPick=function(){ensureInput().click()};
  function chip(label,onx){
    var t=document.createElement('div');t.className='att-thumb fs-chip';
    var s=document.createElement('span');s.textContent=label;t.appendChild(s);
    var x=document.createElement('div');x.className='att-x';x.textContent='✕';
    x.addEventListener('click',function(){onx();if(window.drawAttach)drawAttach()});
    t.appendChild(x);return t;
  }
  function drawChips(){
    var strip=document.getElementById('cv-attach-strip');if(!strip)return;
    window._pendAudios.forEach(function(a,i){strip.appendChild(chip('🎵 '+a.name,function(){window._pendAudios.splice(i,1)}))});
    window._pendBinFiles.forEach(function(f,i){strip.appendChild(chip('📄 '+f.name,function(){window._pendBinFiles.splice(i,1)}))});
    if(window._pendAudios.length||window._pendBinFiles.length)strip.classList.add('show');
  }
  function _install(){
    if(typeof drawAttach!=='function'||drawAttach._fsWrapped)return;
    var _od=drawAttach;
    var w=function(){_od();drawChips()};
    w._fsWrapped=true;drawAttach=w;
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',_install);else _install();
  setTimeout(_install,500);setTimeout(_install,2000);
})();
</script>"""
if 'id="ib-filesend-js"' not in html:
    html = html.replace("</head>", FS_JS + "\n</head>", 1)

'''
s = s.replace(anchor, inject + anchor, 1)
p.write_text(s)
print('apply-patch.py updated')
