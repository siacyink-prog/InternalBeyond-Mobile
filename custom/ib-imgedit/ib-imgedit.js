/* IB 图片编辑注入层 v1.2.2
 * 默认不打扰：选图后先弹一个小选择条（直接发送原图 / 编辑图片 / 取消），
 * 可勾选「以后默认直接发送」；设为默认直发后选图零打扰。右下角「编辑图片」
 * 悬浮按钮只在输入框里有已选图片时出现，点它编辑那张已选图并原位替换。
 * 编辑器里没做任何改动时完成 = 原图直出，不重编码。
 * 导出默认原尺寸、质量 95。非图片文件不拦截。
 */
(function () {
  'use strict';
  if (window.__ibImgEdit) return;
  window.__ibImgEdit = true;

  var BYPASS = '__ibImgEditBypass';
  var LS_DIRECT = 'ibedit_default_direct';

  function isImageFile(f) {
    return f && typeof f.type === 'string' && f.type.indexOf('image/') === 0;
  }
  function defaultDirect() {
    try { return localStorage.getItem(LS_DIRECT) === '1'; } catch (e) { return false; }
  }
  function setDefaultDirect(v) {
    try { localStorage.setItem(LS_DIRECT, v ? '1' : '0'); } catch (e) {}
    refreshFab();
  }

  /* ---------- 悬浮「编辑图片」按钮（只在输入框有已选图片时出现） ---------- */
  var fab = null;
  /* IB 已选图片渲染在 #cv-attach-strip 里：.att-thumb 背景图 div + .att-x 移除叉 */
  function stagedChips() {
    var strip = document.getElementById('cv-attach-strip');
    if (!strip) return [];
    return Array.prototype.slice.call(strip.querySelectorAll('.att-thumb')).filter(function (t) {
      if (t.classList.contains('file') || t.classList.contains('att-stk') || t.classList.contains('att-play')) return false;
      return (t.style.backgroundImage || '').indexOf('data:image') >= 0;
    });
  }
  function chipDataUrl(chip) {
    var bg = chip.style.backgroundImage || '';
    var m = bg.match(/url\(["']?(data:image[^"')]+)["']?\)/);
    return m ? m[1] : '';
  }
  function editStaged() {
    var chips = stagedChips();
    if (!chips.length) { refreshFab(); return; }
    var chip = chips[0];
    var url = chipDataUrl(chip);
    if (!url) { toast('这张图读不出来，换个方式选图再试'); return; }
    fetch(url).then(function (r) { return r.blob(); }).then(function (blob) {
      var file = new File([blob], 'staged.' + ((blob.type || 'image/jpeg').split('/')[1] || 'jpg'), { type: blob.type || 'image/jpeg' });
      return editImage(file, 1, chips.length).then(function (edited) {
        if (!edited || edited === file) return;
        var x = chip.querySelector('.att-x');
        if (x) x.click();
        attachViaIbInput([edited]);
        if (!x) toast('已添加编辑版，原图请手动删掉');
        else if (chips.length > 1) toast('还有 ' + (chips.length - 1) + ' 张，再点一次「编辑图片」继续');
        setTimeout(refreshFab, 300);
      });
    }).catch(function () { toast('这张图读不出来，换个方式选图再试'); });
  }
  function refreshFab() {
    if (!document.body) return;
    if (!fab) {
      fab = document.createElement('button');
      fab.textContent = '编辑图片';
      fab.style.cssText = 'position:fixed;right:10px;bottom:104px;z-index:2147482900;padding:7px 12px;border-radius:999px;border:1px solid rgba(255,215,106,.7);background:rgba(13,20,32,.88);color:#ffd76a;font-size:12px;opacity:.85;';
      fab.addEventListener('click', editStaged);
      document.body.appendChild(fab);
    }
    fab.style.display = stagedChips().length ? '' : 'none';
  }
  var fabTimer = null;
  function scheduleFabRefresh() {
    if (fabTimer) return;
    fabTimer = setTimeout(function () { fabTimer = null; refreshFab(); }, 200);
  }
  function attachViaIbInput(files) {
    var inputs = Array.prototype.slice.call(document.querySelectorAll('input[type=file]'));
    var target = inputs.filter(function (i) { return (i.getAttribute('accept') || '').indexOf('video') >= 0; })[0]
      || inputs.filter(function (i) { return (i.getAttribute('accept') || '').indexOf('image') >= 0; })[0];
    if (!target) { toast('没找到 IB 的图片入口，请用平时的附件按钮选图'); return; }
    var dt = new DataTransfer();
    files.forEach(function (f) { dt.items.add(f); });
    target.files = dt.files;
    target.dataset[BYPASS] = '1';
    target.dispatchEvent(new Event('change', { bubbles: true }));
  }
  function toast(msg) {
    var t = document.createElement('div');
    t.textContent = msg;
    t.style.cssText = 'position:fixed;left:50%;bottom:150px;transform:translateX(-50%);z-index:2147483100;background:rgba(13,20,32,.92);color:#eef2f8;padding:8px 14px;border-radius:8px;font-size:13px;max-width:86vw;text-align:center;';
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 2600);
  }

  /* ---------- 文件选择拦截 ---------- */
  document.addEventListener('change', function (e) {
    var input = e.target;
    if (!input || input.tagName !== 'INPUT' || input.type !== 'file') return;
    if (input.dataset && input.dataset[BYPASS]) { delete input.dataset[BYPASS]; return; }
    if (defaultDirect()) return; // 默认直发：完全不打扰
    var files = Array.prototype.slice.call(input.files || []);
    if (!files.length || !files.some(isImageFile)) return;
    e.stopPropagation();
    e.preventDefault();
    processFiles(files, false).then(function (outFiles) {
      if (!outFiles.length) { input.value = ''; return; }
      var dt = new DataTransfer();
      outFiles.forEach(function (f) { dt.items.add(f); });
      input.files = dt.files;
      input.dataset[BYPASS] = '1';
      input.dispatchEvent(new Event('change', { bubbles: true }));
    });
  }, true);

  /* ---------- 粘贴拦截 ---------- */
  document.addEventListener('paste', function (e) {
    if (e[BYPASS]) return;
    if (defaultDirect()) return;
    var cd = e.clipboardData;
    if (!cd || !cd.files || !cd.files.length) return;
    var files = Array.prototype.slice.call(cd.files);
    if (!files.some(isImageFile)) return;
    var target = e.target;
    e.stopPropagation();
    e.preventDefault();
    processFiles(files, false).then(function (outFiles) {
      if (!outFiles.length) return;
      var dt = new DataTransfer();
      outFiles.forEach(function (f) { dt.items.add(f); });
      var ev;
      try {
        ev = new ClipboardEvent('paste', { bubbles: true, cancelable: true, clipboardData: dt });
      } catch (err) {
        ev = new Event('paste', { bubbles: true, cancelable: true });
        Object.defineProperty(ev, 'clipboardData', { value: dt });
      }
      ev[BYPASS] = true;
      target.dispatchEvent(ev);
    });
  }, true);

  function processFiles(files, forceEdit) {
    var out = [];
    var chain = Promise.resolve();
    var imgTotal = files.filter(isImageFile).length;
    var imgIdx = 0;
    var allDirect = false;
    files.forEach(function (f) {
      chain = chain.then(function () {
        if (!isImageFile(f)) { out.push(f); return; }
        imgIdx++;
        if (allDirect) { out.push(f); return; }
        if (forceEdit) {
          return editImage(f, imgIdx, imgTotal).then(function (res) { if (res) out.push(res); });
        }
        return chooseAction(f, imgIdx, imgTotal).then(function (choice) {
          if (choice === 'direct') { out.push(f); return; }
          if (choice === 'all-direct') { allDirect = true; out.push(f); return; }
          if (choice === 'edit') {
            return editImage(f, imgIdx, imgTotal).then(function (res) { if (res) out.push(res); });
          }
          // cancel: drop this image
        });
      });
    });
    return chain.then(function () { return out; });
  }

  /* ---------- 选择条 ---------- */
  function chooseAction(file, idx, total) {
    return new Promise(function (resolve) {
      var url = URL.createObjectURL(file);
      var wrap = document.createElement('div');
      wrap.style.cssText = 'position:fixed;inset:0;z-index:2147483000;background:rgba(10,16,26,.55);display:flex;align-items:flex-end;font-family:inherit;';
      wrap.innerHTML =
        '<div style="width:100%;background:#0d1420;color:#eef2f8;border-radius:16px 16px 0 0;padding:14px 16px 18px;box-sizing:border-box;">' +
        '<div style="display:flex;gap:12px;align-items:center;margin-bottom:12px;">' +
        '<img src="' + url + '" style="width:52px;height:52px;object-fit:cover;border-radius:8px;">' +
        '<div style="flex:1;min-width:0;"><div style="font-size:15px;font-weight:600;">这张图怎么发？' + (total > 1 ? '（' + idx + '/' + total + '）' : '') + '</div>' +
        '<div style="font-size:12px;opacity:.7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + (file.name || '图片') + '</div></div></div>' +
        '<div style="display:flex;gap:8px;">' +
        '<button data-c="direct" style="flex:1;padding:12px;border-radius:10px;border:1px solid #ffd76a;background:#ffd76a;color:#231a05;font-size:15px;font-weight:600;">直接发送原图</button>' +
        '<button data-c="edit" style="flex:1;padding:12px;border-radius:10px;border:1px solid rgba(255,255,255,.35);background:transparent;color:#eef2f8;font-size:15px;">编辑图片</button>' +
        '<button data-c="cancel" style="padding:12px 16px;border-radius:10px;border:1px solid rgba(255,255,255,.2);background:transparent;color:#eef2f8;font-size:15px;">取消</button>' +
        '</div>' +
        (total > 1 ? '<button data-c="all-direct" style="width:100%;margin-top:8px;padding:10px;border-radius:10px;border:1px solid rgba(255,255,255,.2);background:transparent;color:#eef2f8;font-size:14px;">全部直接发送</button>' : '') +
        '<label style="display:flex;align-items:center;gap:8px;margin-top:12px;font-size:13px;opacity:.85;"><input type="checkbox" data-r="always" style="width:16px;height:16px;">以后默认直接发送，不再弹这个（需要编辑时点右下角「编辑图片」）</label>' +
        '</div>';
      document.body.appendChild(wrap);
      wrap.addEventListener('click', function (e) {
        var c = e.target.getAttribute && e.target.getAttribute('data-c');
        if (!c) return;
        var always = wrap.querySelector('[data-r=always]').checked;
        if (always) setDefaultDirect(true);
        wrap.remove();
        URL.revokeObjectURL(url);
        resolve(c);
      });
    });
  }

  /* ---------- 编辑器 ---------- */
  function editImage(file, idx, total) {
    return new Promise(function (resolve) {
      var url = URL.createObjectURL(file);
      var img = new Image();
      img.onload = function () { openEditor(img, file, url, idx, total, resolve); };
      img.onerror = function () { URL.revokeObjectURL(url); resolve(file); };
      img.src = url;
    });
  }

  function openEditor(img, file, url, idx, total, resolve) {
    var state = {
      rot: 0, flip: false, aspect: 0,
      crop: null, dirty: false,
      maxDim: 0, quality: 0.95
    };

    var overlay = document.createElement('div');
    overlay.style.cssText = 'position:fixed;inset:0;z-index:2147483000;background:rgba(10,16,26,.94);display:flex;flex-direction:column;font-family:inherit;color:#eef2f8;touch-action:none;';
    overlay.innerHTML =
      '<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;background:#0d1420;">' +
      '<div style="font-size:15px;font-weight:600;">编辑图片' + (total > 1 ? '（' + idx + '/' + total + '）' : '') + '</div>' +
      '<div style="flex:1"></div>' +
      '<button data-a="orig" style="btn">用原图</button>' +
      '<button data-a="cancel" style="btn">取消</button>' +
      '<button data-a="done" style="btn primary">完成</button>' +
      '</div>' +
      '<div data-r="stage" style="flex:1;position:relative;overflow:hidden;margin:0 10px;border-radius:10px;background:#0d1420;">' +
      '<canvas data-r="cv" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);"></canvas>' +
      '<div data-r="cropbox" style="position:absolute;border:2px solid #ffd76a;box-shadow:0 0 0 9999px rgba(0,0,0,.45);cursor:move;">' +
      '<div data-h="nw" style="handle;left:-14px;top:-14px;"></div>' +
      '<div data-h="ne" style="handle;right:-14px;top:-14px;"></div>' +
      '<div data-h="sw" style="handle;left:-14px;bottom:-14px;"></div>' +
      '<div data-h="se" style="handle;right:-14px;bottom:-14px;"></div>' +
      '</div></div>' +
      '<div style="padding:10px 12px 14px;display:flex;flex-direction:column;gap:10px;background:#0d1420;">' +
      '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">' +
      '<span style="font-size:12px;opacity:.75;">比例</span>' +
      ['自由', '1:1', '3:4', '4:3', '9:16', '16:9'].map(function (t, i) {
        return '<button data-aspect="' + i + '" style="chip' + (i === 0 ? ' on' : '') + '">' + t + '</button>';
      }).join('') +
      '<span style="flex:1"></span>' +
      '<button data-a="rotl" style="chip">⟲ 旋转</button>' +
      '<button data-a="flip" style="chip">⇋ 翻转</button>' +
      '<button data-a="reset" style="chip">重置</button>' +
      '</div>' +
      '<div style="display:flex;gap:14px;flex-wrap:wrap;align-items:center;font-size:12px;">' +
      '<label>最大边 <select data-r="maxdim" style="sel">' +
      '<option value="0" selected>原尺寸</option><option value="2560">2560</option><option value="2048">2048</option><option value="1280">1280</option><option value="800">800</option></select></label>' +
      '<label style="display:flex;align-items:center;gap:6px;">质量 <input data-r="quality" type="range" min="50" max="100" value="95" style="width:110px;"><span data-r="qv">95</span></label>' +
      '<span data-r="info" style="opacity:.75;"></span>' +
      '</div></div>';
    overlay.innerHTML = overlay.innerHTML
      .replace(/style="btn primary"/g, 'style="padding:8px 16px;border-radius:8px;border:1px solid #ffd76a;background:#ffd76a;color:#231a05;font-size:14px;font-weight:600;"')
      .replace(/style="btn"/g, 'style="padding:8px 14px;border-radius:8px;border:1px solid rgba(255,255,255,.35);background:transparent;color:#eef2f8;font-size:14px;"')
      .replace(/style="chip on"/g, 'style="padding:6px 12px;border-radius:999px;border:1px solid #ffd76a;background:rgba(255,215,106,.18);color:#ffd76a;font-size:13px;"')
      .replace(/style="chip"/g, 'style="padding:6px 12px;border-radius:999px;border:1px solid rgba(255,255,255,.3);background:transparent;color:#eef2f8;font-size:13px;"')
      .replace(/style="handle;/g, 'style="position:absolute;width:28px;height:28px;border-radius:50%;background:#ffd76a;border:2px solid #231a05;')
      .replace(/style="sel"/g, 'style="background:#16233a;color:#eef2f8;border:1px solid rgba(255,255,255,.3);border-radius:6px;padding:3px 6px;"');
    document.body.appendChild(overlay);

    var stage = overlay.querySelector('[data-r=stage]');
    var cv = overlay.querySelector('[data-r=cv]');
    var box = overlay.querySelector('[data-r=cropbox]');
    var info = overlay.querySelector('[data-r=info]');
    var work = document.createElement('canvas');
    var disp = { x: 0, y: 0, w: 0, h: 0, scale: 1 };

    function buildWork() {
      var r = ((state.rot % 360) + 360) % 360;
      var swap = r === 90 || r === 270;
      work.width = swap ? img.naturalHeight : img.naturalWidth;
      work.height = swap ? img.naturalWidth : img.naturalHeight;
      var c = work.getContext('2d');
      c.translate(work.width / 2, work.height / 2);
      c.rotate(r * Math.PI / 180);
      c.scale(state.flip ? -1 : 1, 1);
      c.drawImage(img, -img.naturalWidth / 2, -img.naturalHeight / 2);
    }

    function isFullCrop() {
      var c = state.crop;
      return c && Math.abs(c.x - disp.x) <= 1 && Math.abs(c.y - disp.y) <= 1 &&
        Math.abs(c.w - disp.w) <= 1 && Math.abs(c.h - disp.h) <= 1;
    }
    function refreshDirty() {
      state.dirty = state.rot !== 0 || state.flip || !isFullCrop() ||
        state.maxDim !== 0 || state.quality < 0.95;
    }

    function layout(resetCrop) {
      var pad = 20;
      var sw = stage.clientWidth - pad * 2, sh = stage.clientHeight - pad * 2;
      var scale = Math.min(sw / work.width, sh / work.height);
      disp.w = Math.round(work.width * scale);
      disp.h = Math.round(work.height * scale);
      disp.scale = scale;
      disp.x = pad + Math.round((sw - disp.w) / 2);
      disp.y = pad + Math.round((sh - disp.h) / 2);
      cv.width = work.width; cv.height = work.height;
      cv.style.width = disp.w + 'px'; cv.style.height = disp.h + 'px';
      cv.getContext('2d').drawImage(work, 0, 0);
      if (resetCrop || !state.crop) {
        state.crop = { x: disp.x, y: disp.y, w: disp.w, h: disp.h };
        if (state.aspect) applyAspect(true);
      }
      drawBox();
    }

    function drawBox() {
      var c = state.crop;
      box.style.left = c.x + 'px'; box.style.top = c.y + 'px';
      box.style.width = c.w + 'px'; box.style.height = c.h + 'px';
      var ow = Math.round(c.w / disp.scale), oh = Math.round(c.h / disp.scale);
      refreshDirty();
      info.textContent = '裁剪后约 ' + ow + ' × ' + oh + ' px' + (state.dirty ? '' : ' · 未改动，完成即原图直出');
    }

    function clampCrop() {
      var c = state.crop;
      c.w = Math.max(24, Math.min(c.w, disp.w));
      c.h = Math.max(24, Math.min(c.h, disp.h));
      c.x = Math.max(disp.x, Math.min(c.x, disp.x + disp.w - c.w));
      c.y = Math.max(disp.y, Math.min(c.y, disp.y + disp.h - c.h));
    }

    function applyAspect(center) {
      var c = state.crop;
      if (!state.aspect) return;
      var h = c.w / state.aspect;
      if (h > disp.h) { h = disp.h; c.w = h * state.aspect; }
      c.h = h;
      clampCrop();
      if (center) { c.x = disp.x + (disp.w - c.w) / 2; c.y = disp.y + (disp.h - c.h) / 2; }
      drawBox();
    }

    var ASPECTS = [0, 1, 3 / 4, 4 / 3, 9 / 16, 16 / 9];

    var drag = null;
    function pt(e) {
      var r = stage.getBoundingClientRect();
      var t = e.touches ? e.touches[0] : e;
      return { x: t.clientX - r.left, y: t.clientY - r.top };
    }
    box.addEventListener('pointerdown', function (e) {
      var h = e.target.getAttribute && e.target.getAttribute('data-h');
      drag = { mode: h || 'move', start: pt(e), orig: Object.assign({}, state.crop) };
      box.setPointerCapture(e.pointerId);
      e.preventDefault();
    });
    box.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var p = pt(e);
      var dx = p.x - drag.start.x, dy = p.y - drag.start.y;
      var o = drag.orig, c = state.crop;
      if (drag.mode === 'move') {
        c.x = o.x + dx; c.y = o.y + dy; c.w = o.w; c.h = o.h;
      } else {
        var x1 = o.x, y1 = o.y, x2 = o.x + o.w, y2 = o.y + o.h;
        if (drag.mode.indexOf('w') >= 0) x1 = o.x + dx;
        if (drag.mode.indexOf('e') >= 0) x2 = o.x + o.w + dx;
        if (drag.mode.indexOf('n') >= 0) y1 = o.y + dy;
        if (drag.mode.indexOf('s') >= 0) y2 = o.y + o.h + dy;
        if (x2 - x1 < 24 || y2 - y1 < 24) return;
        c.x = x1; c.y = y1; c.w = x2 - x1; c.h = y2 - y1;
        if (state.aspect) {
          c.h = c.w / state.aspect;
          if (drag.mode.indexOf('n') >= 0) c.y = y2 - c.h;
        }
      }
      clampCrop();
      drawBox();
    });
    box.addEventListener('pointerup', function () { drag = null; });
    box.addEventListener('pointercancel', function () { drag = null; });

    function finish(result) {
      overlay.remove();
      URL.revokeObjectURL(url);
      resolve(result);
    }

    overlay.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a');
      var asp = e.target.getAttribute && e.target.getAttribute('data-aspect');
      if (asp != null) {
        state.aspect = ASPECTS[parseInt(asp, 10)];
        overlay.querySelectorAll('[data-aspect]').forEach(function (b) {
          var on = b.getAttribute('data-aspect') === asp;
          b.style.borderColor = on ? '#ffd76a' : 'rgba(255,255,255,.3)';
          b.style.color = on ? '#ffd76a' : '#eef2f8';
          b.style.background = on ? 'rgba(255,215,106,.18)' : 'transparent';
        });
        if (state.aspect) applyAspect(true); else drawBox();
        return;
      }
      if (!a) return;
      if (a === 'cancel') finish(null);
      else if (a === 'orig') finish(file);
      else if (a === 'rotl') { state.rot = (state.rot + 270) % 360; buildWork(); layout(true); }
      else if (a === 'flip') { state.flip = !state.flip; buildWork(); layout(false); }
      else if (a === 'reset') {
        state.rot = 0; state.flip = false; state.aspect = 0;
        buildWork(); layout(true);
      } else if (a === 'done') {
        refreshDirty();
        if (!state.dirty) { finish(file); return; } // 没改动：原图直出，不重编码
        var c = state.crop;
        var sx = Math.round((c.x - disp.x) / disp.scale);
        var sy = Math.round((c.y - disp.y) / disp.scale);
        var sw2 = Math.round(c.w / disp.scale);
        var sh2 = Math.round(c.h / disp.scale);
        var out = document.createElement('canvas');
        var maxDim = state.maxDim;
        var os = 1;
        if (maxDim && Math.max(sw2, sh2) > maxDim) os = maxDim / Math.max(sw2, sh2);
        out.width = Math.max(1, Math.round(sw2 * os));
        out.height = Math.max(1, Math.round(sh2 * os));
        out.getContext('2d').drawImage(work, sx, sy, sw2, sh2, 0, 0, out.width, out.height);
        var isPng = file.type === 'image/png';
        var type = isPng ? 'image/png' : 'image/jpeg';
        out.toBlob(function (blob) {
          if (!blob) { finish(file); return; }
          var name = (file.name || 'image').replace(/\.[^.]+$/, '') + (isPng ? '.png' : '.jpg');
          finish(new File([blob], name, { type: type }));
        }, type, state.quality);
      }
    });

    overlay.querySelector('[data-r=maxdim]').addEventListener('change', function (e) {
      state.maxDim = parseInt(e.target.value, 10);
      drawBox();
    });
    var q = overlay.querySelector('[data-r=quality]');
    q.addEventListener('input', function () {
      state.quality = parseInt(q.value, 10) / 100;
      overlay.querySelector('[data-r=qv]').textContent = q.value;
      drawBox();
    });

    buildWork();
    requestAnimationFrame(function () { layout(true); });
  }

  function initFab() {
    refreshFab();
    try {
      new MutationObserver(scheduleFabRefresh).observe(document.body, { childList: true, subtree: true });
    } catch (e) {}
    setInterval(refreshFab, 1500);
  }
  if (document.body) initFab();
  else document.addEventListener('DOMContentLoaded', initFab);
})();
