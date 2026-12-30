// node custom/test-mirror.cjs /path/to/patched/site/index.html (jsdom 24)
const assert=require('node:assert/strict'),{JSDOM}=require('jsdom')
const html=require('fs').readFileSync(process.argv[2],'utf8')
const pos=html.indexOf("const ibMirror ="), script=html.slice(html.indexOf(">",html.lastIndexOf("<script>",pos))+1,html.indexOf("</script>",pos))
new Function(script)
const w=new JSDOM('<div class="sub" id="sub-aset"><div class="set-card"><div class="sc-t">Mirror — 镜像输入</div><div class="tog nb"><div class="tog-m"><div class="tog-t">镜像输入（公开草稿）</div></div><div class="sw2" id="ib-mirror-toggle" role="switch" aria-checked="false" aria-label="镜像输入：关"></div></div></div></div><div id="conv" class="open"><div id="cv-msgs"><div class="m user">'+'长气泡'.repeat(60)+'</div></div><div class="cv-input glass"><button id="cv-plus"></button><textarea id="cv-ta"></textarea><button id="cv-mic"></button><button id="cv-send"></button></div></div>',{runScripts:'outside-only',url:'https://example.org'}).window
w.confirm=()=>true
w.eval('let _activeCfg={},cfgName=()=>"A",_pfAvatar=()=>"";'+script.slice(script.indexOf('const ibMirror ='),script.indexOf('async function genReply('))+';window.run=ibMirror;window.setCfg=c=>{_activeCfg=c}')
async function test(){
 await new Promise(r=>setTimeout(r,10))
 const d=w.document, toggle=d.querySelector('#ib-mirror-toggle'), host=d.querySelector('#ib-mirror-host'), input=d.querySelector('.cv-input')
 // v3 layout: toggle lives in the per-AI API settings Mirror card
 // (not the input row, where it was too easy to mis-tap); the input
 // row keeps only the draft host, left of mic.
 assert.equal(d.querySelector('#ib-mirror-bar'),null)
 assert.equal(input.querySelector('#ib-mirror-toggle'),null)
 assert.ok(toggle.closest('#sub-aset'))
 assert.ok(toggle.classList.contains('sw2'))
 assert.equal(toggle.classList.contains('on'),false)
 assert.equal(toggle.getAttribute('aria-checked'),'false')
 assert.equal(host.parentElement,input)
 assert.equal(host.nextElementSibling.id,'cv-mic')
 assert.equal(host.hidden,true)
 assert.equal(toggle.getAttribute('aria-label'),'镜像输入：关')
 // topic/group switch: check event never hides the settings toggle
 w.setCfg({_group:1});toggle.dispatchEvent(new w.Event('ib-mirror-check'))
 assert.equal(toggle.hidden,false)
 assert.equal(host.hidden,true)
 w.setCfg({});toggle.dispatchEvent(new w.Event('ib-mirror-check'))
 assert.equal(toggle.hidden,false)
 assert.ok(toggle.closest('#sub-aset'))
 const run=(fn,key='A',signal=new w.AbortController().signal)=>w.run(key,{},()=>true,false,'sys',(t,k)=>{
   assert.ok('正式'.startsWith(t));assert.equal(k,'note')
 },signal,fn)
 await run(async s=>{assert.equal(s,'sys');return {t:'正式'}})
 toggle.click()
 assert.equal(toggle.getAttribute('aria-label'),'镜像输入：开')
 assert.equal(toggle.classList.contains('on'),true)
 assert.equal(toggle.getAttribute('aria-checked'),'true')
 assert.equal(w.localStorage.getItem('ib.publicMirror.v1'),'1')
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
 console.log('PASS: syntax, settings-card toggle layout, input-row host only, opt-in+persist, split stream, DOM, cancel, final, scoped peek, malformed, abort')
}
test().finally(()=>w.close())
