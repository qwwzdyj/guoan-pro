// ====================================================================
// 果安扣 Pro · 鲜果信任双核闭环
// 区块链溯源 + 真实 AI 胶体金快检
// ====================================================================

const API_BASE = '/guoan/api';
const views = ['view-home', 'view-qrscan', 'view-scanning', 'view-trace', 'view-detect', 'view-analyzing', 'view-result'];

function go(id) {
  views.forEach(v => document.getElementById(v).classList.remove('active'));
  document.getElementById(id).classList.add('active');
  window.scrollTo({ top: 0, behavior: 'instant' });
  // Cleanup all camera-using views
  stopQRScan();
  if (id !== 'view-detect') stopCamera();
  // Boot the view that needs camera
  if (id === 'view-qrscan') startQRScan();
  else if (id === 'view-detect') startCamera();
}

// ====================================================================
// 链上节点数据
// ====================================================================
const TRACE = {
  batch: 'GA240518001',
  product: '漳州早熟乌梅 · 5 斤装',
  blockHeight: '98 412 357',
  nodes: [
    {
      key: 'pick', iconId: '#i-tree', title: '果园采摘',
      org: '漳州龙海杨梅合作社 · 32 号果农', time: '2026-05-18  06:42',
      location: '漳州龙海浮宫镇', meta: 'GPS 24.4°N · 117.9°E', txhash: '0xa31e…d2f7',
      report: {
        no: 'CMA-LH20260518-A032',
        agency: '漳州市农业农村局 田间快检中心',
        cert: 'CMA · 福建 NXJ-23-1182',
        time: '2026-05-18  07:05',
        scene: '田间采后 30 分钟',
        items: [
          { name: '有机磷类农药残留', value: '未检出',  std: '≤ 0.02 mg/kg', status: 'ok' },
          { name: '氨基甲酸酯类残留', value: '未检出',  std: '≤ 0.01 mg/kg', status: 'ok' },
          { name: '拟除虫菊酯类残留', value: '未检出',  std: '≤ 0.02 mg/kg', status: 'ok' },
          { name: '总糖度 (Brix)',  value: '12.8 °',  std: '参考 ≥ 11°',   status: 'ok' },
          { name: '果实硬度',        value: '4.2 N',   std: '参考 ≥ 3.5 N', status: 'ok' }
        ]
      }
    },
    {
      key: 'pack', iconId: '#i-package', title: '合作社打包',
      org: '漳州龙海杨梅合作社 · 包装线 #02', time: '2026-05-18  08:14',
      location: '合作社中心仓', meta: '批次 LH-518A · 净重 5 kg', txhash: '0x77c4…91be',
      report: {
        no: 'CMA-LH20260518-P002',
        agency: '泓益检测有限公司',
        cert: 'CMA · 福建 JCT-22-0457',
        time: '2026-05-18  08:32',
        scene: '入库前批次抽检',
        items: [
          { name: '二氧化硫残留',  value: '未检出',    std: '≤ 50 mg/kg',  status: 'ok' },
          { name: '亚硝酸盐',      value: '未检出',    std: '≤ 4 mg/kg',   status: 'ok' },
          { name: '铅 (Pb)',       value: '0.012 mg/kg', std: '≤ 0.2 mg/kg', status: 'ok' },
          { name: '镉 (Cd)',       value: '未检出',    std: '≤ 0.05 mg/kg', status: 'ok' },
          { name: '包装完整性',    value: '合格',      std: '一次性锁扣',  status: 'ok' }
        ]
      }
    },
    {
      key: 'cold', iconId: '#i-truck', title: '冷链运输',
      org: '海西冷链 · 闽 C12345', time: '2026-05-18  10:30 ~ 14:55',
      location: '漳州 → 厦门', meta: '车厢 2 ℃ ~ 4 ℃ · 全程不断链', txhash: '0x9f1a…6e08',
      report: {
        no: 'COLD-20260518-C12345',
        agency: '海西冷链 GPS 物联网监控',
        cert: '车厢传感器 ID 4F22A · 每 60 秒上链',
        time: '全程 4 小时 25 分',
        scene: '运输全程温度 + 位置审计',
        items: [
          { name: '车厢温度峰值',    value: '4.1 ℃',     std: '≤ 4 ℃ (临界)', status: 'warn' },
          { name: '车厢温度均值',    value: '2.8 ℃',     std: '2 ~ 4 ℃',     status: 'ok' },
          { name: '断链次数',        value: '0',           std: '= 0',           status: 'ok' },
          { name: 'GPS 路径偏离',    value: '无',          std: '允许 ≤ 500 m', status: 'ok' },
          { name: '到货货架期剩余',  value: '约 18 小时',  std: '≥ 12 小时',    status: 'ok' }
        ]
      }
    },
    {
      key: 'shelf', iconId: '#i-store', title: '门店上架',
      org: '厦门思明 · 沃尔玛超市 SM 城市广场店', time: '2026-05-18  16:08',
      location: '生鲜区 · 货架 03', meta: '上架价 ¥68 / 5 斤', txhash: '0xb204…ac3d',
      report: {
        no: 'CMA-XM20260518-S003',
        agency: '厦门思明区市场监管局 入场抽检',
        cert: 'CMA · 福建 SJG-23-3091',
        time: '2026-05-18  15:55',
        scene: '终端入场复检 (果安扣 Pro 联动)',
        items: [
          { name: '甜蜜素 (Cyclamate)',          value: '未检出', std: '不得检出', status: 'ok' },
          { name: '脱氢乙酸钠',                   value: '未检出', std: '不得检出', status: 'ok' },
          { name: '苯甲酸',                       value: '未检出', std: '不得检出', status: 'ok' },
          { name: '山梨酸',                       value: '未检出', std: '不得检出', status: 'ok' },
          { name: '菌落总数 (cfu/g)',             value: '< 50',   std: '≤ 1000',  status: 'ok' }
        ]
      }
    }
  ]
};

// ====================================================================
// 扫码 → 链上查询
// ====================================================================
function startScan() {
  go('view-scanning');
  const logs = ['scan-log-1','scan-log-2','scan-log-3','scan-log-4'];
  logs.forEach(id => document.getElementById(id).className = 'opacity-30 flex items-center gap-2');
  logs.forEach((id, i) => {
    setTimeout(() => {
      const el = document.getElementById(id);
      el.className = 'text-ok-600 flex items-center gap-2';
      const svg = el.querySelector('svg use');
      if (svg) svg.setAttribute('href', '#i-tick');
    }, 350 + i * 320);
  });
  // 同时去递增计数器（异步，不阻塞动画）
  bumpScanCounter();
  setTimeout(() => { renderTrace(); go('view-trace'); }, 1700);
}

async function bumpScanCounter() {
  try {
    const r = await fetch(`${API_BASE}/scan?batch=${encodeURIComponent(TRACE.batch)}`);
    const j = await r.json();
    if (!j || !j.ok) return;
    const elCount = document.getElementById('scan-count');
    const elFirst = document.getElementById('scan-first');
    const elLast  = document.getElementById('scan-last');
    if (elCount) elCount.textContent = j.count.toLocaleString('zh-CN');
    if (elFirst && j.first_seen) elFirst.textContent = formatTs(j.first_seen);
    if (elLast && j.last_seen) elLast.textContent = formatTs(j.last_seen);
  } catch (_) {}
}

function formatTs(epoch) {
  const d = new Date(epoch * 1000);
  return d.toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
}

function renderTrace() {
  const wrap = document.getElementById('trace-nodes');
  wrap.innerHTML = '';
  TRACE.nodes.forEach((n, idx) => {
    const node = document.createElement('div');
    node.className = 'relative';
    node.innerHTML = `
      <div class="absolute -left-[19px] top-1.5 node-dot bg-ok-500"></div>
      <div class="flex items-start justify-between gap-2 mb-0.5">
        <div class="flex items-center gap-2 flex-wrap">
          <svg class="w-4 h-4 text-navy-500" fill="none" stroke="currentColor" stroke-width="2"><use href="${n.iconId}"/></svg>
          <span class="text-sm font-bold tracking-tight">${n.title}</span>
          <span class="chip bg-ok-100 text-ok-600 text-[10px]"><svg class="w-2.5 h-2.5" fill="none" stroke="currentColor" stroke-width="2.5"><use href="#i-tick"/></svg>已上链</span>
        </div>
        <button onclick="openReport(${idx})" class="shrink-0 flex items-center gap-1 px-2 py-1 rounded-lg bg-navy-100 text-navy-700 text-[10px] font-medium active:scale-[.96] transition">
          <svg class="w-3 h-3"><use href="#i-flask"/></svg>抽样报告
        </button>
      </div>
      <div class="text-xs text-navy-700/75">${n.org}</div>
      <div class="text-[11px] text-navy-700/55 mt-0.5 flex items-center gap-1.5 flex-wrap">
        <svg class="w-3 h-3 inline" fill="none" stroke="currentColor" stroke-width="2"><use href="#i-clock"/></svg>${n.time}
        <span class="text-navy-700/30">·</span>
        <svg class="w-3 h-3 inline" fill="none" stroke="currentColor" stroke-width="2"><use href="#i-pin"/></svg>${n.location}
      </div>
      <div class="text-[10px] text-navy-700/45 mt-0.5">${n.meta}</div>
      <div class="text-[10px] font-mono text-navy-500/70 mt-1">tx ${n.txhash}</div>
    `;
    wrap.appendChild(node);
  });
}

// ====================================================================
// 抽样报告 弹窗
// ====================================================================
function openReport(idx) {
  const n = TRACE.nodes[idx];
  const r = n.report;
  const passCount = r.items.filter(i => i.status === 'ok').length;
  const warnCount = r.items.filter(i => i.status === 'warn').length;
  const failCount = r.items.filter(i => i.status === 'fail').length;
  const overallOk = failCount === 0;

  const itemsHTML = r.items.map(i => {
    const colors = {
      ok:   { chip: 'bg-ok-100 text-ok-600',     icon: '#i-tick',  label: '合格' },
      warn: { chip: 'bg-warn-100 text-warn-600', icon: '#i-alert', label: '临界' },
      fail: { chip: 'bg-mei-50 text-mei-600',    icon: '#i-alert', label: '不合格' }
    }[i.status] || { chip: 'bg-slate-100 text-slate-600', icon: '#i-tick', label: '—' };
    return `
      <div class="flex items-center justify-between py-2 border-b border-navy-100/50 last:border-0">
        <div class="flex-1 min-w-0">
          <div class="text-xs text-navy-900 font-medium truncate">${i.name}</div>
          <div class="text-[10px] text-navy-700/55 mt-0.5">${i.value} <span class="text-navy-700/35">/ ${i.std}</span></div>
        </div>
        <span class="chip ${colors.chip}">
          <svg class="w-2.5 h-2.5"><use href="${colors.icon}"/></svg>${colors.label}
        </span>
      </div>
    `;
  }).join('');

  const modal = document.getElementById('report-modal');
  modal.innerHTML = `
    <div class="absolute inset-0 bg-black/45 backdrop-blur-sm" onclick="closeReport()"></div>
    <div class="absolute inset-x-3 bottom-0 max-w-phone mx-auto rounded-t-3xl bg-white shadow-glass-strong p-5 pb-7 transition-transform translate-y-full" id="report-sheet">
      <div class="w-10 h-1 rounded-full bg-navy-700/15 mx-auto mb-4"></div>
      <div class="flex items-start gap-3 mb-4">
        <div class="icon-tile bg-navy-500/10 text-navy-500">
          <svg><use href="${n.iconId}"/></svg>
        </div>
        <div class="flex-1 min-w-0">
          <div class="text-[10px] text-navy-700/55 uppercase tracking-wider">${n.title} · 抽样检测报告</div>
          <div class="text-base font-bold tracking-tight">${n.org}</div>
          <div class="text-[10px] text-navy-700/55 mt-0.5">报告编号 <span class="font-mono">${r.no}</span></div>
        </div>
        <button onclick="closeReport()" class="w-7 h-7 rounded-lg bg-navy-100 text-navy-700 grid place-items-center">
          <svg class="w-4 h-4"><use href="#i-x"/></svg>
        </button>
      </div>

      <div class="grid grid-cols-2 gap-2 mb-4 text-[10px]">
        <div class="rounded-lg p-2.5 bg-slate-50">
          <div class="text-navy-700/55">检测机构</div>
          <div class="font-bold text-navy-900 mt-0.5">${r.agency}</div>
          <div class="text-navy-700/55 mt-1">${r.cert}</div>
        </div>
        <div class="rounded-lg p-2.5 bg-slate-50">
          <div class="text-navy-700/55">检测时间 · 场景</div>
          <div class="font-bold text-navy-900 mt-0.5">${r.time}</div>
          <div class="text-navy-700/55 mt-1">${r.scene}</div>
        </div>
      </div>

      <div class="flex items-center justify-between mb-2">
        <div class="text-xs font-bold">检测项目 (${r.items.length})</div>
        <div class="flex items-center gap-2 text-[10px]">
          <span class="chip bg-ok-100 text-ok-600">合格 ${passCount}</span>
          ${warnCount ? `<span class="chip bg-warn-100 text-warn-600">临界 ${warnCount}</span>` : ''}
          ${failCount ? `<span class="chip bg-mei-50 text-mei-600">不合格 ${failCount}</span>` : ''}
        </div>
      </div>

      <div class="rounded-xl bg-slate-50 px-3 py-1 mb-4 max-h-[42vh] overflow-y-auto">
        ${itemsHTML}
      </div>

      <div class="flex items-center gap-2 ${overallOk ? 'bg-ok-100 text-ok-600' : 'bg-mei-50 text-mei-600'} rounded-xl px-3 py-2.5">
        <svg class="w-4 h-4"><use href="${overallOk ? '#i-tick' : '#i-alert'}"/></svg>
        <div class="text-xs font-bold">${overallOk ? '本节点检测全部通过 · 报告已上链存证' : '本节点检测异常 · 已触发预警'}</div>
      </div>
    </div>
  `;
  modal.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  // slide up
  requestAnimationFrame(() => {
    const sheet = document.getElementById('report-sheet');
    if (sheet) sheet.classList.remove('translate-y-full');
  });
}

function closeReport() {
  const modal = document.getElementById('report-modal');
  const sheet = document.getElementById('report-sheet');
  if (sheet) sheet.classList.add('translate-y-full');
  setTimeout(() => {
    modal.classList.add('hidden');
    modal.innerHTML = '';
    document.body.style.overflow = '';
  }, 220);
}

// ====================================================================
// 摄像头（试纸拍照视图）
// ====================================================================
let camStream = null;
let lastCamErr = null;

async function startCamera() {
  const v = document.getElementById('cam');
  const fb = document.getElementById('cam-fallback');
  if (!v) return;
  // 强制先释放可能残留的流（QR 扫码刚结束 → 相机尚未释放干净的情形）
  if (camStream) {
    try { camStream.getTracks().forEach(t => t.stop()); } catch (_) {}
    camStream = null;
  }
  try { v.pause(); } catch (_) {}
  v.srcObject = null;

  showCamFallback(fb, '正在启动相机…', '首次访问需点击「允许」相机权限');

  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showCamFallback(fb, '当前浏览器不支持调用相机', '请使用 Safari (iOS) 或 Chrome (Android)');
    return;
  }
  if (!isSecureContext()) {
    showCamFallback(fb, '浏览器禁止在 HTTP 下使用相机', '请通过 HTTPS 打开此页面，或使用「相册选择」上传照片');
    return;
  }

  // 给 OS / 浏览器 250ms 充分释放上一个流（QR 扫码 → detect 切换的关键）
  await new Promise(r => setTimeout(r, 250));

  // 三层降级：理想 → 简化 → 任意
  const tries = [
    { video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 1280 } }, audio: false },
    { video: { facingMode: 'environment' }, audio: false },
    { video: true, audio: false }
  ];
  let err = null;
  for (const constraints of tries) {
    try {
      camStream = await navigator.mediaDevices.getUserMedia(constraints);
      err = null; break;
    } catch (e) { err = e; }
  }
  if (err || !camStream) {
    showCamFallback(fb, '无法打开相机：' + friendlyCamError(err), '点下方「相册选择」上传照片即可');
    return;
  }

  v.srcObject = camStream;
  v.setAttribute('playsinline', '');
  v.muted = true;
  try {
    await v.play();
  } catch (_) { /* autoplay 通常 OK，play 失败也不致命 */ }
  fb.classList.add('hidden');
  lastCamErr = null;
}

function showCamFallback(fb, title, hint) {
  fb.classList.remove('hidden');
  fb.innerHTML = `<div class="text-center px-6">
    <svg class="w-12 h-12 mx-auto opacity-80 mb-2"><use href="#i-camera"/></svg>
    <div class="font-medium">${title}</div>
    <div class="text-[11px] opacity-65 mt-1">${hint}</div>
  </div>`;
}

function friendlyCamError(e) {
  const n = e && e.name;
  if (n === 'NotAllowedError') return '权限被拒绝';
  if (n === 'NotFoundError') return '未检测到相机';
  if (n === 'NotReadableError') return '相机被其他应用占用';
  if (n === 'SecurityError') return '安全策略限制 (需 HTTPS)';
  return e && e.message || String(e);
}

function isSecureContext() {
  return window.isSecureContext === true || location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1';
}

function stopCamera() {
  if (camStream) {
    camStream.getTracks().forEach(t => t.stop());
    camStream = null;
  }
  const v = document.getElementById('cam');
  if (v) v.srcObject = null;
}

// ====================================================================
// QR 扫码（真实摄像头 + jsQR）
// ====================================================================
let qrStream = null;
let qrRAF = null;
let qrScanning = false;

async function startQRScan() {
  if (qrScanning) return;
  qrScanning = true;
  const v = document.getElementById('qr-cam');
  const statusEl = document.getElementById('qr-status');
  const errEl = document.getElementById('qr-error');
  const errText = document.getElementById('qr-error-text');
  errEl.classList.add('hidden');

  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    errText.textContent = '当前浏览器不支持调用相机';
    errEl.classList.remove('hidden');
    qrScanning = false; return;
  }
  if (!isSecureContext()) {
    errText.innerHTML = '浏览器禁止在 HTTP 下调用相机<br/>请通过 HTTPS 打开此页面';
    errEl.classList.remove('hidden');
    qrScanning = false; return;
  }

  try {
    qrStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: 'environment' } }, audio: false
    });
    v.srcObject = qrStream;
    await v.play();
    statusEl.innerHTML = '<svg class="w-4 h-4"><use href="#i-loader"/></svg><span>请将摄像头对准二维码</span>';
    qrFrameLoop();
  } catch (e) {
    errText.innerHTML = friendlyCamError(e);
    errEl.classList.remove('hidden');
    qrScanning = false;
  }
}

function qrFrameLoop() {
  if (!qrScanning) return;
  const v = document.getElementById('qr-cam');
  const c = document.getElementById('qr-canvas');
  if (!v || !v.videoWidth || typeof jsQR === 'undefined') {
    qrRAF = requestAnimationFrame(qrFrameLoop);
    return;
  }
  // 适度降采样以提升性能
  const targetW = 640;
  const ratio = targetW / v.videoWidth;
  c.width = targetW;
  c.height = Math.round(v.videoHeight * ratio);
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(v, 0, 0, c.width, c.height);
  const img = ctx.getImageData(0, 0, c.width, c.height);
  const code = jsQR(img.data, img.width, img.height, { inversionAttempts: 'dontInvert' });
  if (code && code.data) {
    onQRDecoded(code.data);
    return;
  }
  qrRAF = requestAnimationFrame(qrFrameLoop);
}

function onQRDecoded(data) {
  qrScanning = false;
  const statusEl = document.getElementById('qr-status');
  statusEl.innerHTML = `<svg class="w-4 h-4"><use href="#i-tick"/></svg><span class="font-mono text-[11px] truncate max-w-[60vw]">${escapeHTML(data.slice(0, 80))}</span>`;
  statusEl.classList.add('bg-ok-500/85');
  setTimeout(() => {
    stopQRScan();
    statusEl.classList.remove('bg-ok-500/85');
    startScan();   // 复用解析动画 → 溯源
  }, 700);
}

function stopQRScan() {
  qrScanning = false;
  if (qrRAF) { cancelAnimationFrame(qrRAF); qrRAF = null; }
  if (qrStream) {
    qrStream.getTracks().forEach(t => t.stop());
    qrStream = null;
  }
  const v = document.getElementById('qr-cam');
  if (v) v.srcObject = null;
}

// ====================================================================
// 拍照 + 调真实 AI
// ====================================================================
let LAST_IMAGE = null;     // dataURL (jpeg)
let LAST_RESULT = null;
let DETECT_START = 0;

async function capture() {
  const v = document.getElementById('cam');
  const c = document.getElementById('cam-canvas');
  if (!v || !v.srcObject || !v.videoWidth) {
    toast('摄像头未就绪 — 请允许浏览器访问相机，或点「相册选择」上传照片');
    return;
  }
  const maxSide = 1024;
  const ratio = Math.min(maxSide / v.videoWidth, maxSide / v.videoHeight, 1);
  c.width = Math.round(v.videoWidth * ratio);
  c.height = Math.round(v.videoHeight * ratio);
  c.getContext('2d').drawImage(v, 0, 0, c.width, c.height);
  LAST_IMAGE = c.toDataURL('image/jpeg', 0.85);
  await runAI();
}

// 相册选择 — 不设 capture，让 iOS Safari 弹出「拍照 / 照片图库 / 浏览」三选
function pickPhoto() {
  const inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = 'image/*';
  inp.style.cssText = 'position:fixed;left:-9999px;opacity:0;pointer-events:none';
  document.body.appendChild(inp);
  inp.addEventListener('change', async () => {
    try {
      const file = inp.files && inp.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = async () => {
        try {
          LAST_IMAGE = await resizeDataURL(reader.result, 1024);
          await runAI();
        } catch (err) {
          toast('图片处理失败：' + (err && err.message || err));
        }
      };
      reader.onerror = () => toast('读取图片失败');
      reader.readAsDataURL(file);
    } finally {
      // 延迟移除，给 onchange 回调机会触发
      setTimeout(() => inp.remove(), 1000);
    }
  });
  inp.click();
}

function resizeDataURL(dataUrl, maxSide) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      const r = Math.min(maxSide / img.width, maxSide / img.height, 1);
      const c = document.createElement('canvas');
      c.width = Math.round(img.width * r);
      c.height = Math.round(img.height * r);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      resolve(c.toDataURL('image/jpeg', 0.85));
    };
    img.src = dataUrl;
  });
}

function toast(msg) {
  let el = document.getElementById('toast');
  if (!el) {
    el = document.createElement('div');
    el.id = 'toast';
    el.className = 'fixed left-1/2 bottom-24 -translate-x-1/2 z-50 px-4 py-2.5 rounded-xl bg-navy-900 text-white text-xs shadow-glass-strong transition-opacity';
    el.style.maxWidth = '88vw';
    document.body.appendChild(el);
  }
  el.textContent = msg;
  el.style.opacity = '1';
  clearTimeout(toast._t);
  toast._t = setTimeout(() => { el.style.opacity = '0'; }, 3000);
}

async function runAI() {
  go('view-analyzing');
  DETECT_START = Date.now();

  const errEl = document.getElementById('ai-err');
  errEl.classList.add('hidden'); errEl.textContent = '';

  const logs = ['ai-log-1','ai-log-2','ai-log-3','ai-log-4','ai-log-5'];
  logs.forEach(id => { const el = document.getElementById(id); el.className = 'opacity-30 flex items-center gap-2'; el.querySelector('use').setAttribute('href', '#i-loader'); });

  // 视觉日志：前 4 步本地依次完成，第 5 步等真实 API 返回
  const stepInterval = 600;
  for (let i = 0; i < 4; i++) {
    setTimeout(() => {
      const el = document.getElementById(logs[i]);
      el.className = 'text-ok-600 flex items-center gap-2';
      el.querySelector('use').setAttribute('href', '#i-tick');
    }, 250 + i * stepInterval);
  }

  // 同时调用真实 API
  let result, errText = null;
  try {
    const resp = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ image: LAST_IMAGE, batch: TRACE.batch })
    });
    const j = await resp.json().catch(() => null);
    if (!resp.ok || !j || j.ok === false) {
      errText = (j && j.error) || `HTTP ${resp.status}`;
    } else {
      result = j;
    }
  } catch (e) {
    errText = e.message || String(e);
  }

  // 等步骤动画跑完再展示
  const minDuration = 250 + 4 * stepInterval + 400;
  const remain = Math.max(0, minDuration - (Date.now() - DETECT_START));
  await new Promise(r => setTimeout(r, remain));

  const finalEl = document.getElementById(logs[4]);
  if (result) {
    const verdict = result.verdict || 'safe';
    finalEl.className = (verdict === 'safe' ? 'text-ok-600' : verdict === 'review' ? 'text-warn-600' : 'text-mei-600') + ' flex items-center gap-2';
    finalEl.querySelector('use').setAttribute('href', verdict === 'safe' ? '#i-tick' : '#i-alert');
    LAST_RESULT = result;
    setTimeout(() => { paintResult(result); go('view-result'); }, 600);
  } else {
    // 真实失败 — 留在分析页，让用户重试
    finalEl.className = 'text-mei-600 flex items-center gap-2';
    finalEl.querySelector('use').setAttribute('href', '#i-alert');
    errEl.innerHTML = `AI 判读失败：${escapeHTML(errText || '未知错误')}<br/>
      <button onclick="go('view-detect')" class="mt-3 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-navy-500 text-white text-xs">
        <svg class="w-3.5 h-3.5"><use href="#i-refresh"/></svg>重新拍照
      </button>`;
    errEl.classList.remove('hidden');
  }
}

function escapeHTML(s) {
  return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

// ====================================================================
// 结果渲染
// ====================================================================
function paintResult(r) {
  const hero = document.getElementById('verdict-hero');
  const icon = document.getElementById('verdict-icon');
  const title = document.getElementById('verdict-title');
  const sub = document.getElementById('verdict-sub');
  const chip = document.getElementById('verdict-chip');
  const aiStatus = document.getElementById('ai-status');
  const v1 = document.getElementById('val-1'), v2 = document.getElementById('val-2');
  const h1 = document.getElementById('hint-1'), h2 = document.getElementById('hint-2');
  const b1a = document.getElementById('bar-1a'), b1b = document.getElementById('bar-1b');
  const b2a = document.getElementById('bar-2a'), b2b = document.getElementById('bar-2b');
  const snap = document.getElementById('snap-photo');
  const snapTime = document.getElementById('snap-time');
  const snapHash = document.getElementById('snap-hash');
  const summary = document.getElementById('ai-summary');
  const timeEl = document.getElementById('verdict-time');

  // 元素填充
  snap.src = LAST_IMAGE || '';
  const now = new Date();
  snapTime.textContent = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  snapHash.textContent = 'hash: 0x' + Math.random().toString(16).slice(2, 10) + '…' + Math.random().toString(16).slice(2, 6);
  const elapsed = ((Date.now() - DETECT_START) / 1000).toFixed(1);
  timeEl.textContent = elapsed + ' 秒';
  summary.textContent = r.summary || '';

  const t = r.tianmisu || {}, q = r.tuoqing || {};
  v1.textContent = t.value || (t.status === 'negative' ? '未检出' : t.status === 'positive' ? '阳性' : '无效');
  v2.textContent = q.value || (q.status === 'negative' ? '未检出' : q.status === 'positive' ? '阳性' : '无效');
  h1.textContent = t.description || '';
  h2.textContent = q.description || '';
  setStripBars(b1a, b1b, t.status);
  setStripBars(b2a, b2b, q.status);

  // 总体判定
  const v = r.verdict || 'safe';
  hero.classList.remove('verdict-shadow-green','verdict-shadow-red','verdict-shadow-warn','shake');
  if (v === 'safe') {
    hero.classList.add('verdict-shadow-green');
    icon.className = 'w-20 h-20 mx-auto rounded-full bg-ok-500 grid place-items-center text-white mb-3 shadow-lg';
    setIcon(icon, '#i-tick');
    title.textContent = '双重安全'; title.className = 'text-2xl font-bold mb-1 text-ok-600';
    sub.textContent = '区块链档案完整 · AI 试纸阴性';
    chip.className = 'mt-3 inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-ok-100 text-ok-600 text-xs font-medium';
    chip.innerHTML = `<svg class="w-3.5 h-3.5"><use href="#i-clock"/></svg>放心食用 · 检测耗时 ${elapsed} 秒`;
    aiStatus.className = 'chip bg-ok-100 text-ok-600';
    aiStatus.innerHTML = '<svg class="w-3 h-3"><use href="#i-tick"/></svg>阴性';
  } else if (v === 'review') {
    hero.classList.add('verdict-shadow-warn');
    icon.className = 'w-20 h-20 mx-auto rounded-full bg-warn-500 grid place-items-center text-white mb-3 shadow-lg';
    setIcon(icon, '#i-alert');
    title.textContent = '建议复检'; title.className = 'text-2xl font-bold mb-1 text-warn-600';
    sub.textContent = '链上完整，但试纸读数处于临界值';
    chip.className = 'mt-3 inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-warn-100 text-warn-600 text-xs font-medium';
    chip.innerHTML = `<svg class="w-3.5 h-3.5"><use href="#i-alert"/></svg>谨慎食用 · 检测耗时 ${elapsed} 秒`;
    aiStatus.className = 'chip bg-warn-100 text-warn-600';
    aiStatus.innerHTML = '<svg class="w-3 h-3"><use href="#i-alert"/></svg>临界';
  } else {
    hero.classList.add('verdict-shadow-red','shake');
    setTimeout(() => hero.classList.remove('shake'), 500);
    icon.className = 'w-20 h-20 mx-auto rounded-full bg-mei-500 grid place-items-center text-white mb-3 shadow-lg';
    setIcon(icon, '#i-alert');
    title.textContent = '高风险 · 检出异常'; title.className = 'text-2xl font-bold mb-1 text-mei-600';
    sub.textContent = '链上档案完整，但试纸检出违规添加剂';
    chip.className = 'mt-3 inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-mei-50 text-mei-600 text-xs font-medium';
    chip.innerHTML = `<svg class="w-3.5 h-3.5"><use href="#i-alert"/></svg>不建议食用 · 检测耗时 ${elapsed} 秒`;
    aiStatus.className = 'chip bg-mei-50 text-mei-600';
    aiStatus.innerHTML = '<svg class="w-3 h-3"><use href="#i-alert"/></svg>阳性';
  }
}

function setIcon(container, id) {
  container.innerHTML = `<svg class="w-10 h-10" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><use href="${id}"/></svg>`;
}

function setStripBars(a, b, status) {
  a.className = 'ct-line flex-1';
  b.className = 'ct-line flex-1';
  if (status === 'negative') { a.classList.add('bg-mei-500'); b.classList.add('bg-mei-500'); }
  else if (status === 'positive') { a.classList.add('bg-mei-500'); b.classList.add('bg-slate-200'); }
  else { a.classList.add('bg-slate-200'); b.classList.add('bg-slate-200'); }
}

