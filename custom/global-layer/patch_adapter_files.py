import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-adapter/adapter.js')
s = p.read_text()

old = 'import { spawn } from "node:child_process";'
assert old in s
s = s.replace(old, 'import { spawn, execFileSync } from "node:child_process";', 1)

# 1) helpers + contentToInput upgrade
old = """function contentToInput(content) {
  const input = [];
  if (typeof content === "string") return [{ type: "text", text: stripToolCards(content) }];
  for (const part of content || []) {
    if (part.type === "text") input.push({ type: "text", text: stripToolCards(part.text || "") });"""
assert old in s, 'contentToInput anchor'
new = """const INBOX_DIR = path.join(WORK_DIR, "inbox");
function safeName(n) { return String(n || "file").replace(/[\\\\/:*?"<>|\\u0000-\\u001f]/g, "_").slice(0, 120) || "file"; }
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
    else if (part.type === "file") { const r = filePartToInput(part); if (r) input.push(...r); }"""
s = s.replace(old, new, 1)

# 2) msgText placeholders for audio/file parts (seeding + fallback context)
old = """  let text = typeof m.content === "string" ? m.content : (m.content || []).filter(p => p.type === "text").map(p => p.text).join("\\n");"""
assert old in s, 'msgText anchor'
new = """  let text = typeof m.content === "string" ? m.content : (m.content || []).filter(p => p.type === "text").map(p => p.text).join("\\n");
  if (Array.isArray(m.content)) {
    const ph = [];
    for (const p of m.content) {
      if (p.type === "input_audio") ph.push(`[音频文件：${(p.name || (p.input_audio && p.input_audio.name) || "音频")}]`);
      else if (p.type === "file") ph.push(`[文件：${((p.file && (p.file.filename || p.file.name)) || "文件")}（在工作区 inbox/）]`);
    }
    if (ph.length) text = text ? `${text}\\n${ph.join("\\n")}` : ph.join("\\n");
  }"""
s = s.replace(old, new, 1)

# 3) body cap 20MB -> 60MB (audio history resends)
old = "if (size > 20_000_000) return sendError(res, 413, \"request too large\");"
assert old in s, 'cap anchor'
s = s.replace(old, "if (size > 60_000_000) return sendError(res, 413, \"request too large\");", 1)

p.write_text(s)
print('patched ok')
