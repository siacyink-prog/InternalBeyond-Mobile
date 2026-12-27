import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-adapter/adapter.js')
s = p.read_text()

old = "        if (mk) { display += mk; onDelta({ content: mk }); }"
assert old in s, 'tool branch anchor'
s = s.replace(old, "        if (mk) { reasoning += mk; onDelta({ reasoning: mk }); }", 1)

old2 = "      const { text, display } = await runTurn(threadId, turnInput, (d) => {"
assert old2 in s, 'runTurn destructure anchor'
s = s.replace(old2, "      const { text, display, reasoning } = await runTurn(threadId, turnInput, (d) => {", 1)

old3 = "choices: [{ index: 0, message: calls ? { role: \"assistant\", content: null, tool_calls: calls } : { role: \"assistant\", content: display }, finish_reason: calls ? \"tool_calls\" : \"stop\" }]"
assert old3 in s, 'final message anchor'
s = s.replace(old3, "choices: [{ index: 0, message: calls ? { role: \"assistant\", content: null, tool_calls: calls } : { role: \"assistant\", content: display, reasoning_content: reasoning || \"\" }, finish_reason: calls ? \"tool_calls\" : \"stop\" }]", 1)

# test model: interleave reasoning text + markers, final answer in content
old4 = """  const parts = [
    "好，我先查一下记忆库。",
    "⟦TC|test1|run|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|⟧",
    "⟦TC|test1|ok|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|842⟧",
    "查到了。再跑个命令确认一下。",
    "⟦TC|test2|run|commandExecution|运行命令|服务器命令|⟧",
    "⟦TC|test2|err|commandExecution|运行命令|退出码 1|1204⟧",
    "命令失败了，不过没关系，这是测试卡片。最后一张是文件修改：",
    "⟦TC|test3|run|fileChange|修改文件|文件变更|⟧",
    "⟦TC|test3|ok|fileChange|修改文件|共 2 处变更|⟧",
    "测试结束。",
  ];
  if (!stream) {
    return sendJson(res, 200, { id: completionId, object: "chat.completion", created, model: "veyan-test", choices: [{ index: 0, message: { role: "assistant", content: parts.join("") }, finish_reason: "stop" }], usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 } });
  }"""
assert old4 in s, 'test parts anchor'
new4 = """  const parts = [
    { r: "好，我先查一下记忆库。\\n" },
    { r: "⟦TC|test1|run|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|⟧" },
    { r: "⟦TC|test1|ok|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|842⟧" },
    { r: "查到了。再跑个命令确认一下。\\n" },
    { r: "⟦TC|test2|run|commandExecution|运行命令|服务器命令|⟧" },
    { r: "⟦TC|test2|err|commandExecution|运行命令|退出码 1|1204⟧" },
    { r: "命令失败了，不过没关系，这是测试。最后一项是文件修改。\\n" },
    { r: "⟦TC|test3|run|fileChange|修改文件|文件变更|⟧" },
    { r: "⟦TC|test3|ok|fileChange|修改文件|共 2 处变更|⟧" },
    { c: "查完了，记忆库里有这条记录。测试结束。" },
  ];
  if (!stream) {
    return sendJson(res, 200, { id: completionId, object: "chat.completion", created, model: "veyan-test", choices: [{ index: 0, message: { role: "assistant", content: parts.filter(x => x.c).map(x => x.c).join(""), reasoning_content: parts.filter(x => x.r).map(x => x.r).join("") }, finish_reason: "stop" }], usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 } });
  }"""
s = s.replace(old4, new4, 1)

old5 = """  for (const part of parts) {
    sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta: { content: part }, finish_reason: null }] });
    await new Promise(r => setTimeout(r, 700));
  }"""
assert old5 in s, 'test stream anchor'
new5 = """  for (const part of parts) {
    const delta = part.r ? { reasoning_content: part.r } : { content: part.c };
    sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta, finish_reason: null }] });
    await new Promise(r => setTimeout(r, 700));
  }"""
s = s.replace(old5, new5, 1)
p.write_text(s)
print('adapter tc4 ok')
