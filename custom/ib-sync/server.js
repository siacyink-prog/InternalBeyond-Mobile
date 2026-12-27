// IB cloud sync service: per-store versioned snapshots for InternalBeyond Mobile.
// Stores: one JSON file per (db, store) with version history + conflict copies.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import zlib from "node:zlib";

const PORT = Number(process.env.PORT || 8080);
const SYNC_KEY = process.env.SYNC_KEY || "";
const DATA_DIR = process.env.DATA_DIR || "/data";
const HISTORY_KEEP = 5;
const MAX_BODY = 300 * 1024 * 1024;

if (!SYNC_KEY) { console.error("SYNC_KEY required"); process.exit(1); }
fs.mkdirSync(path.join(DATA_DIR, "stores"), { recursive: true });
fs.mkdirSync(path.join(DATA_DIR, "history"), { recursive: true });
fs.mkdirSync(path.join(DATA_DIR, "conflicts"), { recursive: true });

const safe = (s) => String(s || "").replace(/[^A-Za-z0-9_-]/g, "_").slice(0, 80);
const storeFile = (db, store) => path.join(DATA_DIR, "stores", `${safe(db)}__${safe(store)}.json`);
const storeKey = (db, store) => `${db}/${store}`;

function readStore(db, store) {
  try { return JSON.parse(fs.readFileSync(storeFile(db, store), "utf8")); } catch { return null; }
}
function writeStore(db, store, data) {
  const f = storeFile(db, store);
  const cur = readStore(db, store);
  if (cur) {
    const hist = path.join(DATA_DIR, "history", `${safe(db)}__${safe(store)}.v${cur.version}.json`);
    try { fs.writeFileSync(hist, JSON.stringify(cur)); } catch {}
    // prune history
    const prefix = `${safe(db)}__${safe(store)}.v`;
    const files = fs.readdirSync(path.join(DATA_DIR, "history")).filter(x => x.startsWith(prefix)).sort();
    while (files.length > HISTORY_KEEP) { try { fs.unlinkSync(path.join(DATA_DIR, "history", files.shift())); } catch {} }
  }
  const tmp = `${f}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(data));
  fs.renameSync(tmp, f);
}
function manifest() {
  const stores = {};
  for (const name of fs.readdirSync(path.join(DATA_DIR, "stores"))) {
    if (!name.endsWith(".json")) continue;
    try {
      const d = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "stores", name), "utf8"));
      stores[storeKey(d.db, d.store)] = { version: d.version, updatedAt: d.updatedAt, deviceId: d.deviceId, records: (d.records || []).length, bytes: fs.statSync(path.join(DATA_DIR, "stores", name)).size };
    } catch {}
  }
  return { stores, serverTime: new Date().toISOString() };
}

function authorized(req) {
  const auth = req.headers.authorization || "";
  const key = auth.startsWith("Bearer ") ? auth.slice(7) : "";
  if (!key) return false;
  const a = Buffer.from(crypto.createHash("sha256").update(key).digest("hex"));
  const b = Buffer.from(crypto.createHash("sha256").update(SYNC_KEY).digest("hex"));
  return crypto.timingSafeEqual(a, b);
}
function sendJson(res, status, obj, gzipOk) {
  let body = Buffer.from(JSON.stringify(obj));
  const headers = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" };
  if (gzipOk && body.length > 4096) { body = zlib.gzipSync(body); headers["Content-Encoding"] = "gzip"; }
  res.writeHead(status, headers);
  res.end(body);
}
async function readBody(req) {
  const chunks = [];
  let size = 0;
  for await (const c of req) { size += c.length; if (size > MAX_BODY) throw new Error("body too large"); chunks.push(c); }
  let buf = Buffer.concat(chunks);
  if ((req.headers["content-encoding"] || "").includes("gzip")) buf = zlib.gunzipSync(buf);
  return JSON.parse(buf.toString("utf8") || "{}");
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  const gzipOk = (req.headers["accept-encoding"] || "").includes("gzip");
  try {
    if (url.pathname === "/sync/healthz") return sendJson(res, 200, { ok: true });
    if (url.pathname === "/sync/ib-sync.js" && req.method === "GET") {
      const js = fs.readFileSync("/app/ib-sync.js");
      res.writeHead(200, { "Content-Type": "text/javascript; charset=utf-8", "Cache-Control": "no-cache" });
      return res.end(js);
    }
    if (url.pathname === "/sync/pair" && req.method === "POST") {
      const body = await readBody(req).catch(() => ({}));
      const code = String(body.code || "").trim();
      const pairFile = path.join(DATA_DIR, "pair.json");
      let pair = null;
      try { pair = JSON.parse(fs.readFileSync(pairFile, "utf8")); } catch {}
      if (!pair || Date.now() > pair.expires || (pair.attempts || 0) >= 5) return sendJson(res, 403, { error: "pairing not available" });
      pair.attempts = (pair.attempts || 0) + 1;
      const given = Buffer.from(crypto.createHash("sha256").update(code).digest("hex"));
      const expect = Buffer.from(String(pair.codeHash || ""));
      const ok = code.length > 0 && given.length === expect.length && crypto.timingSafeEqual(given, expect);
      if (!ok) { try { fs.writeFileSync(pairFile, JSON.stringify(pair)); } catch {} return sendJson(res, 403, { error: "bad code" }); }
      try { fs.unlinkSync(pairFile); } catch {}
      console.log("PAIR OK ua=" + String(req.headers["user-agent"] || "").slice(0, 60));
      return sendJson(res, 200, { key: SYNC_KEY });
    }
    if (!authorized(req)) { console.log("AUTHFAIL", req.method, url.pathname, "hdrlen=" + String(req.headers.authorization || "").length, "ua=" + String(req.headers["user-agent"] || "").slice(0, 60)); return sendJson(res, 401, { error: "invalid sync key" }); }
    if (url.pathname === "/sync/manifest" && req.method === "GET") {
      return sendJson(res, 200, manifest(), gzipOk);
    }
    if (url.pathname === "/sync/store" && req.method === "GET") {
      const db = url.searchParams.get("db"), store = url.searchParams.get("store");
      const d = readStore(db, store);
      if (!d) return sendJson(res, 404, { error: "store not found" });
      return sendJson(res, 200, d, gzipOk);
    }
    if (url.pathname === "/sync/store" && req.method === "PUT") {
      const body = await readBody(req);
      const { db, store, baseVersion, records, deletedIds, deviceId, cleared } = body;
      if (!db || !store || !Array.isArray(records)) return sendJson(res, 400, { error: "db, store, records required" });
      const cur = readStore(db, store);
      const curVersion = cur ? cur.version : 0;
      if (baseVersion !== curVersion) {
        // save incoming as conflict copy, tell client to pull+merge
        const cf = path.join(DATA_DIR, "conflicts", `${safe(db)}__${safe(store)}.${Date.now()}.json`);
        fs.writeFileSync(cf, JSON.stringify({ db, store, baseVersion, records, deletedIds: deletedIds || [], deviceId, at: new Date().toISOString() }));
        return sendJson(res, 409, { error: "version conflict", currentVersion: curVersion });
      }
      let merged = records;
      if (cur && !cleared) {
        // union merge by id (client sends full store dump; deletedIds applied)
        const byId = new Map();
        for (const r of cur.records || []) byId.set(String(r.id ?? r.k ?? r.key ?? r.name), r);
        for (const r of records) byId.set(String(r.id ?? r.k ?? r.key ?? r.name), r);
        for (const id of deletedIds || []) byId.delete(String(id));
        merged = [...byId.values()];
      }
      const data = { db, store, version: curVersion + 1, updatedAt: new Date().toISOString(), deviceId: deviceId || "", records: merged };
      writeStore(db, store, data);
      return sendJson(res, 200, { ok: true, version: data.version, records: merged.length });
    }
    return sendJson(res, 404, { error: "not found" });
  } catch (e) {
    console.error(e);
    return sendJson(res, 500, { error: e.message });
  }
});
server.listen(PORT, "0.0.0.0", () => console.log(`ib-sync listening on ${PORT}`));
