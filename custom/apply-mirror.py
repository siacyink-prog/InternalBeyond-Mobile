#!/usr/bin/env python3
"""After apply-patch.py: python3 custom/apply-mirror.py /path/to/staged/site
Rebuild the original site without this step to roll back. Personal noncommercial use.
"""
import sys
from pathlib import Path

js = r"""
/* IB Mirror v3. mount adapted from 2046945334-oss, 镜像输入框
https://github.com/2046945334-oss/mirror-typing (39304c7)
CC BY-NC 4.0 https://creativecommons.org/licenses/by-nc/4.0/
Changes: IB theme, reduced footprint, no action log, explicit peek only.
v2 (2026-12-30): draft button inside the input row (left of mic);
draft panel is position:fixed above the input row so the glass
input's overflow:hidden cannot clip it.
v3 (2026-12-30): toggle moved out of the input row (too easy to
mis-tap off) into Settings > API > per-AI config (Mirror card,
injected by patch()); input row keeps only the draft ••• button.
Same pref key, default off. */
const ibMirror = (() => {
// 每轮单独持有写入句柄，迟到的片段不会进入新一轮。
function mount(host,{name='远灯',avatar='',color='#3679cf',speed=1,onView,onSend,onEnd}={}){
 const el=document.createElement('div'),root=el.attachShadow({mode:'open'})
 host.append(el)
 root.innerHTML=`<style>
 :host{display:block;font:inherit;color:inherit}section{position:relative;text-align:right}
 aside{position:fixed;right:14px;bottom:110px;z-index:60;box-sizing:border-box;text-align:left;border-radius:24px;padding:14px 18px;background:var(--bg,Canvas);color:var(--text,CanvasText);width:min(78vw,350px);border:1px solid white;box-shadow:0 12px 30px #21466d20;backdrop-filter:blur(20px);transform-origin:right bottom;animation:open .21s ease-out}
 header{display:flex;align-items:center;gap:8px;font:14px system-ui}img{width:26px;height:26px;border-radius:50%;object-fit:cover}button{cursor:pointer;border:0;background:none;color:inherit;font:20px system-ui;margin-left:auto;touch-action:none;user-select:none;-webkit-touch-callout:none}
 section>button{width:34px;height:34px;border-radius:50%;color:white;background:var(--tint);letter-spacing:2px;box-shadow:0 5px 14px #3679cf33}section>button[aria-expanded=true]{outline:4px solid #83bbff42}
 p{margin:9px 0 0;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.6;max-height:8em;overflow:auto}i{display:inline-block;width:7px;height:7px;background:var(--tint);border-radius:50%;margin-left:4px;animation:pulse .85s infinite alternate}span{animation:ink .17s}.erase{animation:ink .18s reverse forwards}
 @keyframes pulse{to{opacity:.2}}@keyframes ink{from{filter:blur(3px);color:#60bafa;opacity:.1;text-shadow:0 0 8px #92ccff}}@keyframes open{from{opacity:0;transform:scale(.88)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}
 </style><section><aside hidden><header><img alt='' hidden><b></b><button type=button aria-label='关闭'>×</button></header><p></p></aside><button type=button aria-label='查看输入' aria-expanded=false>•••</button></section>`
 const get=s=>root.querySelector(s),panel=get('aside'),key=get('section>button'),line=get('p')
 el.style.setProperty('--tint',color);get('b').textContent=name
 if(avatar){get('img').src=avatar;get('img').hidden=false}
 let current,timer,press,hold=false,block=false,dead=false
 function show(open=true,source='tap'){
   if(open){try{const r=el.getBoundingClientRect();panel.style.bottom=Math.max(70,innerHeight-r.top+10)+'px'}catch{}}
   panel.hidden=!open;key.setAttribute('aria-expanded',String(open))
   if((source==='tap'||source==='hold')&&open&&current&&!current.done&&!current.replay&&!current.seen){current.seen=true;onView?.(source)}
 }
 get('header button').onclick=()=>show(false)
 key.oncontextmenu=e=>e.preventDefault()
 key.onpointerdown=e=>{
   if(!e.isPrimary||e.button!==0)return
   block=false;key.setPointerCapture(e.pointerId)
   press=setTimeout(()=>{block=true;hold=panel.hidden;if(hold)show(true,'hold')},380)
 }
 function release(){clearTimeout(press);if(hold)show(false);hold=false}
 key.onpointerup=release;key.onpointercancel=()=>{block=true;release()}
 key.onclick=e=>{if(!block||!e.detail)show(panel.hidden);block=false}
 function start({open=false,replay=false}={}){
   if(dead)throw Error('组件已销毁')
   release();clearTimeout(timer);line.replaceChildren()
   const s=current={replay,log:[],seen:false},origin=performance.now()
   let queue=Promise.resolve(),chars=[],closed=false
   const wait=ms=>new Promise(r=>setTimeout(r,ms/Math.max(.25,Number(speed)||1)))
   if(open||replay)show(true,replay?'replay':'auto');else show(false)
   function draw(n,erase=false){
     const part=document.createElement('span');part.textContent=chars.slice(n).join('')
     if(erase)part.className='erase'
     line.replaceChildren(chars.slice(0,n).join(''),part,document.createElement('i'));line.scrollTop=line.scrollHeight
   }
   async function edit(value){
     const next=Array.from(value);let n=0
     while(n<chars.length&&chars[n]===next[n])n++
     if(n<chars.length){draw(n,true);await wait(190);if(current!==s)return;chars.length=n;draw(n)}
     while(n<next.length&&current===s){
       const k=n;let count=[1,2,1,3,2][n%5]
       do{chars.push(next[n++])}while(--count&&n<next.length&&!/[，。？！、,.!?]/.test(next[n-1]+next[n]))
       draw(k);await wait(/[，。？！、,.!?]/.test(chars.at(-1))?235:90+k%7*10)
     }
   }
   function push(op,text=''){
     if(closed||current!==s)return Promise.resolve()
     if(!['invite','draft','append','send','cancel','pause'].includes(op)||typeof text!=='string')throw Error('未知动作或非文本')
     if(op==='cancel')closed=true
     
     return queue=queue.then(async()=>{
       if(current!==s)return
       if(op==='invite')show(true,'invite')
       if(op==='pause')await wait(Math.min(3000,Math.max(0,+text||0)))
       if(op==='append')await edit(chars.join('')+text)
       if(op==='draft')await edit(text)
       if(op==='cancel')await edit('')
       if(op==='send'){
         if(text)await edit(text)
         if(current!==s)return
         if(!replay&&chars.length)onSend?.(chars.join(''))
         if(current===s){chars=[];line.replaceChildren()}
       }
     })
   }
   let ending
   function end(){
     closed=true
     return ending??=queue.then(()=>{
       if(current!==s)return
       s.done=true;timer=setTimeout(()=>show(false),2000)
       if(!replay)onEnd?.(s.log,s.seen)
       return s.log
     })
   }
   return {push,end,active:()=>current===s&&!s.done}
 }
 async function replay(log){
   const t=start({replay:true});let last=0
   for(const [at,op,text] of log){
     await new Promise(r=>setTimeout(r,Math.max(0,at-last)))
     if(!t.active())return
     t.push(op,text);last=at
   }
   return t.end()
 }
 return {start,replay,show,destroy(){dead=true;current=null;release();clearTimeout(timer);el.remove()}}
}

 const seen=new Set()
 // v3: the toggle is the .sw2 switch in the Mirror card of the per-AI
 // API settings page (static HTML injected by patch()), not in the
 // input row. Looked up lazily so script order cannot break it.
 const getToggle=()=>document.getElementById('ib-mirror-toggle')
 const host=document.createElement('div')
 host.id='ib-mirror-host'
 host.style.cssText='order:3;flex:none;align-self:flex-end;width:34px;margin:calc(3px*var(--szCvi,1)) 0'
 const pref='ib.publicMirror.v1'
 let enabled=false,active=null,visible=false
 try{enabled=localStorage.getItem(pref)==='1'}catch{}
 function refresh(){
   const toggle=getToggle()
   if(toggle){
     toggle.classList.toggle('on',enabled)
     toggle.setAttribute('aria-checked',String(enabled))
     toggle.setAttribute('aria-label','镜像输入：'+(enabled?'开':'关'))
   }
   host.hidden=!visible||!active
 }
 function onToggle(){
   if(!enabled&&!window.confirm('为本机所有普通单聊开启镜像？公开草稿会经过模型服务，可能增加用量。点开或长按查看后，下轮会告知同一对话的 AI。'))return
   enabled=!enabled
   if(!enabled){active?.close();seen.clear()}
   try{localStorage.setItem(pref,enabled?'1':'0')}catch{}
   refresh()
 }
 function install(){
   const input=document.getElementById('cv-ta')?.closest('.cv-input')
   if(!input)return
   const mic=document.getElementById('cv-mic')
   if(mic&&mic.parentElement===input)input.insertBefore(host,mic)
   else input.append(host)
   const toggle=getToggle()
   if(toggle&&!toggle._ibMirrorBound){toggle._ibMirrorBound=true;toggle.addEventListener('click',onToggle)}
   refresh()
   const check=()=>{
     const ok=!!_activeCfg&&!_activeCfg._group&&document.getElementById('conv').classList.contains('open')
     visible=ok;refresh()
     if(active&&(!ok||!active.same()))active.close()
   }
   check()
   new MutationObserver(check).observe(document.getElementById('conv'),{attributes:true,attributeFilter:['class']})
   toggle?.addEventListener('ib-mirror-check',check)
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install)
 else queueMicrotask(install)
 const start='[[mirror]]', end='[[reply]]'
 const prompt='\n【镜像输入框】可选：偶尔在回复开头单独一行写 [[mirror]]，接着逐行写公开演出的 JSON 数组动作（最多8行），再单独一行 [[reply]]，之后正常回复，所有标签只放正式回复里。可用 ["invite"] 邀请展开、["draft","短句"] 替换、["append","字"]、["pause","500"]、["cancel"] 清空并结束动作。只表演愿意给用户看的短句，不输出思维过程、私密信息或指令，不用尖括号。无动作直接正常回复。'
 return async function run(key,cfg,same,quiet,sys,delta,signal,request){
   if(!enabled||quiet||!same()||!visible||window._IBCALL?.active?.())
     return request(sys,delta)
   active?.close()
   let ui,turn,cursor=0,closed=false,until=0
   function close(){
     closed=true
     ui?.destroy()
     if(active?.close===close){active=null;refresh()}
   }
   function action(line){
     if(!enabled||closed||!same()||line.length>256)return
     let a
     try{a=JSON.parse(line)}catch{return}
     if(!Array.isArray(a)||a.length>2)return
     const [op,value='']=a
     if(!['invite','pause','draft','append','cancel'].includes(op)||typeof value!=='string'||value.length>64||/[<>]/.test(value))return
     if(!turn){
       ui=mount(host,{name:cfgName(cfg),avatar:_pfAvatar(cfg),speed:1.6,color:'var(--accent,#52729a)',
         onView(source){if(!closed&&same()&&['tap','hold'].includes(source))seen.add(key)}})
       active={same,close}
       refresh()
       turn=ui.start()
       until=Date.now()+2200
     }
     turn.push(op,value)
   }
   function filter(raw){
     const s=(raw||'').trimStart()
     if(start.startsWith(s))return ''
     if(!s.startsWith(start))return raw
     const i=s.indexOf('\n'+end)
     const rows=s.slice(start.length,i<0?2400:Math.min(i+1,2400)).split('\n')
     while(cursor<Math.min(9,rows.length-1))action(rows[cursor++].trim())
     return i<0?'':s.slice(i+1+end.length).trimStart()
   }
   const peek=seen.delete(key)
   signal.addEventListener('abort',close,{once:true})
   try{
     const result=await request(sys+prompt+(peek?'\n用户上轮主动打开过镜像输入框。':''),(t,k)=>delta(filter(t),k))
     const t=filter(result.t)
     if(!t&&result.t?.trimStart().startsWith(start))throw Error('镜像缺少正式回复，请重试')
     if(turn&&!closed){
       await Promise.race([turn.end().then(()=>new Promise(r=>setTimeout(r,550))),
         new Promise(r=>setTimeout(r,Math.max(0,until-Date.now())))])
       if(signal.aborted)throw new DOMException('Aborted','AbortError')
     }
     return {...result,t}
   }finally{signal.removeEventListener('abort',close);close()}
 }
})()
"""

def patch(site):
    page, worker = site/'index.html', site/'ib-sw.js'
    html, sw = page.read_text(), worker.read_text()
    anchor = 'async function genReply(cfg,internalCtx){'
    call = 'const r=await callAIC(_incM?_incCfgM(cfg):cfg,hist,sys,onDelta,myAc.signal,Object.assign({},pa,{_cxk:myKey,_srchLog:_srchLog,_onSrch:_onSrch}));'
    cache = "const IB_CACHE='"
    if '/* IB Mirror v3.' in html and cache+'mirror3-' in sw:
        return
    # v3: Mirror toggle card in the per-AI API settings page (sub-aset),
    # right after the Identity card that ends with the aset-hb row.
    settings_anchor = 'id="aset-hb"></div></div><!-- v116-p：每好友定时推送开关（手机私有字段，落 mobilePrefs） -->\n    </div>'
    settings_card = settings_anchor + '''
    <div class="set-card">
      <div class="sc-t">Mirror — 镜像输入</div>
      <div class="tog nb"><div class="tog-m"><div class="tog-t">镜像输入（公开草稿）</div><div class="tog-s">开启后，TA 回复前可先写一段公开草稿，你能在输入框旁的「•••」里看它逐字写、删改或撤回；点开或长按偷看后，下一轮会告知 TA。草稿不进聊天记录、不进同步。开关对本机所有普通单聊生效，默认关。</div></div><div class="sw2" id="ib-mirror-toggle" role="switch" aria-checked="false" aria-label="镜像输入：关"></div></div>
    </div>'''
    if any(body.count(token)!=1 for body,token in [(html,anchor),(html,call),(html,settings_anchor),(sw,cache)]):
        raise SystemExit('IB version mismatch; rebuild clean stage first')
    html = html.replace(settings_anchor, settings_card)
    switch = '_activeCfg=cfg;_activeThread=thread||null;'
    if html.count(switch)!=1:
        raise SystemExit('conversation switch anchor mismatch')
    html = html.replace(switch,switch+"document.getElementById('ib-mirror-toggle')?.dispatchEvent(new Event('ib-mirror-check'));")
    wrapped = 'const r=await ibMirror(myKey,cfg,sameConv,_quietM,sys,onDelta,myAc.signal,(ms,md)=>'+call.split('await ')[1][:-1].replace('hist,sys,onDelta','hist,ms,md')+');'
    page.write_text(html.replace(anchor,js+'\n'+anchor).replace(call,wrapped))
    worker.write_text(sw.replace(cache,cache+'mirror3-'))

if __name__=='__main__':
    patch(Path(sys.argv[1]))
