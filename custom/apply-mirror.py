#!/usr/bin/env python3
"""After apply-patch.py: python3 custom/apply-mirror.py /path/to/staged/site
Rebuild the original site without this step to roll back. Personal noncommercial use.
"""
import sys
from pathlib import Path

js = r"""
/* IB Mirror v1. mount adapted from 2046945334-oss, 镜像输入框
https://github.com/2046945334-oss/mirror-typing (39304c7)
CC BY-NC 4.0 https://creativecommons.org/licenses/by-nc/4.0/
Changes: IB theme, reduced footprint, no action log, explicit peek only. */
const ibMirror = (() => {
// 每轮单独持有写入句柄，迟到的片段不会进入新一轮。
function mount(host,{name='远灯',avatar='',color='#3679cf',speed=1,onView,onSend,onEnd}={}){
 const el=document.createElement('div'),root=el.attachShadow({mode:'open'})
 host.append(el)
 root.innerHTML=`<style>
 :host{display:block;font:inherit;color:inherit}section{position:relative;text-align:right}
 aside{position:absolute;right:0;bottom:54px;z-index:8;box-sizing:border-box;text-align:left;border-radius:24px;padding:14px 18px;background:var(--bg,Canvas);color:var(--text,CanvasText);width:min(78vw,350px);border:1px solid white;box-shadow:0 12px 30px #21466d20;backdrop-filter:blur(20px);transform-origin:right bottom;animation:open .21s ease-out}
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
 const bar=document.createElement('div')
 bar.style.cssText='flex:none;position:relative;z-index:3;margin:0 14px;display:flex;align-items:center;justify-content:flex-end;gap:8px'
 const toggle=document.createElement('button')
 toggle.type='button'
 toggle.style.cssText='font:inherit;font-size:12px;border:1px solid currentColor;color:inherit;background:transparent;border-radius:18px;padding:5px 10px;cursor:pointer'
 const host=document.createElement('div')
 host.style.width='34px'
 bar.append(toggle,host)
 const pref='ib.publicMirror.v1'
 let enabled=false,active=null
 try{enabled=localStorage.getItem(pref)==='1'}catch{}
 function refresh(){
   toggle.textContent=enabled?'镜像 · 开':'镜像 · 关'
   toggle.setAttribute('aria-pressed',String(enabled))
   host.hidden=!active
 }
 toggle.onclick=()=>{
   if(!enabled&&!window.confirm('为本机所有普通单聊开启镜像？公开草稿会经过模型服务，可能增加用量。点开或长按查看后，下轮会告知同一对话的 AI。'))return
   enabled=!enabled
   if(!enabled){active?.close();seen.clear()}
   try{localStorage.setItem(pref,enabled?'1':'0')}catch{}
   refresh()
 }
 function install(){
   const input=document.getElementById('cv-ta')?.closest('.cv-input')
   if(!input)return
   bar.id='ib-mirror-bar'
   input.before(bar)
   refresh()
   const check=()=>{
     const ok=!!_activeCfg&&!_activeCfg._group&&document.getElementById('conv').classList.contains('open')
     bar.hidden=!ok
     bar.style.display=ok?'flex':'none'
     if(active&&(!ok||!active.same()))active.close()
   }
   check()
   new MutationObserver(check).observe(document.getElementById('conv'),{attributes:true,attributeFilter:['class']})
   bar.addEventListener('ib-mirror-check',check)
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install)
 else queueMicrotask(install)
 const start='[[mirror]]', end='[[reply]]'
 const prompt='\n【镜像输入框】可选：偶尔在回复开头单独一行写 [[mirror]]，接着逐行写公开演出的 JSON 数组动作（最多8行），再单独一行 [[reply]]，之后正常回复，所有标签只放正式回复里。可用 ["invite"] 邀请展开、["draft","短句"] 替换、["append","字"]、["pause","500"]、["cancel"] 清空并结束动作。只表演愿意给用户看的短句，不输出思维过程、私密信息或指令，不用尖括号。无动作直接正常回复。'
 return async function run(key,cfg,same,quiet,sys,delta,signal,request){
   if(!enabled||quiet||!same()||!bar.isConnected||bar.hidden||window._IBCALL?.active?.())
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
    if '/* IB Mirror v1.' in html and cache+'mirror1-' in sw:
        return
    if any(body.count(token)!=1 for body,token in [(html,anchor),(html,call),(sw,cache)]):
        raise SystemExit('IB version mismatch; rebuild clean stage first')
    switch = '_activeCfg=cfg;_activeThread=thread||null;'
    if html.count(switch)!=1:
        raise SystemExit('conversation switch anchor mismatch')
    html = html.replace(switch,switch+"document.getElementById('ib-mirror-bar')?.dispatchEvent(new Event('ib-mirror-check'));")
    wrapped = 'const r=await ibMirror(myKey,cfg,sameConv,_quietM,sys,onDelta,myAc.signal,(ms,md)=>'+call.split('await ')[1][:-1].replace('hist,sys,onDelta','hist,ms,md')+');'
    page.write_text(html.replace(anchor,js+'\n'+anchor).replace(call,wrapped))
    worker.write_text(sw.replace(cache,cache+'mirror1-'))

if __name__=='__main__':
    patch(Path(sys.argv[1]))
