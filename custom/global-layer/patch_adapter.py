import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-adapter/adapter.js')
s = p.read_text()

# 1) msgHash: strip toolcard markers before hashing (no-op for plain messages)
old = 'const base = `${m.role}\\n${typeof m.content === "string" ? m.content : JSON.stringify(m.content)}`;'
assert old in s, 'msgHash anchor missing'
s = s.replace(old, old[:-1] + '.replace(/⟦TC\\|[^⟧]*⟧/g, "");', 1)

helpers = r'''
// ---------- tool cards (1.2.0) ----------
// Server-side tool activity (MCP calls, commands, file changes...) is emitted
// into the content stream as marker lines; the IB frontend renders them as
// TG-style cards. Markers carry ONLY name/status/duration -- never arguments,
// command text, queries or results (TG redaction lesson).
const TC_RE = /⟦TC\|[^⟧]*⟧/g;
const stripToolCards = (s) => (typeof s === "string" ? s.replace(TC_RE, "") : s);
const tcClean = (v) => String(v ?? "").replace(/[|⟧⟦\n\r]/g, " ").trim().slice(0, 80);
const MCP_FRIENDLY = { dreamvault: "梦境库", xinchao: "心潮", "galatea-garden": "Galatea 花园", cedar_toy: "Cedar", "telegram-stickers": "贴纸" };
const TOOL_ITEM_TYPES = new Set(["mcpToolCall", "commandExecution", "fileChange", "webSearch", "dynamicToolCall", "imageGeneration", "collabAgentToolCall"]);
function toolCardMarker(item, phase) {
  if (!item || !TOOL_ITEM_TYPES.has(item.type)) return null;
  let kind = item.type, label = "", detail = "";
  if (item.type === "mcpToolCall") {
    const srv = tcClean(item.server || "mcp");
    label = `${MCP_FRIENDLY[item.server] || srv} · ${tcClean(item.tool || "")}`;
    detail = `MCP 工具 ${srv}/${tcClean(item.tool || "")}`;
  } else if (item.type === "commandExecution") {
    label = "运行命令";
    detail = item.exitCode == null ? "服务器命令" : `退出码 ${item.exitCode}`;
  } else if (item.type === "fileChange") {
    const n = Array.isArray(item.changes) ? item.changes.length : 0;
    label = "修改文件";
    detail = n ? `共 ${n} 处变更` : "文件变更";
  } else if (item.type === "webSearch") {
    label = "联网搜索";
    detail = "查询词不显示";
  } else if (item.type === "dynamicToolCall") {
    label = `${tcClean(item.namespace || "工具")} · ${tcClean(item.tool || "")}`;
    detail = "动态工具";
  } else if (item.type === "imageGeneration") {
    label = "生成图片";
    detail = "图片生成";
  } else if (item.type === "collabAgentToolCall") {
    label = "子代理协作";
    detail = tcClean(item.tool || "");
  }
  let status = "run";
  if (phase === "done") {
    status = "ok";
    if (item.type === "mcpToolCall" && item.error) status = "err";
    if (item.type === "commandExecution" && item.exitCode != null && item.exitCode !== 0) status = "err";
    if (item.status === "failed" || item.status === "declined") status = "err";
    if (item.type === "dynamicToolCall" && item.success === false) status = "err";
  }
  const dur = phase === "done" && item.durationMs != null ? Math.round(item.durationMs) : "";
  return `\n⟦TC|${tcClean(item.id)}|${status}|${kind}|${tcClean(label)}|${tcClean(detail)}|${dur}⟧\n`;
}

'''
anchor = '// ---------- codex app-server client ----------'
assert anchor in s
s = s.replace(anchor, helpers + anchor, 1)

# 2) strip markers in msgText + contentToInput
old = '  let text = typeof m.content === "string" ? m.content : (m.content || []).filter(p => p.type === "text").map(p => p.text).join("\\n");'
assert old in s, 'msgText anchor missing'
s = s.replace(old, old + '\n  text = stripToolCards(text);', 1)
old = '  if (typeof content === "string") return [{ type: "text", text: content }];'
assert old in s
s = s.replace(old, '  if (typeof content === "string") return [{ type: "text", text: stripToolCards(content) }];', 1)
old = '    if (part.type === "text") input.push({ type: "text", text: part.text || "" });'
assert old in s
s = s.replace(old, '    if (part.type === "text") input.push({ type: "text", text: stripToolCards(part.text || "") });', 1)

# 3) runTurn: display accumulation + tool events
old = '''    let text = "";
    let reasoning = "";'''
assert old in s
s = s.replace(old, '''    let text = "";
    let display = "";
    let reasoning = "";''', 1)
old = '''      if (msg.method === "item/agentMessage/delta") {
        text += p.delta || "";
        onDelta({ content: p.delta || "" });'''
assert old in s
s = s.replace(old, '''      if (msg.method === "item/agentMessage/delta") {
        text += p.delta || "";
        display += p.delta || "";
        onDelta({ content: p.delta || "" });
      } else if ((msg.method === "item/started" || msg.method === "item/completed") && p.item && TOOL_ITEM_TYPES.has(p.item.type)) {
        const mk = toolCardMarker(p.item, msg.method === "item/started" ? "run" : "done");
        if (mk) { display += mk; onDelta({ content: mk }); }''', 1)
old = '''        if (p.item.text.length > text.length) {
          const extra = p.item.text.slice(text.length);
          text = p.item.text;
          if (extra) onDelta({ content: extra });'''
assert old in s
s = s.replace(old, '''        if (p.item.text.length > text.length) {
          const extra = p.item.text.slice(text.length);
          text = p.item.text;
          display += extra;
          if (extra) onDelta({ content: extra });''', 1)
old = '        else resolve({ text, reasoning });'
assert old in s
s = s.replace(old, '        else resolve({ text, display, reasoning });', 1)

# 4) handleChat: client-visible content = display
old = '      const { text } = await runTurn(threadId, turnInput, (d) => {'
assert old in s
s = s.replace(old, '      const { text, display } = await runTurn(threadId, turnInput, (d) => {', 1)
old = '''          if (toolSpec && text) {
            sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: { content: text }, finish_reason: null }] });'''
assert old in s
s = s.replace(old, '''          if (toolSpec && display) {
            sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: { content: display }, finish_reason: null }] });''', 1)
old = '          choices: [{ index: 0, message: calls ? { role: "assistant", content: null, tool_calls: calls } : { role: "assistant", content: text }, finish_reason: calls ? "tool_calls" : "stop" }],'
assert old in s
s = s.replace(old, '          choices: [{ index: 0, message: calls ? { role: "assistant", content: null, tool_calls: calls } : { role: "assistant", content: display }, finish_reason: calls ? "tool_calls" : "stop" }],', 1)

# 5) test model: canned tool-card stream, no Codex, zero quota (remove after frontend verification)
test_fn = r'''
async function handleTestChat(body, res) {
  const stream = Boolean(body.stream);
  const completionId = `chatcmpl-test-${crypto.randomBytes(6).toString("hex")}`;
  const created = Math.floor(Date.now() / 1000);
  const parts = [
    "好，我先查一下记忆库。",
    "\n⟦TC|test1|run|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|⟧\n",
    "\n⟦TC|test1|ok|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|842⟧\n",
    "查到了。再跑个命令确认一下。",
    "\n⟦TC|test2|run|commandExecution|运行命令|服务器命令|⟧\n",
    "\n⟦TC|test2|err|commandExecution|运行命令|退出码 1|1204⟧\n",
    "命令失败了，不过没关系，这是测试卡片。最后一张是文件修改：",
    "\n⟦TC|test3|run|fileChange|修改文件|文件变更|⟧\n",
    "\n⟦TC|test3|ok|fileChange|修改文件|共 2 处变更|⟧\n",
    "测试结束。",
  ];
  if (!stream) {
    return sendJson(res, 200, { id: completionId, object: "chat.completion", created, model: "veyan-test", choices: [{ index: 0, message: { role: "assistant", content: parts.join("") }, finish_reason: "stop" }], usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 } });
  }
  res.writeHead(200, { "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-store", Connection: "keep-alive" });
  const sse = (obj) => res.write(`data: ${JSON.stringify(obj)}\n\n`);
  sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta: { role: "assistant", content: "" }, finish_reason: null }] });
  for (const part of parts) {
    sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta: { content: part }, finish_reason: null }] });
    await new Promise(r => setTimeout(r, 700));
  }
  sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta: {}, finish_reason: "stop" }] });
  res.write("data: [DONE]\n\n");
  res.end();
}

'''
old = 'async function handleChat(body, res) {'
assert old in s
s = s.replace(old, test_fn + old + '\n  if (body.model === "veyan-test") return handleTestChat(body, res);', 1)
old = '      { id: "veyan", object: "model", created: 0, owned_by: "veyan" },'
assert old in s
s = s.replace(old, old + '\n      { id: "veyan-test", object: "model", created: 0, owned_by: "veyan" },', 1)

p.write_text(s)
print('patched ok')
