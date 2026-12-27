/* IB CORS relay (Node port of IB GUIDE Worker v4 semantics).
   GET /cors/?k=KEY&u=<encoded target>
   - forwards request server-side, adds CORS headers
   - maps X-IB-Cookie/Referer/UA to real headers, returns Set-Cookie as X-IB-Set-Cookie
   - X-IB-Redirect: manual -> 3xx becomes 200 with X-IB-Status/X-IB-Location
*/
const http = require("http");

const PORT = parseInt(process.env.PORT || "8080", 10);
const KEY = process.env.RELAY_KEY || "";
const ALLOW_EXACT = new Set([
  "music.163.com", "interface.music.163.com", "y.music.163.com",
  "mcp.mcd.cn", "gwmcp.lkcoffee.com", "open.bigmodel.cn",
  "open.weixin.qq.com", "ssl.ptlogin2.qq.com", "ssl.ptlogin2.graph.qq.com", "graph.qq.com",
  "mcp.didichuxing.com", "restapi.amap.com",
]);
function hostAllowed(h) {
  if (ALLOW_EXACT.has(h)) return true;
  if (h.endsWith(".music.163.com")) return true;
  return false;
}
function corsHeaders(req) {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "*",
    "Access-Control-Allow-Headers": req.headers["access-control-request-headers"] || "*",
    "Access-Control-Expose-Headers": "*",
  };
}
function sendText(res, status, text, req) {
  const h = corsHeaders(req);
  h["Content-Type"] = "text/plain; charset=utf-8";
  res.writeHead(status, h);
  res.end(text);
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  if (url.pathname === "/cors/healthz") { res.writeHead(200, { "Content-Type": "application/json" }); res.end('{"ok":true}'); return; }
  if (req.method === "OPTIONS") { res.writeHead(204, corsHeaders(req)); res.end(); return; }
  const u = url.searchParams.get("u");
  if (!u) return sendText(res, 400, "missing u", req);
  if (KEY && url.searchParams.get("k") !== KEY) return sendText(res, 403, "forbidden", req);
  let t;
  try { t = new URL(u); } catch (e) { return sendText(res, 400, "bad u", req); }
  if (!/^https?:$/.test(t.protocol)) return sendText(res, 400, "bad protocol", req);
  if (!hostAllowed(t.hostname)) return sendText(res, 403, "host not allowed", req);

  const h = {};
  for (const [k, v] of Object.entries(req.headers)) h[k.toLowerCase()] = v;
  ["origin", "referer", "host", "cf-connecting-ip", "x-forwarded-for", "x-real-ip", "cf-ray", "cf-visitor", "cf-ipcountry", "cf-worker", "connection", "content-length"].forEach((k) => delete h[k]);
  const ip = (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || req.socket.remoteAddress || "";
  if (ip) { h["x-real-ip"] = ip; h["x-forwarded-for"] = ip; }
  for (const [a, b] of [["x-ib-cookie", "cookie"], ["x-ib-referer", "referer"], ["x-ib-ua", "user-agent"]]) {
    if (h[a] != null) { h[b] = h[a]; delete h[a]; }
  }
  const manual = h["x-ib-redirect"] === "manual";
  delete h["x-ib-redirect"];

  let body;
  if (!["GET", "HEAD"].includes(req.method)) {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    body = Buffer.concat(chunks);
  }
  let p;
  try {
    p = await fetch(t.toString(), { method: req.method, headers: h, body, redirect: manual ? "manual" : "follow" });
  } catch (e) {
    return sendText(res, 502, "upstream fetch failed: " + String(e && e.message || e).slice(0, 200), req);
  }
  const buf = Buffer.from(await p.arrayBuffer());
  const o = {};
  p.headers.forEach((v, k) => {
    const lk = k.toLowerCase();
    if (["set-cookie", "content-encoding", "content-length", "transfer-encoding", "connection"].includes(lk)) return;
    o[lk] = v;
  });
  let sc = [];
  try { if (typeof p.headers.getSetCookie === "function") sc = p.headers.getSetCookie(); } catch (e) {}
  if (!sc.length && p.headers.get("set-cookie")) sc = [p.headers.get("set-cookie")];
  if (sc.length) o["x-ib-set-cookie"] = sc.join(", ");
  o["x-ib-status"] = String(p.status);
  const loc = p.headers.get("location");
  if (loc) o["x-ib-location"] = loc;
  Object.assign(o, corsHeaders(req));
  o["content-length"] = String(buf.length);
  const status = (manual && p.status >= 300 && p.status < 400) ? 200 : p.status;
  res.writeHead(status, o);
  res.end(req.method === "HEAD" ? undefined : buf);
});
server.listen(PORT, () => console.log("ib-cors listening on " + PORT));
