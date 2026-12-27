import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s = p.read_text()

old = """function _tcScan(){
 var bs=document.querySelectorAll('#cv-msgs .think-b');
 for(var i=0;i<bs.length;i++)_tcTransformThink(bs[i]);
}"""
assert old in s, 'scan anchor'
new = """function _tcLegacyBody(el){
 var html=el.innerHTML;
 if(html.indexOf('⟦TC|')===-1)return;
 var items=_tcParseAll(el.textContent||''),byId={};
 for(var i=0;i<items.length;i++){if(items[i].t==='tc')byId[items[i].id]=items[i]}
 var seen={};
 html=html.replace(/⟦TC\\|([^|⟧]*)\\|([^|⟧]*)\\|([^|⟧]*)\\|([^|⟧]*)\\|([^|⟧]*)\\|([^⟧]*)⟧/g,function(m,id){
   if(seen[id])return '';seen[id]=1;
   var it=byId[id];return it?_tcLineHtml(it):'';
 });
 el.innerHTML=html;
 _tcBindLines(el);
}
function _tcScan(){
 var bs=document.querySelectorAll('#cv-msgs .think-b');
 for(var i=0;i<bs.length;i++)_tcTransformThink(bs[i]);
 var ms=document.querySelectorAll('#cv-msgs .m-text');
 for(var j=0;j<ms.length;j++)_tcLegacyBody(ms[j]);
 var all=document.querySelectorAll('#cv-msgs .mrow, #conv-list .cv-row, .chat-row, .conv-row');
 for(var k=0;k<all.length;k++){
   var t=all[k].textContent||'';
   if(t.indexOf('⟦TC|')===-1)continue;
   var walker=document.createTreeWalker(all[k],NodeFilter.SHOW_TEXT);
   var nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
   for(var q=0;q<nodes.length;q++){if(nodes[q].nodeValue&&nodes[q].nodeValue.indexOf('⟦TC|')!==-1)nodes[q].nodeValue=nodes[q].nodeValue.replace(/⟦TC\\|[^⟧]*⟧/g,'')}
 }
}"""
s = s.replace(old, new, 1)
s = s.replace('ib-cache-v10-sync1-img1-tc4-fs3', 'ib-cache-v11-sync1-img1-tc4b-fs3')
p.write_text(s)
print('tc4b ok')
