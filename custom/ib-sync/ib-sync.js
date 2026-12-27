/* IB cloud sync layer (injected into InternalBeyond Mobile).
   Syncs IndexedDB stores + localStorage to the owner's sync server so phone
   and PC show the same data. Per-store versioned snapshots, union merge by
   record id, conflict copies kept server-side. Excludes: sync's own keys,
   the GitHub PAT (IB keeps it device-local by design), and lock prefs. */
(function () {
  "use strict";
  var BASE = "/sync";
  var LS = window.localStorage;
  var EXCLUDE_DBS = { IB_LibCache: 1, IB_SndVoice: 1 };
  var EXCLUDE_LS = [/^ibsync_/, /^ib_ghTok$/, /lock/i];
  var POLL_MS = 25000;
  var DEBOUNCE_MS = 2500;

  function lsGet(k) { try { return LS.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { LS.setItem(k, v); } catch (e) {} }
  function lsDel(k) { try { LS.removeItem(k); } catch (e) {} }

  var deviceId = lsGet("ibsync_device");
  if (!deviceId) { deviceId = "dev-" + Math.random().toString(36).slice(2, 10); lsSet("ibsync_device", deviceId); }
  var syncKey = lsGet("ibsync_key") || "";
  var disabled = lsGet("ibsync_off") === "1";

  function loadMeta() { try { return JSON.parse(lsGet("ibsync_meta") || "{}"); } catch (e) { return {}; } }
  function saveMeta(m) { lsSet("ibsync_meta", JSON.stringify(m)); }
  function loadDirty() { try { return JSON.parse(lsGet("ibsync_dirty") || "{}"); } catch (e) { return {}; } }
  function saveDirty(d) { lsSet("ibsync_dirty", JSON.stringify(d)); }

  var meta = loadMeta();
  var dirty = loadDirty();
  var syncing = false;
  var lastSyncAt = lsGet("ibsync_last") || "";
  var status = disabled ? "off" : (syncKey ? "idle" : "nokey");

  // ---------- serialization ----------
  function b64encode(buf) {
    var bytes = new Uint8Array(buf), bin = "", CH = 0x8000;
    for (var i = 0; i < bytes.length; i += CH) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + CH));
    return btoa(bin);
  }
  function b64decode(b64) {
    var bin = atob(b64), bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return bytes.buffer;
  }
  async function serialize(v) {
    if (v === null || v === undefined) return v === undefined ? { __ibsync: "undef" } : null;
    if (v instanceof Blob) return { __ibsync: "blob", type: v.type, b64: b64encode(await v.arrayBuffer()) };
    if (v instanceof Date) return { __ibsync: "date", iso: v.toISOString() };
    if (v instanceof ArrayBuffer) return { __ibsync: "ab", b64: b64encode(v) };
    if (ArrayBuffer.isView(v)) return { __ibsync: "ta", ctor: v.constructor.name, b64: b64encode(v.buffer.slice(v.byteOffset, v.byteOffset + v.byteLength)) };
    if (Array.isArray(v)) { var a = []; for (var i = 0; i < v.length; i++) a.push(await serialize(v[i])); return a; }
    if (typeof v === "object") { var o = {}; for (var k in v) o[k] = await serialize(v[k]); return o; }
    return v;
  }
  function deserialize(v) {
    if (v === null || typeof v !== "object") return v;
    if (v.__ibsync === "blob") return new Blob([b64decode(v.b64)], { type: v.type || "" });
    if (v.__ibsync === "date") return new Date(v.iso);
    if (v.__ibsync === "ab") return b64decode(v.b64);
    if (v.__ibsync === "ta") { var C = window[v.ctor] || Uint8Array; return new C(b64decode(v.b64)); }
    if (v.__ibsync === "undef") return undefined;
    if (Array.isArray(v)) return v.map(deserialize);
    var o = {}; for (var k in v) o[k] = deserialize(v[k]); return o;
  }
  function recId(r) {
    if (!r || typeof r !== "object") return null;
    var id = r.id !== undefined ? r.id : (r.k !== undefined ? r.k : (r.key !== undefined ? r.key : r.name));
    return id === undefined ? null : String(id);
  }
  function recTs(r) {
    if (!r || typeof r !== "object") return 0;
    var fields = ["updatedAt", "updated", "ts", "time", "modifiedAt", "createdAt", "created"];
    for (var i = 0; i < fields.length; i++) {
      var v = r[fields[i]];
      if (typeof v === "number" && v > 0) return v;
      if (typeof v === "string") { var t = Date.parse(v); if (t > 0) return t; }
    }
    return 0;
  }

  // ---------- IDB helpers ----------
  async function dbExists(name) {
    try { var dbs = await indexedDB.databases(); return dbs.some(function (d) { return d.name === name; }); }
    catch (e) { return true; }
  }
  function openDb(name) {
    return new Promise(function (res, rej) {
      var rq = indexedDB.open(name);
      rq.onsuccess = function () { res(rq.result); };
      rq.onerror = function () { rej(rq.error); };
    });
  }
  function reqP(rq) { return new Promise(function (res, rej) { rq.onsuccess = function () { res(rq.result); }; rq.onerror = function () { rej(rq.error); }; }); }
  async function listDbs() {
    var names = [];
    try {
      var dbs = await indexedDB.databases();
      names = dbs.map(function (d) { return d.name; }).filter(Boolean);
    } catch (e) {}
    if (!names.length) names = ["InternalBeyondDB", "IB_Gallery", "IB_Media", "IB_GardenBake"];
    return names.filter(function (n) { return !EXCLUDE_DBS[n]; });
  }
  async function dumpStore(dbName, storeName) {
    if (!(await dbExists(dbName))) return null;
    var db = await openDb(dbName);
    try {
      if (!db.objectStoreNames.contains(storeName)) return null;
      var tx = db.transaction(storeName, "readonly");
      var rows = await reqP(tx.objectStore(storeName).getAll());
      var out = [];
      for (var i = 0; i < rows.length; i++) out.push(await serialize(rows[i]));
      return out;
    } finally { db.close(); }
  }
  async function restoreStore(dbName, storeName, records) {
    if (!(await dbExists(dbName))) return "deferred";
    var db = await openDb(dbName);
    try {
      if (!db.objectStoreNames.contains(storeName)) return "deferred";
      var tx = db.transaction(storeName, "readwrite");
      var st = tx.objectStore(storeName);
      st.clear();
      for (var i = 0; i < records.length; i++) st.put(deserialize(records[i]));
      await new Promise(function (res, rej) { tx.oncomplete = res; tx.onerror = function () { rej(tx.error); }; tx.onabort = function () { rej(tx.error); }; });
      return "ok";
    } finally { db.close(); }
  }
  function lsExcluded(k) { return EXCLUDE_LS.some(function (re) { return re.test(k); }); }
  function dumpLocal() {
    var out = [];
    for (var i = 0; i < LS.length; i++) {
      var k = LS.key(i);
      if (k && !lsExcluded(k)) out.push({ k: k, v: LS.getItem(k) });
    }
    return out;
  }
  function restoreLocal(records) {
    var want = {};
    records.forEach(function (r) { want[r.k] = r.v; });
    var toDel = [];
    for (var i = 0; i < LS.length; i++) { var k = LS.key(i); if (k && !lsExcluded(k) && !(k in want)) toDel.push(k); }
    toDel.forEach(function (k) { rawLsRemove(k); });
    Object.keys(want).forEach(function (k) { rawLsSet(k, want[k]); });
  }

  // ---------- dirty tracking ----------
  var rawLsSet = LS.setItem.bind(LS);
  var rawLsRemove = LS.removeItem.bind(LS);
  function markDirty(storeKey, writtenId, deletedId, cleared) {
    // Always record writes, even while sync is off or no key is set yet:
    // otherwise local changes made offline are invisible to the next sync
    // and a pull would silently overwrite them (2026-12-19 data loss).
    var d = dirty[storeKey] || { written: {}, deleted: {}, cleared: false };
    if (writtenId !== null && writtenId !== undefined) d.written[String(writtenId)] = 1;
    if (deletedId !== null && deletedId !== undefined) { d.deleted[String(deletedId)] = 1; delete d.written[String(deletedId)]; }
    if (cleared) { d.cleared = true; d.written = {}; d.deleted = {}; }
    dirty[storeKey] = d;
    saveDirty(dirty);
    if (!disabled && syncKey) schedulePush();
  }
  try {
    var OSP = IDBObjectStore.prototype;
    ["put", "add"].forEach(function (m) {
      var orig = OSP[m];
      OSP[m] = function (value, key) {
        var r = orig.apply(this, arguments);
        try {
          var sk = this.transaction.db.name + "/" + this.name;
          var id = key !== undefined ? key : recId(value);
          if (!EXCLUDE_DBS[this.transaction.db.name]) markDirty(sk, id, null, false);
        } catch (e) {}
        return r;
      };
    });
    var origDel = OSP.delete;
    OSP.delete = function (key) {
      var r = origDel.apply(this, arguments);
      try { if (!EXCLUDE_DBS[this.transaction.db.name]) markDirty(this.transaction.db.name + "/" + this.name, null, key, false); } catch (e) {}
      return r;
    };
    var origClear = OSP.clear;
    OSP.clear = function () {
      var r = origClear.apply(this, arguments);
      try { if (!EXCLUDE_DBS[this.transaction.db.name]) markDirty(this.transaction.db.name + "/" + this.name, null, null, true); } catch (e) {}
      return r;
    };
  } catch (e) {}
  try {
    Storage.prototype.setItem = function (k, v) {
      var r = rawLsSet(k, v);
      if (this === LS && !lsExcluded(k)) markDirty("__local/localStorage", k, null, false);
      return r;
    };
    Storage.prototype.removeItem = function (k) {
      var r = rawLsRemove(k);
      if (this === LS && !lsExcluded(k)) markDirty("__local/localStorage", null, k, false);
      return r;
    };
  } catch (e) {}

  // ---------- network ----------
  async function api(method, path, body) {
    var headers = { Authorization: "Bearer " + syncKey };
    var payload = null;
    if (body !== undefined) {
      payload = JSON.stringify(body);
      headers["Content-Type"] = "application/json";
      if (window.CompressionStream && payload.length > 65536) {
        try {
          var cs = new CompressionStream("gzip");
          payload = await new Response(new Blob([payload]).stream().pipeThrough(cs)).blob();
          headers["Content-Encoding"] = "gzip";
        } catch (e) { payload = JSON.stringify(body); delete headers["Content-Encoding"]; }
      }
    }
    var res = await fetch(BASE + path, { method: method, headers: headers, body: payload, cache: "no-store" });
    var text = await res.text();
    var json = null;
    try { json = JSON.parse(text); } catch (e) {}
    return { status: res.status, json: json };
  }

  async function pushStore(storeKey) {
    var parts = storeKey.split("/");
    var db = parts[0], store = parts.slice(1).join("/");
    var d = dirty[storeKey] || { written: {}, deleted: {}, cleared: false };
    var records;
    if (db === "__local") records = dumpLocal();
    else {
      records = await dumpStore(db, store);
      if (records === null) { delete dirty[storeKey]; saveDirty(dirty); return; }
    }
    var base = meta[storeKey] || 0;
    var r = await api("PUT", "/store", {
      db: db, store: store, baseVersion: base, records: records,
      deletedIds: Object.keys(d.deleted || {}), cleared: !!d.cleared, deviceId: deviceId,
    });
    if (r.status === 200) {
      meta[storeKey] = r.json.version; saveMeta(meta);
      delete dirty[storeKey]; saveDirty(dirty);
      return;
    }
    if (r.status === 409) {
      // pull server copy, union-merge, restore, re-push
      var g = await api("GET", "/store?db=" + encodeURIComponent(db) + "&store=" + encodeURIComponent(store));
      if (g.status !== 200) throw new Error("conflict pull failed");
      var serverRecs = g.json.records || [];
      var byId = {};
      serverRecs.forEach(function (rec) { var id = recId(rec); if (id !== null) byId[id] = rec; });
      var noId = serverRecs.filter(function (rec) { return recId(rec) === null; });
      records.forEach(function (rec) {
        var id = recId(rec);
        if (id === null) { noId.push(rec); return; }
        var cur = byId[id];
        if (!cur) { byId[id] = rec; return; }
        var localWritten = d.written && d.written[id];
        if (localWritten || recTs(rec) >= recTs(cur)) byId[id] = rec;
      });
      Object.keys(d.deleted || {}).forEach(function (id) { delete byId[id]; });
      var merged = noId.concat(Object.keys(byId).map(function (k) { return byId[k]; }));
      if (db === "__local") restoreLocal(merged);
      else await restoreStore(db, store, merged);
      var r2 = await api("PUT", "/store", {
        db: db, store: store, baseVersion: g.json.version, records: merged,
        deletedIds: [], cleared: true, deviceId: deviceId,
      });
      if (r2.status !== 200) throw new Error("merge re-push failed: " + r2.status);
      meta[storeKey] = r2.json.version; saveMeta(meta);
      delete dirty[storeKey]; saveDirty(dirty);
      return;
    }
    throw new Error("push failed: " + r.status);
  }

  async function pullStore(storeKey, serverVersion) {
    var parts = storeKey.split("/");
    var db = parts[0], store = parts.slice(1).join("/");
    var g = await api("GET", "/store?db=" + encodeURIComponent(db) + "&store=" + encodeURIComponent(store));
    if (g.status !== 200) throw new Error("pull failed: " + g.status);
    var serverRecs = g.json.records || [];
    var result;
    if (db === "__local") { restoreLocal(serverRecs); result = "ok"; }
    else {
      // Union safeguard: never let a pull erase local records the server
      // has never seen (e.g. written while sync was off). Merge them in
      // and push the union back instead of replacing blindly.
      var localRecs = await dumpStore(db, store);
      var serverIds = {};
      serverRecs.forEach(function (rec) { var id = recId(rec); if (id !== null) serverIds[id] = 1; });
      var d = dirty[storeKey] || {};
      var localOnly = (localRecs || []).filter(function (rec) {
        var id = recId(rec);
        if (id === null) return false;
        if (serverIds[id]) return false;
        if (d.deleted && d.deleted[id]) return false;
        return true;
      });
      if (localOnly.length) {
        var merged = serverRecs.concat(localOnly);
        result = await restoreStore(db, store, merged);
        if (result === "ok") {
          var r2 = await api("PUT", "/store", {
            db: db, store: store, baseVersion: serverVersion, records: merged,
            deletedIds: [], cleared: true, deviceId: deviceId,
          });
          if (r2.status === 200) { meta[storeKey] = r2.json.version; saveMeta(meta); return "ok"; }
          throw new Error("union re-push failed: " + r2.status);
        }
      } else {
        result = await restoreStore(db, store, serverRecs);
      }
    }
    if (result === "ok") { meta[storeKey] = serverVersion; saveMeta(meta); }
    return result;
  }

  async function localStoreKeys() {
    var keys = ["__local/localStorage"];
    var dbs = await listDbs();
    for (var i = 0; i < dbs.length; i++) {
      try {
        var db = await openDb(dbs[i]);
        for (var j = 0; j < db.objectStoreNames.length; j++) keys.push(dbs[i] + "/" + db.objectStoreNames[j]);
        db.close();
      } catch (e) {}
    }
    return keys;
  }
  async function localHasData() {
    try {
      var rows = await dumpStore("InternalBeyondDB", "chats");
      if (rows && rows.length) return true;
    } catch (e) {}
    return dumpLocal().length > 3;
  }

  var pushTimer = null;
  function schedulePush() {
    if (pushTimer) clearTimeout(pushTimer);
    pushTimer = setTimeout(function () { syncNow("push"); }, DEBOUNCE_MS);
  }

  async function syncNow(mode) {
    if (disabled || !syncKey || syncing) return;
    syncing = true; setStatus("syncing");
    var restoredAny = false, deferredAny = false;
    try {
      var m = await api("GET", "/manifest");
      if (m.status !== 200) throw new Error("manifest " + m.status);
      var serverStores = (m.json && m.json.stores) || {};
      var serverEmpty = Object.keys(serverStores).length === 0;
      var keys = await localStoreKeys();
      var allKeys = {};
      keys.forEach(function (k) { allKeys[k] = 1; });
      Object.keys(serverStores).forEach(function (k) { allKeys[k] = 1; });

      if (serverEmpty) {
        // first seeding: push everything local
        for (var k0 in allKeys) {
          dirty[k0] = dirty[k0] || { written: {}, deleted: {}, cleared: false };
        }
        saveDirty(dirty);
      } else if (Object.keys(meta).length === 0 && (await localHasData())) {
        // new device with existing local data but no sync history:
        // preserve local as conflict copies via version-0 pushes, then pull.
        for (var k1 in allKeys) {
          if (serverStores[k1]) {
            try {
              var parts = k1.split("/"), db = parts[0], store = parts.slice(1).join("/");
              var recs = db === "__local" ? dumpLocal() : await dumpStore(db, store);
              if (recs && recs.length) {
                await api("PUT", "/store", { db: db, store: store, baseVersion: -1, records: recs, deletedIds: [], deviceId: deviceId });
              }
            } catch (e) {}
          }
        }
      }

      // push dirty first
      for (var dk in dirty) {
        await pushStore(dk);
      }
      // pull newer
      var m2 = await api("GET", "/manifest");
      serverStores = (m2.json && m2.json.stores) || {};
      for (var sk in serverStores) {
        var sv = serverStores[sk].version;
        if ((meta[sk] || 0) < sv) {
          var res = await pullStore(sk, sv);
          if (res === "ok") restoredAny = true;
          else deferredAny = true;
        }
      }
      lastSyncAt = new Date().toISOString();
      lsSet("ibsync_last", lastSyncAt);
      setStatus("ok");
      if (mode === "boot" && restoredAny) {
        if (!sessionStorage.getItem("ibsync_reloaded")) {
          sessionStorage.setItem("ibsync_reloaded", "1");
          location.reload();
          return;
        }
      }
      if (mode !== "boot" && restoredAny) toastSync("已同步到最新数据，刷新页面即可看到");
      if (deferredAny) setTimeout(function () { syncNow("retry"); }, 4000);
    } catch (e) {
      console.warn("[ib-sync]", e);
      lsSet("ibsync_lasterr", String(e && e.message || e).slice(0, 300));
      setStatus("error");
    } finally {
      syncing = false;
      updatePanel();
    }
  }

  // ---------- UI ----------
  var dot, panel;
  function setStatus(s) {
    status = s;
    if (!dot) return;
    var colors = { ok: "#3ecf6f", syncing: "#f5c542", error: "#e5484d", off: "#888", nokey: "#e5484d", idle: "#3ecf6f" };
    var c = colors[s] || "#888";
    dot.style.background = "radial-gradient(circle at center, " + c + " 0 4px, transparent 5px)";
    dot.style.opacity = (s === "ok" || s === "idle" || s === "off") ? "0.3" : "1";
    dot.style.transform = s === "error" || s === "nokey" ? "scale(1.5)" : "scale(1)";
    dot.title = "IB 云同步：" + ({ ok: "已同步", syncing: "同步中…", error: "同步出错，点开看看", off: "已关闭", nokey: "未设置同步密钥", idle: "已同步" }[s] || s);
  }
  function toastSync(msg) {
    try {
      var t = document.createElement("div");
      t.textContent = msg;
      t.style.cssText = "position:fixed;left:50%;bottom:84px;transform:translateX(-50%);background:rgba(20,24,32,.92);color:#fff;padding:8px 14px;border-radius:999px;font-size:13px;z-index:2147483647;box-shadow:0 4px 16px rgba(0,0,0,.3)";
      t.onclick = function () { location.reload(); };
      document.body.appendChild(t);
      setTimeout(function () { t.remove(); }, 6000);
    } catch (e) {}
  }
  function updatePanel() {
    if (!panel) return;
    var el = panel.querySelector(".ibsync-last");
    if (el) {
      var err = lsGet("ibsync_lasterr");
      el.textContent = (lastSyncAt ? ("上次同步：" + new Date(lastSyncAt).toLocaleString()) : "尚未同步") + (err ? (" · 错误：" + err) : "");
    }
  }
  function buildUi() {
    dot = document.createElement("div");
    dot.style.cssText = "position:fixed;right:4px;bottom:68px;width:24px;height:24px;border-radius:50%;background:radial-gradient(circle at center,#888 0 4px,transparent 5px);z-index:2147483646;cursor:pointer;opacity:.3;transition:opacity .6s,transform .3s";
    dot.onclick = function () { panel.style.display = panel.style.display === "none" ? "block" : "none"; updatePanel(); };
    document.body.appendChild(dot);
    panel = document.createElement("div");
    panel.style.cssText = "position:fixed;right:12px;bottom:98px;width:250px;background:rgba(22,26,34,.97);color:#eef1f6;border-radius:14px;padding:14px;z-index:2147483646;display:none;font-size:13px;box-shadow:0 8px 28px rgba(0,0,0,.4)";
    panel.innerHTML =
      '<div style="font-weight:600;margin-bottom:6px">IB 云同步</div>' +
      '<div class="ibsync-last" style="opacity:.75;margin-bottom:10px">尚未同步</div>' +
      '<button class="ibsync-now" style="width:100%;padding:8px;border:0;border-radius:9px;background:#3b82f6;color:#fff;cursor:pointer;margin-bottom:8px">立即同步</button>' +
      '<button class="ibsync-key" style="width:100%;padding:8px;border:0;border-radius:9px;background:#2b3242;color:#eef1f6;cursor:pointer;margin-bottom:8px">更换同步密钥</button>' +
      '<button class="ibsync-pair" style="width:100%;padding:8px;border:0;border-radius:9px;background:#2b3242;color:#eef1f6;cursor:pointer;margin-bottom:8px">用配对码连接</button>' +
      '<button class="ibsync-off" style="width:100%;padding:8px;border:0;border-radius:9px;background:#2b3242;color:#eef1f6;cursor:pointer">' + (disabled ? "开启同步" : "关闭同步") + "</button>";
    document.body.appendChild(panel);
    panel.querySelector(".ibsync-now").onclick = function () { syncNow("manual"); };
    panel.querySelector(".ibsync-key").onclick = function () { askKey(true); };
    panel.querySelector(".ibsync-pair").onclick = function () { askPair(); };
    panel.querySelector(".ibsync-off").onclick = function () {
      disabled = !disabled;
      lsSet("ibsync_off", disabled ? "1" : "0");
      setStatus(disabled ? "off" : "idle");
      panel.querySelector(".ibsync-off").textContent = disabled ? "开启同步" : "关闭同步";
      if (!disabled && syncKey) syncNow("manual"); else if (!disabled && !syncKey) askKey(true);
    };
    setStatus(status);
    updatePanel();
  }
  function askKey(force) {
    if (syncKey && !force) return;
    if (document.querySelector(".ibsync-input")) return;
    var ov = document.createElement("div");
    ov.style.cssText = "position:fixed;inset:0;background:rgba(10,12,16,.72);z-index:2147483647;display:flex;align-items:center;justify-content:center";
    ov.innerHTML =
      '<div style="background:#171c26;color:#eef1f6;border-radius:16px;padding:20px;width:min(88vw,340px);box-shadow:0 12px 40px rgba(0,0,0,.5)">' +
      '<div style="font-weight:600;font-size:15px;margin-bottom:8px">开启 IB 云同步</div>' +
      '<div style="opacity:.8;font-size:13px;line-height:1.6;margin-bottom:12px">粘贴同步密钥后，手机和电脑的 IB 会自动保持同一份数据（设置、聊天、界面）。密钥只存在这台设备上。</div>' +
      '<input class="ibsync-input" type="text" placeholder="同步密钥" style="width:100%;box-sizing:border-box;padding:10px;border-radius:10px;border:1px solid #333c4f;background:#0f131c;color:#fff;margin-bottom:12px">' +
      '<button class="ibsync-save" style="width:100%;padding:10px;border:0;border-radius:10px;background:#3b82f6;color:#fff;cursor:pointer;margin-bottom:8px">保存并同步</button>' +
      '<button class="ibsync-pair2" style="width:100%;padding:10px;border:0;border-radius:10px;background:#2b3242;color:#eef1f6;cursor:pointer;margin-bottom:8px">用配对码连接</button>' +
      '<button class="ibsync-skip" style="width:100%;padding:10px;border:0;border-radius:10px;background:#2b3242;color:#eef1f6;cursor:pointer">暂不同步</button></div>';
    document.body.appendChild(ov); var _ovTimer=setInterval(function(){ if(!document.body.contains(ov)){clearInterval(_ovTimer);return;} if(ov.contains(document.activeElement))return; if(document.body.lastElementChild!==ov)document.body.appendChild(ov); },800);
    ov.querySelector(".ibsync-save").onclick = function () {
      var v = ov.querySelector(".ibsync-input").value.trim();
      if (!v) return;
      syncKey = v; lsSet("ibsync_key", v);
      disabled = false; lsSet("ibsync_off", "0");
      ov.remove(); setStatus("syncing"); syncNow("boot");
    };
    ov.querySelector(".ibsync-pair2").onclick = function () { ov.remove(); askPair(); };
    ov.querySelector(".ibsync-skip").onclick = function () {
      disabled = true; lsSet("ibsync_off", "1");
      ov.remove(); setStatus("off");
    };
  }

  function askPair() {
    if (document.querySelector(".ibsync-pair-input")) return;
    var ov = document.createElement("div");
    ov.style.cssText = "position:fixed;inset:0;background:rgba(10,12,16,.72);z-index:2147483647;display:flex;align-items:center;justify-content:center";
    ov.innerHTML =
      '<div style="background:#171c26;color:#eef1f6;border-radius:16px;padding:20px;width:min(88vw,340px);box-shadow:0 12px 40px rgba(0,0,0,.5)">' +
      '<div style="font-weight:600;font-size:15px;margin-bottom:8px">用配对码连接</div>' +
      '<div style="opacity:.8;font-size:13px;line-height:1.6;margin-bottom:12px">输入 Milo 给你的 6 位配对码，这台设备会自动拿到同步密钥并开始同步。配对码一次性、15 分钟内有效。</div>' +
      '<input class="ibsync-pair-input" type="text" inputmode="numeric" autocomplete="one-time-code" placeholder="6 位配对码" style="width:100%;box-sizing:border-box;padding:10px;border-radius:10px;border:1px solid #333c4f;background:#0f131c;color:#fff;margin-bottom:12px;font-size:18px;letter-spacing:4px;text-align:center">' +
      '<div class="ibsync-pair-err" style="display:none;color:#f87171;font-size:13px;margin-bottom:10px"></div>' +
      '<button class="ibsync-pair-go" style="width:100%;padding:10px;border:0;border-radius:10px;background:#3b82f6;color:#fff;cursor:pointer;margin-bottom:8px">连接并同步</button>' +
      '<button class="ibsync-pair-cancel" style="width:100%;padding:10px;border:0;border-radius:10px;background:#2b3242;color:#eef1f6;cursor:pointer">取消</button></div>';
    document.body.appendChild(ov);
    var errEl = ov.querySelector(".ibsync-pair-err");
    ov.querySelector(".ibsync-pair-cancel").onclick = function () { ov.remove(); };
    ov.querySelector(".ibsync-pair-go").onclick = async function () {
      var code = ov.querySelector(".ibsync-pair-input").value.trim();
      if (!code) return;
      errEl.style.display = "none";
      try {
        var res = await fetch(BASE + "/pair", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code: code }), cache: "no-store" });
        var data = await res.json().catch(function () { return {}; });
        if (!res.ok || !data.key) throw new Error(data.error || ("HTTP " + res.status));
        syncKey = data.key; lsSet("ibsync_key", data.key);
        disabled = false; lsSet("ibsync_off", "0");
        ov.remove(); setStatus("syncing"); syncNow("boot");
      } catch (e) {
        errEl.textContent = "配对失败：" + (e && e.message ? e.message : e) + "。检查配对码是否过期，或让 Milo 重新生成。";
        errEl.style.display = "block";
      }
    };
  }

  // ---------- boot ----------
  function boot() {
    buildUi();
    if (disabled) { setStatus("off"); return; }
    if (!syncKey) { setStatus("nokey"); askKey(false); return; }
    syncNow("boot");
    setInterval(function () { if (!document.hidden) syncNow("poll"); }, POLL_MS);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) syncNow("focus"); });
    window.addEventListener("focus", function () { syncNow("focus"); });
    window.addEventListener("online", function () { syncNow("online"); });
  }
  window.__ibSync = { syncNow: syncNow, deviceId: deviceId };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
