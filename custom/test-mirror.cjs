// node custom/test-mirror.cjs /path/to/patched/site/index.html (jsdom 24)
const assert=require('node:assert/strict'),{JSDOM}=require('jsdom')
const html=require('fs').readFileSync(process.argv[2],'utf8')
const pos=html.indexOf("const ibMirror ="), script=html.slice(html.indexOf(">",html.lastIndexOf("<script>",pos))+1,html.indexOf("</script>",pos))
new Function(script)
const w=new JSDOM('<div id="conv" class="open"><div class="cv-input"><textarea id="cv-ta"></textarea></div></div>',{runScripts:'outside-only',url:'https://example.org'}).window
w.confirm=()=>true
w.eval('let _activeCfg={},cfgName=()=>"A",_pfAvatar=()=>"";'+script.slice(script.indexOf('const ibMirror ='),script.indexOf('async function genReply('))+';window.run=ibMirror')
async function test(){
 await new Promise(r=>setTimeout(r,10))
 const bar=w.document.querySelector('#ib-mirror-bar')
 const run=(fn,key='A',signal=new w.AbortController().signal)=>w.run(key,{},()=>true,false,'sys',(t,k)=>{
   assert.ok('正式'.startsWith(t));assert.equal(k,'note')
 },signal,fn)
 await run(async s=>{assert.equal(s,'sys');return {t:'正式'}})
 bar.firstChild.click()
 const raw='[[mirror]]\n["draft","秘密"]\n["append","<ws_post/>"]\n["cancel"]\n[[reply]]\n正式'
 const result=await run(async(s,d)=>{
   for(let i=0;i<=raw.length;i++)d(raw.slice(0,i),'note')
   const root=bar.lastChild.firstChild.shadowRoot
   root.querySelector('section>button').click()
   await new Promise(r=>setTimeout(r,90))
   assert.ok(root.querySelector('p').textContent)
   assert.equal(root.querySelector('ws_post'),null)
   return {t:raw,k:'note'}
 })
 assert.equal(result.t,'正式')
 assert.equal(bar.lastChild.childElementCount,0)
 for(const key of ['B','A','A'])await run(async s=>{
   assert.equal(s.includes('用户上轮'),key==='A'&&!test.seen)
   if(key==='A')test.seen=true
   return {t:'正式'}
 },key)
 await assert.rejects(run(async()=>({t:'[[mirror]]\n["draft","未完"]'})),/镜像/)
 const ac=new w.AbortController()
 await assert.rejects(run(async(s,d)=>{d(raw,'note');ac.abort();throw Error('stop')},'A',ac.signal),/stop/)
 assert.equal(bar.lastChild.childElementCount,0)
 console.log('PASS: syntax, opt-in, split stream, DOM, cancel, final, scoped peek, malformed, abort')
}
test().finally(()=>w.close())
