"""Run after other patches: python3 custom/apply-search.py /path/to/staged/site
Rollback: rebuild without this step. Local-only chat search and stack gallery.
"""
import sys
from pathlib import Path

site = Path(sys.argv[1])
page, sw = site/'index.html', site/'ib-sw.js'
html = page.read_text()
worker = sw.read_text()
if 'id="ib-search-v1"' in html:
    sys.exit('Already patched')

def sub(old, new):
    global html
    if html.count(old) != 1:
        raise ValueError('Missing or ambiguous anchor: '+old[:70])
    html = html.replace(old, new)

html=html.replace('</head>', '''<style id="ib-search-v1">
#cv-msgs .ib-hit{display:block;flex:none;box-sizing:border-box;text-align:left;white-space:normal;
 width:100%;padding:12px;margin:4px 0;background:var(--cardOn,color-mix(in srgb,currentColor 7%,transparent));color:inherit;
 border:1px solid var(--cardLine,color-mix(in srgb,currentColor 25%,transparent));border-radius:14px;font:inherit;line-height:1.55;overflow-wrap:anywhere}
.ib-hit small{display:block;opacity:.85;margin-bottom:5px}
.ib-hit mark{color:inherit;font-weight:bold;text-decoration:underline;background:color-mix(in srgb,currentColor 16%,transparent)}
#imgview.ib-gallery{touch-action:pinch-zoom}
#imgview .ib-nav{position:absolute;bottom:max(5vh,env(safe-area-inset-bottom));display:flex;
 align-items:center;background:Canvas;color:CanvasText;border-radius:30px;gap:12px;font:16px system-ui}
.ib-nav button{width:48px;height:48px;font-size:26px;background:transparent;color:inherit;border:none}
.ib-nav button:disabled{opacity:.35}
</style></head>''',1)
sub('async function openConv(cfg,thread){',"""async function openConv(cfg,thread){
  clearTimeout(_schT);++ibSearchSeq;_chatQ='';
  if($('tp-search'))$('tp-search').value='';""")
sub('function _schSched(q){clearTimeout(_schT);', 'function _schSched(q){++ibSearchSeq;clearTimeout(_schT);')
sub('async function searchChatM(q){',r'''
var ibSearchSeq=0;
async function searchChatM(q){
  const cfg=_activeCfg,host=convEl('cv-msgs');
  if(!cfg||!host)return;
  if(cfg._group)return ibGroupSearch(q);
  const seq=_convSeq,token=++ibSearchSeq;
  const current=()=>seq===_convSeq&&token===ibSearchSeq&&cfg===_activeCfg;
  q=(q||'').trim();
  if(!q){if(_chatQ||host.querySelector('.sch-mark'))await openConv(cfg,_activeThread);return}
  _chatQ=q;
  const threads=new Map(_threads.filter(t=>t.friendId===cfg.id&&!_thrIncogM(t)).map(t=>[t.id,t]));
  const needle=new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'iu');
  const hits=[];
  let count=0;
  const marker=document.createElement('i');
  marker.hidden=true;marker.className='sch-mark';
  try{_ibBfReset()}catch(e){}
  host.replaceChildren(marker,'正在搜索…');
  try{
    await _dbEachByFriend(cfg.id,x=>{
      if(!current()||!x.id||!x.content||(x.threadId&&!threads.has(x.threadId)))return;
      const body=String(x.content),match=needle.exec(body);
      if(!match)return;
      count++;
      const ts=x.timestamp||0;
      if(hits.length===100&&hits[99].ts>ts)return;
      const i=match.index,j=i+match[0].length;
      const left=Array.from(body.slice(Math.max(0,i-52),i)).slice(-25).join('');
      const right=Array.from(body.slice(j,j+52)).slice(0,25).join('');
      const hit={id:x.id,tid:x.threadId,ts,user:x.role==='user'&&x.snap!=='ai',
        before:(i>left.length?'…':'')+left,word:match[0],after:right+(j+right.length<body.length?'…':'')};
      let at=hits.length;
      while(at&&hits[at-1].ts<=ts)at--;
      hits.splice(at,0,hit);
      if(hits.length>100)hits.pop();
    });
  }catch(e){if(current())host.replaceChildren(marker,'搜索失败，请重试');return}
  if(!current())return;
  const list=document.createElement('div');
  list.style.flex='none';
  if(!count)list.textContent='没有找到匹配的消息';
  if(count>100)list.textContent='共 '+count+' 条，只显示最近 100 条';
  for(const h of hits){
    const t=threads.get(h.tid);
    if(h.tid&&(!t||_thrIncogM(t)))continue;
    const row=document.createElement('button'),meta=document.createElement('small'),mark=document.createElement('mark');
    row.type='button';row.className='ib-hit';
    meta.textContent=(t?'# '+t.name:'主线对话')+' · '+(h.user?'我':'TA')+' · '+_srchWhenM(h.ts);
    mark.textContent=h.word;
    row.append(meta,h.before,mark,h.after);
    row.onclick=async()=>{
      if(!current())return;
      if(_sendKeys.has(_keyOf(cfg.id,h.tid||'')))return toast('等这轮回复结束再跳');
      if(h.tid){
        const fresh=await dbGetAll('chatThreads').catch(()=>[]);
        if(!current())return;
        const target=fresh.find(a=>a.id===h.tid&&a.friendId===cfg.id&&!_thrIncogM(a));
        if(!target)return toast('话题不可用');
        await jump(target);
      }else await jump(null);
      async function jump(target){
        tpClose();
        const opening=openConv(cfg,target),ticket=_convSeq,version=ibSearchSeq;
        await opening;
        if(ticket===_convSeq&&version===ibSearchSeq&&cfg===_activeCfg)
          await _cvJumpDayM(ymd(new Date(h.ts)),h.id);
      }
    };
    list.append(row);
  }
  host.replaceChildren(marker,list);
  host.scrollTop=0;
}
async function ibGroupSearch(q){''')

sub('async function _cvJumpDayM(k){','async function _cvJumpDayM(k,anchor){')
sub("try{pg=await _dbPageFromM(cfg.id,'msg_'+T0,PAGE,tid,false)}catch(e){}", """
  let older=null;
  try{
    if(anchor){
      const [prev,next]=await Promise.all([dbPageByFriend(cfg.id,anchor,PAGE,tid),
        _dbPageFromM(cfg.id,anchor,PAGE+1,tid,false)]);
      if(next.items[0]?.id===anchor){
        older=prev;pg=next;pg.items=prev.items.concat(next.items);
      }
    }else pg=await _dbPageFromM(cfg.id,'msg_'+T0,PAGE,tid,false);
  }catch(e){}""")
sub("toast('那天之后没有消息')","toast(anchor?'消息不可用':'那天之后没有消息')")
sub('_before=pg.items[0].id;_more=true;', '_before=pg.items[0].id;_more=older?older.more:true;')
sub("first=pg.items.find(m=>(m.timestamp||0)>=T0)||pg.items[0]", """first=anchor?pg.items[older.items.length]:pg.items.find(m=>(m.timestamp||0)>=T0)||pg.items[0];
  const findRow=()=>Array.from(box.querySelectorAll('[data-id]')).find(el=>el.dataset.id===String(first.id))""")
selector="""box.querySelector('.m[data-id="'+first.id+'"]')"""
sub('const el='+selector,'const el=findRow()')
sub('const hl='+selector,'const hl=findRow()')

sub('function _stkBuildM(ig,isUser){',r'''
var ibGalleryRun=0;
function ibGallery(ig,index){
  const box=$('imgview'),img=$('imgview-img'),run=++ibGalleryRun;
  const sources=Array.from(ig.querySelectorAll('img'),el=>el.getAttribute('src'));
  if(!sources[index])return;
  const controller=new AbortController(),signal=controller.signal;
  const nav=document.createElement('div');
  nav.className='ib-nav';
  nav.innerHTML='<button aria-label="上一张">‹</button><span></span><button aria-label="下一张">›</button>';
  const [prev,label,next]=nav.children;
  let valid=[],pos=0,start=null,ignore=false;
  function clean(){
    observer.disconnect();controller.abort();nav.remove();box.classList.remove('ib-gallery');
  }
  const observer=new MutationObserver(()=>{
    if(!box.classList.contains('show')||run!==ibGalleryRun)clean();
  });
  img.src=sources[index];box.classList.add('show','ib-gallery');
  observer.observe(box,{attributes:true,attributeFilter:['class']});
  function move(delta){
    if(!valid.length)return;
    pos=Math.min(valid.length-1,Math.max(0,pos+delta));
    if(img.getAttribute('src')!==valid[pos].src)img.src=valid[pos].src;
    label.textContent=(pos+1)+' / '+valid.length;
    prev.disabled=!pos;next.disabled=pos===valid.length-1;
  }
  nav.onclick=e=>e.stopPropagation();
  prev.onclick=()=>move(-1);next.onclick=()=>move(1);
  document.addEventListener('keydown',e=>{
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();e.stopPropagation();move(e.key==='ArrowLeft'?-1:1);
    }
  },{signal,capture:true});
  box.addEventListener('pointerdown',e=>{
    ignore=false;start=e.isPrimary&&!nav.contains(e.target)?e:null;
  },{signal});
  box.addEventListener('pointercancel',()=>{start=null},{signal});
  box.addEventListener('pointerup',e=>{
    if(!start||start.pointerId!==e.pointerId)return;
    const dx=e.clientX-start.clientX,dy=e.clientY-start.clientY;
    start=null;ignore=Math.hypot(dx,dy)>10;
    if(Math.abs(dx)>Math.max(38,Math.abs(dy)*1.3))move(dx<0?1:-1);
  },{signal});
  box.addEventListener('click',e=>{
    if(ignore){ignore=false;e.stopImmediatePropagation();e.preventDefault()}
  },{capture:true,signal});
  Promise.all(sources.map(async(src,i)=>{
    if(!src)return null;
    const pic=new Image();pic.src=src;
    try{await pic.decode();return {src,i,pic}}catch(e){return null}
  })).then(items=>{
    if(signal.aborted||run!==ibGalleryRun)return;
    valid=items.filter(Boolean);
    if(!valid.length){box.classList.remove('show');return}
    pos=Math.max(0,valid.findIndex(x=>x.i===index));
    move(0);
    if(valid.length>1)box.append(nav);
    else clean();
  });
}
function _stkBuildM(ig,isUser){
  ig.addEventListener('click',e=>{
    const i=Array.from(ig.querySelectorAll('img')).indexOf(e.target);
    if(i<0)return;
    e.stopImmediatePropagation();ibGallery(ig,i);
  },true);
''')
sub("if(im&&v){v.src=im.getAttribute('src');document.getElementById('imgview').classList.add('show')}",
    "if(im&&v)ibGallery(ig,order[0])")
# Switch the live message array before sendMsg captures it. Keep drafts and attachments.
sub('async function sendMsg(){', '''
async function ibExitSearchHistory(){
  const cfg=_activeCfg,tid=_activeThread?.id||null,ticket=_convSeq,version=ibSearchSeq;
  const page=await dbPageByFriend(cfg.id,null,PAGE,tid);
  if(ticket!==_convSeq||version!==ibSearchSeq||cfg!==_activeCfg)return false;
  ++_convSeq;++ibSearchSeq;clearTimeout(_schT);_chatQ='';$('tp-search').value='';
  _cvHistSet(false);_cvAfter=null;_cvMoreAfter=false;_cvSettle=0;
  _msgs=page.items;_before=page.nextBefore;_more=page.more;
  drawConv();
  return true;
}
async function sendMsg(){''')
sub('_sendBusyM[_sb9]=Date.now();', '''_sendBusyM[_sb9]=Date.now();
  if(!cfg._group&&(_cvHist||_chatQ)){
    try{if(!await ibExitSearchHistory()){delete _sendBusyM[_sb9];return}}
    catch(e){delete _sendBusyM[_sb9];toast('无法加载最新消息');return}
  }
''')

key="const IB_CACHE='"
if worker.count(key)!=1:
    raise ValueError('Unexpected SW version')
page.write_text(html)
sw.write_text(worker.replace(key,key+'search1-'))
