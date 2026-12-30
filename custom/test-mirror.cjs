// node custom/test-mirror.cjs /path/to/patched/site/index.html (jsdom 24)
const assert=require('node:assert/strict'),{JSDOM}=require('jsdom')
const html=require('fs').readFileSync(process.argv[2],'utf8')
const pos=html.indexOf("const ibMirror ="), script=html.slice(html.indexOf(">",html.lastIndexOf("<script>",pos))+1,html.indexOf("</script>",pos))
new Function(script)
const w=new JSDOM('<div id="conv" class="open"><div id="cv-msgs"><div class="m user">'+'长气泡'.repeat(60)+'</div></div><div class="cv-input glass"><button id="cv-plus"></button><textarea id="cv-ta"></textarea><button id="cv-mic"></button><button id="cv-send"></button></div></div>',{runScripts:'outside-only',url:'https://example.org'}).window
w.confirm=()=>true
w.eval('let _activeCfg={},cfgName=()=>"A",_pfAvatar=()=>"";'+script.slice(script.indexOf('const ibMirror ='),script.indexOf('async function genReply('))+';window.run=ibMirror;window.setCfg=c=>{_activeCfg=c}')
async function test(){
 await new Promise(r=>setTimeout(r,10))
 const d=w.document, toggle=d.querySelector('#ib-mirror-toggle'), host=d.querySelector('#ib-mirror-host'), input=d.querySelector('.cv-input')
 // v2 layout: no floating bar above the input; toggle+host inside the
 // input row, left of mic, so nothing overlays the last bubble.
 assert.equal(d.querySelector('#ib-mirror-bar'),null)
 assert.equal(toggle.parentElement,input)
 assert.equal(host.parentElement,input)
 assert.equal(toggle.nextElementSibling,host)
 assert.equal(host.nextElementSibling.id,'cv-mic')
 assert.equal(toggle.style.order,'3')
 assert.equal(toggle.hidden,false)
 assert.equal(host.hidden,true)
 assert.equal(toggle.getAttribute('aria-label'),'镜像输入：关')
 // topic/group switch: check event hides in group, shows back in 1:1
 w.setCfg({_group:1});toggle.dispatchEvent(new w.Event('ib-mirror-check'))
 assert.equal(toggle.hidden,true)
 w.setCfg({});toggle.dispatchEvent(new w.Event('ib-mirror-check'))
 assert.equal(toggle.hidden,false)
 assert.equal(toggle.parentElement,input)
 const run=(fn,key='A',signal=new w.AbortController().signal)=>w.run(key,{},()=>true,false,'sys',(t,k)=>{
   assert.ok('正式'.startsWith(t));assert.equal(k,'note')
 },signal,fn)
 await run(async s=>{assert.equal(s,'sys');return {t:'正式'}})
 toggle.click()
 assert.equal(toggle.getAttribute('aria-label'),'镜像输入：开')
 assert.equal(toggle.querySelector('span').textContent,'开')
 const raw='[[mirror]]\n["draft","秘密"]\n["append","<ws_post/>"]\n["cancel"]\n[[reply]]\n正式'
 const result=await run(async(s,d)=>{
   for(let i=0;i<=raw.length;i++)d(raw.slice(0,i),'note')
   assert.equal(host.hidden,false)
   const root=host.firstChild.shadowRoot
   root.querySelector('section>button').click()
   await new Promise(r=>setTimeout(r,90))
   assert.ok(root.querySelector('p').textContent)
   assert.equal(root.querySelector('ws_post'),null)
   const panel=root.querySelector('aside')
   assert.equal(panel.hidden,false)
   assert.match(panel.style.bottom,/^\d+px$/)
   return {t:raw,k:'note'}
 })
 assert.equal(result.t,'正式')
 assert.equal(host.childElementCount,0)
 assert.equal(host.hidden,true)
 for(const key of ['B','A','A'])await run(async s=>{
   assert.equal(s.includes('用户上轮'),key==='A'&&!test.seen)
   if(key==='A')test.seen=true
   return {t:'正式'}
 },key)
 await assert.rejects(run(async()=>({t:'[[mirror]]\n["draft","未完"]'})),/镜像/)
 const ac=new w.AbortController()
 await assert.rejects(run(async(s,d)=>{d(raw,'note');ac.abort();throw Error('stop')},'A',ac.signal),/stop/)
 assert.equal(host.childElementCount,0)
 console.log('PASS: syntax, in-row toggle layout, switch hide/show, opt-in, split stream, DOM, cancel, final, scoped peek, malformed, abort')
}
test().finally(()=>w.close())
