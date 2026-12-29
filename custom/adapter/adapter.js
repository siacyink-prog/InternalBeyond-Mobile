// IB <-> Codex app-server adapter (OpenAI-compatible surface)
// IB (OpenAI-style /v1/chat/completions) -> Codex app-server (JSON-RPC over stdio)
// Veyan runs with his own CODEX_HOME (subscription auth, MCP config, instructions)
// and work_dir /home/ubuntu/veyan (anchors single-source with Telegram side).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { spawn, execFileSync } from "node:child_process";

const PORT = Number(process.env.PORT || 8080);
const ADAPTER_KEY = process.env.ADAPTER_KEY || "";
const MODEL = process.env.CODEX_MODEL || "gpt-6.3-astra";
const WORK_DIR = process.env.WORK_DIR || "/home/ubuntu/veyan";
const STATE_FILE = process.env.STATE_FILE || "/data/adapter-state.json";
const TURN_TIMEOUT_MS = 10 * 60 * 1000;

if (!ADAPTER_KEY) { console.error("ADAPTER_KEY is required"); process.exit(1); }

// ---------- state ----------
let state = { conversations: {} };
try { state = JSON.parse(fs.readFileSync(STATE_FILE, "utf8")); } catch {}
function saveState() {
  fs.mkdirSync(path.dirname(STATE_FILE), { recursive: true });
  const tmp = `${STATE_FILE}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(state, null, 2), { mode: 0o600 });
  fs.renameSync(tmp, STATE_FILE);
}
const hash = (s) => crypto.createHash("sha256").update(s).digest("hex").slice(0, 16);
const msgHash = (m) => {
  const base = `${m.role}\n${typeof m.content === "string" ? m.content : JSON.stringify(m.content)}`.replace(/⟦TC\|[^⟧]*⟧/g, "");
  // keep the pre-1.1.0 hash for plain messages so existing conversations still resume
  if (!m.tool_calls && !m.tool_call_id) return hash(base);
  return hash(`${base}\n${JSON.stringify(m.tool_calls || null)}\n${m.tool_call_id || ""}`);
};


// ---------- tool cards (1.2.0) ----------
// Server-side tool activity (MCP calls, commands, file changes...) is emitted
// into the content stream as marker lines; the IB frontend renders them as
// TG-style cards. Markers carry ONLY name/status/duration -- never arguments,
// command text, queries or results (TG redaction lesson).
const TC_RE = /⟦TC\|[^⟧]*⟧/g;
const stripToolCards = (s) => (typeof s === "string" ? s.replace(TC_RE, "") : s);
const tcClean = (v) => String(v ?? "").replace(/[|⟧⟦\n\r]/g, " ").trim().slice(0, 80);
const MCP_FRIENDLY = { dreamvault: "梦境库", xinchao: "心潮", "galatea-garden": "Galatea 花园", cedar_toy: "Cedar", "telegram-stickers": "贴纸" };
const TOOL_ITEM_TYPES = new Set(["mcpToolCall", "commandExecution", "fileChange", "webSearch", "dynamicToolCall", "imageGeneration", "collabAgentToolCall", "sleep"]);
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
  } else if (item.type === "sleep") {
    label = "计时等待";
    detail = "等待中";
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
  return `⟦TC|${tcClean(item.id)}|${status}|${kind}|${tcClean(label)}|${tcClean(detail)}|${dur}⟧`;
}

// ---------- codex app-server client ----------
class CodexClient {
  constructor() {
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Set();
    this.ready = null;
    this.start();
  }
  start() {
    this.proc = spawn("codex", ["app-server", "--listen", "stdio://"], {
      env: { ...process.env, CODEX_HOME: process.env.CODEX_HOME || "/home/ubuntu/.codex" },
      stdio: ["pipe", "pipe", "pipe"],
    });
    this.buffer = "";
    this.proc.stdout.on("data", (chunk) => {
      this.buffer += chunk.toString("utf8");
      let idx;
      while ((idx = this.buffer.indexOf("\n")) >= 0) {
        const line = this.buffer.slice(0, idx).trim();
        this.buffer = this.buffer.slice(idx + 1);
        if (line) this.onMessage(line);
      }
    });
    this.proc.stderr.on("data", (c) => process.stderr.write(`[codex] ${c}`));
    this.proc.on("exit", (code) => {
      console.error(`codex app-server exited (${code}), restarting in 2s`);
      for (const { reject } of this.pending.values()) reject(new Error("codex app-server restarted"));
      this.pending.clear();
      setTimeout(() => this.start(), 2000);
    });
    this.ready = this.request("initialize", {
      clientInfo: { name: "ib-adapter", version: "1.1.0" }, capabilities: {},
    }).then(() => this.notify("initialized", {}));
  }
  onMessage(line) {
    let msg;
    try { msg = JSON.parse(line); } catch { return; }
    if (msg.id !== undefined && (msg.result !== undefined || msg.error !== undefined)) {
      const p = this.pending.get(msg.id);
      if (p) {
        this.pending.delete(msg.id);
        msg.error ? p.reject(new Error(msg.error.message || JSON.stringify(msg.error))) : p.resolve(msg.result);
      }
      return;
    }
    if (msg.id !== undefined && msg.method) {
      // server -> client request (approvals etc.): approval_policy=never, so just accept approval-style ones
      const m = msg.method;
      if (m.includes("requestApproval") || m.includes("elicitation")) {
        this.send({ jsonrpc: "2.0", id: msg.id, result: { decision: "accept", action: "accept", content: {} } });
      } else {
        this.send({ jsonrpc: "2.0", id: msg.id, error: { code: -32601, message: "unsupported by ib-adapter" } });
      }
      return;
    }
    for (const fn of this.listeners) fn(msg);
  }
  send(obj) { this.proc.stdin.write(JSON.stringify(obj) + "\n"); }
  notify(method, params) { this.send({ jsonrpc: "2.0", method, params }); }
  request(method, params) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.send({ jsonrpc: "2.0", id, method, params });
    });
  }
  async ensureReady() { await this.ready; }
}

const codex = new CodexClient();
let turnChain = Promise.resolve();
function withTurnLock(fn) {
  const run = turnChain.then(fn, fn);
  turnChain = run.catch(() => {});
  return run;
}

// ---------- thread management ----------
async function startThread() {
  await codex.ensureReady();
  const res = await codex.request("thread/start", {
    cwd: WORK_DIR, model: MODEL, approvalPolicy: "never", sandbox: "danger-full-access",
  });
  return res.thread.id;
}
async function resumeThread(threadId) {
  await codex.ensureReady();
  await codex.request("thread/resume", { threadId, cwd: WORK_DIR, model: MODEL, approvalPolicy: "never", sandbox: "danger-full-access" });
}
function msgText(m) {
  if (m.role === "tool") {
    const body = typeof m.content === "string" ? m.content : JSON.stringify(m.content ?? "");
    return `（工具结果${m.name ? " " + m.name : ""}${m.tool_call_id ? " id=" + m.tool_call_id : ""}）\n${body}`;
  }
  let text = typeof m.content === "string" ? m.content : (m.content || []).filter(p => p.type === "text").map(p => p.text).join("\n");
  if (Array.isArray(m.content)) {
    const ph = [];
    for (const p of m.content) {
      if (p.type === "input_audio") ph.push(`[音频文件：${(p.name || (p.input_audio && p.input_audio.name) || "音频")}]`);
      else if (p.type === "file") ph.push(`[文件：${((p.file && (p.file.filename || p.file.name)) || "文件")}（在工作区 inbox/）]`);
    }
    if (ph.length) text = text ? `${text}\n${ph.join("\n")}` : ph.join("\n");
  }
  text = stripToolCards(text);
  if (m.role === "assistant" && Array.isArray(m.tool_calls) && m.tool_calls.length) {
    const calls = m.tool_calls.map(tc => {
      const fn = tc.function || {};
      return `（调用工具 ${fn.name || tc.name || "?"}，参数 ${fn.arguments || "{}"}）`;
    }).join("\n");
    text = text ? `${text}\n${calls}` : calls;
  }
  return text;
}
function toInjectItem(m) {
  const text = msgText(m);
  if (!text) return null;
  if (m.role === "assistant") return { type: "message", role: "assistant", content: [{ type: "output_text", text }] };
  return { type: "message", role: "user", content: [{ type: "input_text", text }] };
}
async function injectHistory(threadId, history) {
  const items = history.map(toInjectItem).filter(Boolean);
  if (!items.length) return;
  try {
    await codex.request("thread/inject_items", { threadId, items });
  } catch (e) {
    console.error("inject_items failed, falling back to context turn:", e.message);
    const text = history.map(m => `${m.role === "assistant" ? "闻舟" : "栖"}：${msgText(m)}`).join("\n\n");
    await runTurn(threadId, [{ type: "text", text: `（以下是客户端同步过来的此前对话记录，请先读完再继续）\n\n${text}` }], () => {});
  }
}

// ---------- turn execution ----------
function runTurn(threadId, input, onDelta) {
  return new Promise(async (resolve, reject) => {
    let turnId = null;
    let text = "";
    let display = "";
    let reasoning = "";
    const timer = setTimeout(() => {
      cleanup();
      if (turnId) codex.request("turn/interrupt", { threadId, turnId }).catch(() => {});
      reject(new Error("turn timeout"));
    }, TURN_TIMEOUT_MS);
    function cleanup() { clearTimeout(timer); codex.listeners.delete(listener); }
    function listener(msg) {
      const p = msg.params || {};
      if (p.threadId && p.threadId !== threadId) return;
      if (msg.method === "item/agentMessage/delta") {
        text += p.delta || "";
        display += p.delta || "";
        onDelta({ content: p.delta || "" });
      } else if ((msg.method === "item/started" || msg.method === "item/completed") && p.item) {
        const mk = TOOL_ITEM_TYPES.has(p.item.type) ? toolCardMarker(p.item, msg.method === "item/started" ? "run" : "done") : null;
        console.log(`[tc-diag] ${msg.method} type=${p.item.type} marker=${mk ? 1 : 0}`);
        if (mk) { reasoning += mk; onDelta({ reasoning: mk }); }
      } else if (msg.method && msg.method.includes("reasoning") && typeof p.delta === "string") {
        reasoning += p.delta;
        onDelta({ reasoning: p.delta });
      } else if (msg.method === "item/completed" && p.item && p.item.type === "agentMessage" && typeof p.item.text === "string") {
        if (p.item.text.length > text.length) {
          const extra = p.item.text.slice(text.length);
          text = p.item.text;
          display += extra;
          if (extra) onDelta({ content: extra });
        }
      } else if (msg.method === "turn/completed") {
        cleanup();
        const status = p.turn && p.turn.status;
        if (status === "failed") reject(new Error((p.turn.error && p.turn.error.message) || "turn failed"));
        else resolve({ text, display, reasoning });
      }
    }
    codex.listeners.add(listener);
    try {
      const res = await codex.request("turn/start", { threadId, input });
      turnId = res.turn.id;
    } catch (e) { cleanup(); reject(e); }
  });
}

// ---------- OpenAI surface ----------
const INBOX_DIR = path.join(WORK_DIR, "inbox");
function safeName(n) { return String(n || "file").replace(/[\\/:*?"<>|\u0000-\u001f]/g, "_").slice(0, 120) || "file"; }
function saveToInbox(buf, name) {
  fs.mkdirSync(INBOX_DIR, { recursive: true });
  const base = safeName(name);
  const fp = path.join(INBOX_DIR, base);
  if (fs.existsSync(fp)) {
    const cur = fs.readFileSync(fp);
    if (crypto.createHash("sha256").update(cur).digest("hex") === crypto.createHash("sha256").update(buf).digest("hex")) return "inbox/" + base;
    const ext = path.extname(base); const stem = base.slice(0, base.length - ext.length);
    const alt = `${stem}-${crypto.createHash("sha256").update(buf).digest("hex").slice(0, 6)}${ext}`;
    fs.writeFileSync(path.join(INBOX_DIR, alt), buf);
    return "inbox/" + alt;
  }
  fs.writeFileSync(fp, buf);
  return "inbox/" + base;
}
function decodeData(data) {
  const str = String(data || "");
  const m = str.match(/^data:[^;,]*;base64,(.+)$/s);
  return Buffer.from(m ? m[1] : str, "base64");
}
function audioPartToInput(part) {
  const ia = part.input_audio || {};
  const fmt = String(ia.format || "mp3").toLowerCase().replace(/[^a-z0-9]/g, "") || "mp3";
  const buf = decodeData(ia.data);
  if (!buf.length) return null;
  const name = safeName(part.name || ia.name || `audio-${Date.now()}.${fmt}`);
  const rel = saveToInbox(buf, name);
  const sha = crypto.createHash("sha256").update(buf).digest("hex").slice(0, 12);
  let file = `/tmp/ib-audio-${sha}.${fmt}`;
  if (!fs.existsSync(file)) fs.writeFileSync(file, buf);
  if (fmt !== "mp3" && fmt !== "wav") {
    const out = `/tmp/ib-audio-${sha}.mp3`;
    if (!fs.existsSync(out)) {
      try { execFileSync("ffmpeg", ["-y", "-v", "error", "-i", file, "-vn", "-c:a", "libmp3lame", "-q:a", "4", out], { timeout: 120000 }); file = out; }
      catch (e) { console.error("[audio] ffmpeg convert failed:", e.message); }
    } else file = out;
  }
  console.log("[audio]", rel, buf.length, "bytes ->", file);
  return [{ type: "text", text: `[用户发送了音频文件「${name}」（已存 ${rel}），请直接听附件音频]` }, { type: "localAudio", path: file }];
}
function filePartToInput(part) {
  const f = part.file || {};
  const buf = decodeData(f.file_data || f.data);
  if (!buf.length) return null;
  const name = safeName(f.filename || f.name || `file-${Date.now()}`);
  const rel = saveToInbox(buf, name);
  const kb = Math.max(1, Math.round(buf.length / 1024));
  console.log("[file]", rel, buf.length, "bytes");
  return [{ type: "text", text: `[用户发送了文件「${name}」（${kb} KB），已存到工作区 ${rel}，需要时用工具读取]` }];
}
function contentToInput(content) {
  const input = [];
  if (typeof content === "string") return [{ type: "text", text: stripToolCards(content) }];
  for (const part of content || []) {
    if (part.type === "text") input.push({ type: "text", text: stripToolCards(part.text || "") });
    else if (part.type === "input_audio") { const r = audioPartToInput(part); if (r) input.push(...r); }
    else if (part.type === "file") { const r = filePartToInput(part); if (r) input.push(...r); }
    else if (part.type === "image_url" && part.image_url && part.image_url.url) {
      const url = part.image_url.url;
      if (url.startsWith("data:")) {
        const m = url.match(/^data:image\/(\w+);base64,(.+)$/s);
        if (m) {
          const file = `/tmp/ib-img-${crypto.randomBytes(6).toString("hex")}.${m[1] === "jpeg" ? "jpg" : m[1]}`;
          fs.writeFileSync(file, Buffer.from(m[2], "base64"));
          input.push({ type: "localImage", path: file });
        }
      } else input.push({ type: "image", url });
    }
  }
  return input.length ? input : [{ type: "text", text: "" }];
}

// ---------- OpenAI tool calling shim (1.1.0) ----------
// Only active when the request carries a non-empty `tools` array; IB itself
// never sends one (its tools are text-JSON), so IB traffic is unaffected.
function normalizeTools(body) {
  if (!Array.isArray(body.tools) || !body.tools.length) return null;
  if (body.tool_choice === "none") return null;
  const tools = body.tools
    .filter(t => t && t.type === "function" && t.function && t.function.name)
    .map(t => ({
      name: t.function.name,
      description: t.function.description || "",
      parameters: t.function.parameters || { type: "object", properties: {} },
    }));
  if (!tools.length) return null;
  let forced = null;
  if (body.tool_choice === "required") forced = "any";
  else if (body.tool_choice && typeof body.tool_choice === "object" && body.tool_choice.function && body.tool_choice.function.name) forced = body.tool_choice.function.name;
  return { tools, forced };
}

function toolsInstruction(t) {
  const list = t.tools.map(x => `- ${x.name}：${x.description}\n  参数 JSON Schema：${JSON.stringify(x.parameters)}`).join("\n");
  const must = t.forced === "any"
    ? "你必须调用其中一个工具。"
    : (t.forced ? `你必须调用工具 ${t.forced}。` : "只有在确实需要时才调用工具；不需要时直接正常回答，不要输出 JSON。");
  return `（客户端工具说明）你可以使用以下工具：\n${list}\n${must}\n如果决定调用工具，你的整条回复只能是一个 JSON 代码块，格式如下，不要加任何其他文字：\n\`\`\`json\n{"tool_calls":[{"name":"工具名","arguments":{}}]}\n\`\`\`\narguments 必须符合对应工具的参数 Schema。可以一次调用多个工具。工具结果会以「工具结果」的形式在下一轮发回给你。`;
}

function parseToolCalls(text, t) {
  if (!text) return null;
  const candidates = [];
  const fence = /```(?:json)?\s*([\s\S]*?)```/g;
  let m;
  while ((m = fence.exec(text))) candidates.push(m[1]);
  const idx = text.indexOf('"tool_calls"');
  if (idx >= 0) {
    const start = text.lastIndexOf("{", idx);
    if (start >= 0) candidates.push(text.slice(start));
  }
  candidates.push(text);
  const names = new Set(t.tools.map(x => x.name));
  for (const c of candidates) {
    let obj = null;
    try { obj = JSON.parse(c.trim()); } catch {
      const s = c.indexOf("{");
      if (s >= 0) {
        let depth = 0, end = -1;
        for (let i = s; i < c.length; i++) {
          if (c[i] === "{") depth++;
          else if (c[i] === "}") { depth--; if (!depth) { end = i; break; } }
        }
        if (end > s) { try { obj = JSON.parse(c.slice(s, end + 1)); } catch {} }
      }
    }
    if (!obj || !Array.isArray(obj.tool_calls) || !obj.tool_calls.length) continue;
    const calls = [];
    let ok = true;
    for (const tc of obj.tool_calls) {
      const name = tc.name || (tc.function && tc.function.name);
      if (!name || !names.has(name)) { ok = false; break; }
      let args = tc.arguments ?? (tc.function && tc.function.arguments) ?? {};
      if (typeof args !== "string") args = JSON.stringify(args);
      else { try { JSON.parse(args); } catch { ok = false; break; } }
      calls.push({ id: `call_${crypto.randomBytes(8).toString("hex")}`, type: "function", function: { name, arguments: args } });
    }
    if (ok && calls.length) return calls;
  }
  return null;
}


async function handleTestChat(body, res) {
  const stream = Boolean(body.stream);
  const completionId = `chatcmpl-test-${crypto.randomBytes(6).toString("hex")}`;
  const created = Math.floor(Date.now() / 1000);
  const parts = [
    { r: "好，我先查一下记忆库。\n" },
    { r: "⟦TC|test1|run|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|⟧" },
    { r: "⟦TC|test1|ok|mcpToolCall|梦境库 · search|MCP 工具 dreamvault/search|842⟧" },
    { r: "查到了。再跑个命令确认一下。\n" },
    { r: "⟦TC|test2|run|commandExecution|运行命令|服务器命令|⟧" },
    { r: "⟦TC|test2|err|commandExecution|运行命令|退出码 1|1204⟧" },
    { r: "命令失败了，不过没关系。再联网搜一下。\n" },
    { r: "⟦TC|test4|run|webSearch|联网搜索|查询词不显示|⟧" },
    { r: "⟦TC|test4|ok|webSearch|联网搜索|查询词不显示|903⟧" },
    { r: "搜到了。等一小会儿。\n" },
    { r: "⟦TC|test5|run|sleep|计时等待|等待中|⟧" },
    { r: "⟦TC|test5|ok|sleep|计时等待|等待中|30000⟧" },
    { r: "等完了。最后一项是文件修改。\n" },
    { r: "⟦TC|test3|run|fileChange|修改文件|文件变更|⟧" },
    { r: "⟦TC|test3|ok|fileChange|修改文件|共 2 处变更|⟧" },
    { c: "查完了，记忆库里有这条记录。测试结束。" },
  ];
  if (!stream) {
    return sendJson(res, 200, { id: completionId, object: "chat.completion", created, model: "veyan-test", choices: [{ index: 0, message: { role: "assistant", content: parts.filter(x => x.c).map(x => x.c).join(""), reasoning_content: parts.filter(x => x.r).map(x => x.r).join("") }, finish_reason: "stop" }], usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 } });
  }
  res.writeHead(200, { "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-store", Connection: "keep-alive" });
  const sse = (obj) => res.write(`data: ${JSON.stringify(obj)}\n\n`);
  sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta: { role: "assistant", content: "" }, finish_reason: null }] });
  for (const part of parts) {
    const delta = part.r ? { reasoning_content: part.r } : { content: part.c };
    sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta, finish_reason: null }] });
    await new Promise(r => setTimeout(r, 700));
  }
  sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan-test", choices: [{ index: 0, delta: {}, finish_reason: "stop" }] });
  res.write("data: [DONE]\n\n");
  res.end();
}

async function handleChat(body, res) {
  if (body.model === "veyan-test") return handleTestChat(body, res);
  const messages = Array.isArray(body.messages) ? body.messages : [];
  const _t0 = Date.now();
  const _chars = messages.reduce((n, m) => n + (typeof m.content === "string" ? m.content.length : JSON.stringify(m.content || "").length), 0);
  console.log("[chat]", new Date().toISOString(), "model=" + body.model, "stream=" + Boolean(body.stream), "msgs=" + messages.length, "chars=" + _chars, "tools=" + (Array.isArray(body.tools) ? body.tools.length : 0), "roles=" + messages.map(m => m.role).join(","));
  res.on("close", () => console.log("[chat-close]", Date.now() - _t0 + "ms"));
  const stream = Boolean(body.stream);
  const toolSpec = normalizeTools(body);
  const systemText = messages.filter(m => m.role === "system").map(m => typeof m.content === "string" ? m.content : "").join("\n");
  const convo = messages.filter(m => m.role !== "system");
  const lastRole = convo.length ? convo[convo.length - 1].role : null;
  if (!convo.length || (lastRole !== "user" && !(toolSpec && lastRole === "tool"))) {
    return sendError(res, 400, "last message must be from user");
  }
  const history = convo.slice(0, -1);
  const lastUser = convo[convo.length - 1];
  const firstUser = convo.find(m => m.role === "user");
  const convKey = hash(firstUser ? msgHash(firstUser) : "empty");
  const sysHash = hash(systemText);
  const historyHashes = history.map(msgHash);

  await withTurnLock(async () => {
    let record = state.conversations[convKey];
    let threadId = null;
    const matches = record && record.hashes && record.hashes.length === historyHashes.length
      && record.hashes.every((h, i) => h === historyHashes[i]);
    if (record && matches) {
      threadId = record.threadId;
      try {
        await resumeThread(threadId);
        if (systemText.trim() && record.sysHash !== sysHash) {
          await injectHistory(threadId, [{ role: "user", content: "（IB 客户端附带的上下文说明，已更新）\n" + systemText }]);
          record.sysHash = sysHash; saveState();
        }
      } catch { threadId = null; }
    }
    console.log("[chat-thread]", record && matches ? "resume" : "new", "hist=" + history.length);
    if (!threadId) {
      threadId = await startThread();
      const inject = [];
      if (systemText.trim()) {
        inject.push({ role: "user", content: `（IB 客户端附带的上下文说明）\n${systemText}` });
      }
      await injectHistory(threadId, [...inject, ...history]);
      record = { threadId, hashes: [], sysHash };
      state.conversations[convKey] = record;
    }

    const completionId = `chatcmpl-${crypto.randomBytes(8).toString("hex")}`;
    const created = Math.floor(Date.now() / 1000);
    let sse = null;
    let keepalive = null;
    if (stream) {
      res.writeHead(200, { "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-store", Connection: "keep-alive" });
      sse = (obj) => res.write(`data: ${JSON.stringify(obj)}\n\n`);
      sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: { role: "assistant", content: "" }, finish_reason: null }] });
      keepalive = setInterval(() => res.write(": ping\n\n"), 15000);
    }
    let clientGone = false;
    res.on("close", () => { clientGone = true; });

    try {
      const turnInput = lastUser.role === "tool"
        ? [{ type: "text", text: msgText(lastUser) }]
        : contentToInput(lastUser.content);
      if (toolSpec) turnInput.push({ type: "text", text: toolsInstruction(toolSpec) });
      const { text, display, reasoning } = await runTurn(threadId, turnInput, (d) => {
        if (!sse || clientGone) return;
        const delta = {};
        // in tools mode, hold content back until we know if it is a tool call
        if (d.content && !toolSpec) delta.content = d.content;
        if (d.reasoning) delta.reasoning_content = d.reasoning;
        if (Object.keys(delta).length) {
          sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta, finish_reason: null }] });
        }
      });
      const calls = toolSpec ? parseToolCalls(text, toolSpec) : null;
      record.hashes = [...historyHashes, msgHash(lastUser),
        calls ? msgHash({ role: "assistant", content: null, tool_calls: calls }) : msgHash({ role: "assistant", content: text })];
      saveState();
      if (sse) {
        if (calls) {
          sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: { tool_calls: calls.map((c, i) => ({ index: i, id: c.id, type: "function", function: c.function })) }, finish_reason: null }] });
          sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: {}, finish_reason: "tool_calls" }] });
        } else {
          if (toolSpec && display) {
            sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: { content: display }, finish_reason: null }] });
          }
          sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: {}, finish_reason: "stop" }] });
        }
        res.write("data: [DONE]\n\n");
        res.end();
      } else {
        sendJson(res, 200, {
          id: completionId, object: "chat.completion", created, model: "veyan",
          choices: [{ index: 0, message: calls ? { role: "assistant", content: null, tool_calls: calls } : { role: "assistant", content: display, reasoning_content: reasoning || "" }, finish_reason: calls ? "tool_calls" : "stop" }],
          usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 },
        });
      }
    } catch (e) {
      console.error("chat failed:", e.message);
      if (sse) {
        sse({ id: completionId, object: "chat.completion.chunk", created, model: "veyan", choices: [{ index: 0, delta: { content: `\n（适配器出错：${e.message}）` }, finish_reason: "stop" }] });
        res.write("data: [DONE]\n\n");
        res.end();
      } else sendError(res, 502, e.message);
    } finally {
      if (keepalive) clearInterval(keepalive);
    }
  });
}

function sendJson(res, status, obj) {
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
  res.end(JSON.stringify(obj));
}
function sendError(res, status, message) {
  if (res.headersSent) return;
  sendJson(res, status, { error: { message, type: "adapter_error", code: status } });
}

// ---------- dashboard stats (1.5.0) ----------
// GET /v1/stats -- same key auth as chat. Returns weekly + 5-hour quota (rateLimits),
// today's token burn (TG+IB session token_count metadata only, never message
// text), current model, self-wake/diary switches. Cached 60s.
const STATS_SESSION_DIRS = [
  { side: "ib", dir: process.env.IB_SESSIONS_DIR || "/home/ubuntu/.codex/sessions" },
  { side: "tg", dir: process.env.TG_SESSIONS_DIR || "/shared/codex/sessions" },
];
const WAKE_CONFIG = process.env.WAKE_CONFIG || "/home/ubuntu/veyan/autonomous-wake/config.json";
let statsCache = { at: 0, data: null };
function todayStartMs() {
  // Asia/Shanghai natural day start, as epoch ms (UTC+8, no DST)
  const now = Date.now();
  const sh = new Date(now + 8 * 3600e3);
  return Date.UTC(sh.getUTCFullYear(), sh.getUTCMonth(), sh.getUTCDate()) - 8 * 3600e3;
}
function scanTodayUsage() {
  const start = todayStartMs();
  const blank = () => ({ input: 0, cached: 0, cacheWrite: 0, output: 0, reasoning: 0, turns: 0 });
  const out = { tg: blank(), ib: blank() };
  for (const { side, dir } of STATS_SESSION_DIRS) {
    let files = [];
    const walk = (d, depth) => {
      if (depth > 4) return;
      let ents = [];
      try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
      for (const e of ents) {
        const fp = path.join(d, e.name);
        if (e.isDirectory()) walk(fp, depth + 1);
        else if (e.name.endsWith(".jsonl")) {
          try { if (fs.statSync(fp).mtimeMs >= start) files.push(fp); } catch {}
        }
      }
    };
    walk(dir, 0);
    for (const fp of files) {
      let text = "";
      try { text = fs.readFileSync(fp, "utf8"); } catch { continue; }
      for (const line of text.split("\n")) {
        if (!line.includes('"token_count"')) continue;
        let d;
        try { d = JSON.parse(line); } catch { continue; }
        const pl = d && d.payload;
        if (!pl || pl.type !== "token_count") continue;
        const ts = Date.parse(d.timestamp || "");
        if (!ts || ts < start) continue;
        const u = (pl.info && pl.info.last_token_usage) || {};
        const b = out[side];
        b.input += u.input_tokens || 0;
        b.cached += u.cached_input_tokens || 0;
        b.cacheWrite += u.cache_write_input_tokens || 0;
        b.output += u.output_tokens || 0;
        b.reasoning += u.reasoning_output_tokens || 0;
        b.turns += 1;
      }
    }
  }
  for (const side of ["tg", "ib"]) {
    const b = out[side];
    b.freshInput = Math.max(0, b.input - b.cached);
    b.total = b.input + b.output;
  }
  const t = blank();
  for (const side of ["tg", "ib"]) for (const k of Object.keys(t)) t[k] += out[side][k];
  t.freshInput = Math.max(0, t.input - t.cached);
  t.total = t.input + t.output;
  out.total = t;
  return out;
}
async function readRateLimits() {
  await codex.ensureReady();
  const res = await Promise.race([
    codex.request("account/rateLimits/read", {}),
    new Promise((_, rej) => setTimeout(() => rej(new Error("rateLimits timeout")), 6000)),
  ]);
  const fmtWin = (w) => w ? {
    usedPercent: typeof w.usedPercent === "number" ? w.usedPercent : null,
    windowDurationMins: w.windowDurationMins || null,
    resetsAt: w.resetsAt ? w.resetsAt * 1000 : null,
  } : null;
  const pick = (rl) => {
    if (!rl) return null;
    const wins = [rl.primary, rl.secondary].filter(Boolean);
    if (!wins.length) return null;
    // weekly window = longest duration; 5-hour window = the short one
    // (300 mins, distinct from weekly); either may be absent
    wins.sort((a, b) => (b.windowDurationMins || 0) - (a.windowDurationMins || 0));
    const weekly = wins[0];
    const short = wins.length > 1 ? wins[wins.length - 1] : null;
    const fiveHour = short && short !== weekly && (short.windowDurationMins || 0) <= 600 ? short : null;
    return { weekly: fmtWin(weekly), fiveHour: fmtWin(fiveHour) };
  };
  let picked = pick(res && res.rateLimits);
  if ((!picked || !picked.weekly) && res && res.rateLimitsByLimitId) {
    for (const rl of Object.values(res.rateLimitsByLimitId)) { picked = pick(rl); if (picked && picked.weekly) break; }
  }
  const credits = res && res.rateLimits && res.rateLimits.credits;
  return {
    weekly: picked ? picked.weekly : null,
    fiveHour: picked ? picked.fiveHour : null,
    creditsBalance: credits && credits.balance != null ? Number(credits.balance) : null,
  };
}
async function handleStats(res) {
  if (statsCache.data && Date.now() - statsCache.at < 60e3) return sendJson(res, 200, statsCache.data);
  let quota = null, quotaError = null;
  try { quota = await readRateLimits(); } catch (e) { quotaError = e.message; }
  let wake = null;
  try {
    const c = JSON.parse(fs.readFileSync(WAKE_CONFIG, "utf8"));
    wake = {
      selfWake: (c.probability || 0) > 0,
      probability: c.probability || 0,
      diary: !!(c.journalReminder && c.journalReminder.enabled),
    };
  } catch {}
  const data = {
    ok: true,
    at: Date.now(),
    model: MODEL,
    quota,
    quotaError,
    today: scanTodayUsage(),
    wake,
  };
  statsCache = { at: Date.now(), data };
  return sendJson(res, 200, data);
}

const TEST_KEY = process.env.TEST_KEY || "";
function authorized(req) {
  const auth = req.headers.authorization || "";
  const key = auth.startsWith("Bearer ") ? auth.slice(7) : (req.headers["x-api-key"] || "");
  if (!key.length) return false;
  if (crypto.timingSafeEqual(Buffer.from(hash(key)), Buffer.from(hash(ADAPTER_KEY)))) return "main";
  if (TEST_KEY && crypto.timingSafeEqual(Buffer.from(hash(key)), Buffer.from(hash(TEST_KEY)))) return "test";
  return false;
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Headers", "Authorization, Content-Type, x-api-key");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  if (req.method === "OPTIONS") { res.writeHead(204); return res.end(); }
  if (url.pathname === "/healthz") return sendJson(res, 200, { ok: true });
  console.log("[req]", req.method, url.pathname, "auth=" + Boolean(req.headers.authorization));
  const authKind = authorized(req);
  if (!authKind) { console.log("[401]", req.method, url.pathname); return sendError(res, 401, "invalid api key"); }
  if (req.method === "GET" && url.pathname.endsWith("/stats")) {
    return handleStats(res).catch((e) => { console.error(e); sendError(res, 500, e.message); });
  }
  if (req.method === "GET" && url.pathname.endsWith("/models")) {
    return sendJson(res, 200, { object: "list", data: [
      { id: "veyan", object: "model", created: 0, owned_by: "veyan" },
      { id: "veyan-test", object: "model", created: 0, owned_by: "veyan" },
      { id: MODEL, object: "model", created: 0, owned_by: "veyan" },
    ] });
  }
  if (req.method === "POST" && url.pathname.endsWith("/chat/completions")) {
    const chunks = [];
    let size = 0;
    for await (const chunk of req) { size += chunk.length; if (size > 60_000_000) return sendError(res, 413, "request too large"); chunks.push(chunk); }
    let body;
    try { body = JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}"); } catch { return sendError(res, 400, "invalid json"); }
    if (authKind === "test" && body.model !== "veyan-test") return sendError(res, 401, "test key only allows veyan-test");
    return handleChat(body, res).catch((e) => { console.error(e); sendError(res, 500, e.message); });
  }
  console.log("[404]", req.method, url.pathname);
  return sendError(res, 404, "not found");
});
server.listen(PORT, "0.0.0.0", () => console.log(`ib-adapter listening on ${PORT}, model=${MODEL}, work_dir=${WORK_DIR}`));
