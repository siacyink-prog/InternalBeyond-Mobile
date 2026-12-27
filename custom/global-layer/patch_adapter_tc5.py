import pathlib
p = pathlib.Path("/srv/racknerd-telegram/ib-adapter/adapter.js")
s = p.read_text(encoding="utf-8")
old = '{ r: "命令失败了，不过没关系，这是测试。最后一项是文件修改。\\n" },'
new = ('{ r: "命令失败了，不过没关系。再联网搜一下。\\n" },\n'
       '    { r: "⟦TC|test4|run|webSearch|联网搜索|查询词不显示|⟧" },\n'
       '    { r: "⟦TC|test4|ok|webSearch|联网搜索|查询词不显示|903⟧" },\n'
       '    { r: "搜到了。最后一项是文件修改。\\n" },')
assert old in s, "anchor not found"
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("adapter patched")
