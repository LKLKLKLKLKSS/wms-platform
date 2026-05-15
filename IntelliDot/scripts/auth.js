// ============================================================
// PulseWMS — 角色驗證與導覽系統 (auth.js)
// 每個頁面引入此檔案後呼叫 initAuth('pageId') 即可
// ============================================================

const WMS_AUTH_KEY = 'wms_auth';

// 示範帳號（實際可對接後端 API）
const DEMO_USERS = {
  'EMP-001': { name: 'David Lee',   role: 'admin',       password: '1234' },
  'EMP-MGR': { name: '王志明',      role: 'manager',     password: '1234' },
  'EMP-042': { name: 'Sarah Chen',  role: 'warehouse',   password: '1234' },
  'EMP-PRC': { name: '林采薇',      role: 'procurement', password: '1234' },
  'EMP-PRD': { name: '陳建宏',      role: 'production',  password: '1234' },
};

// 角色定義
const ROLE_CONFIG = {
  admin:       { label: '系統管理員', color: '#3b82f6', emoji: '🛡️' },
  manager:     { label: '主管',       color: '#10b981', emoji: '👔' },
  warehouse:   { label: '倉庫人員',   color: '#f59e0b', emoji: '📦' },
  procurement: { label: '採購人員',   color: '#a78bfa', emoji: '🛒' },
  production:  { label: '產線人員',   color: '#ef4444', emoji: '⚙️'  },
};

// 導覽項目定義（id 對應各頁面識別碼）
const ALL_NAV = [
  { id: 'dashboard',        label: '儀表板',   icon: 'ph-squares-four',        href: 'index.html' },
  { id: 'production',       label: '生產工單', icon: 'ph-factory',              href: 'production.html' },
  { id: 'dispatch',         label: '倉庫配發', icon: 'ph-truck',                href: 'dispatch.html' },
  { id: 'purchase',         label: '採購審核', icon: 'ph-shopping-cart-simple', href: 'purchase.html' },
  { id: 'production-line',  label: '產線看板', icon: 'ph-monitor-play',         href: 'production-line.html' },
  { id: 'roles',            label: '權限管理', icon: 'ph-users-three',          href: 'roles.html' },
  { id: 'company',          label: '公司設定', icon: 'ph-buildings',            href: 'company.html' },
  { id: 'integration',      label: '系統對接', icon: 'ph-plugs-connected',      href: 'integration.html' },
];

// 每個角色可以存取的頁面 id
const ROLE_NAV = {
  admin:       ['dashboard','production','dispatch','purchase','production-line','roles','company','integration'],
  manager:     ['dashboard','production','dispatch','purchase','production-line'],
  warehouse:   ['dashboard','dispatch','purchase'],
  procurement: ['dashboard','purchase'],
  production:  ['dashboard','production-line'],
};

// ---- 基本 Auth 函式 ----

function getAuth() {
  try { return JSON.parse(localStorage.getItem(WMS_AUTH_KEY)) || null; }
  catch { return null; }
}

function getCurrentRole() {
  const a = getAuth(); return a ? a.role : null;
}

function wmsLogin(userId, password) {
  const user = DEMO_USERS[userId];
  if (!user || user.password !== password) return { ok: false, msg: '帳號或密碼錯誤' };
  localStorage.setItem(WMS_AUTH_KEY, JSON.stringify({ userId, role: user.role, name: user.name }));
  return { ok: true, role: user.role };
}

function wmsLogout() {
  localStorage.removeItem(WMS_AUTH_KEY);
  window.location.href = 'index.html';
}

// ---- 頁面初始化 ----

/**
 * 每個頁面呼叫此函式：
 * @param {string} pageId     - 當前頁面 id（對應 ALL_NAV 的 id）
 * @param {string[]|null} allowedRoles - 哪些角色可以看此頁面（null = 全開放）
 */
function initAuth(pageId, allowedRoles) {
  const auth = getAuth();

  // 未登入：儀表板顯示登入彈窗，其他頁跳回首頁
  if (!auth) {
    if (pageId !== 'dashboard') {
      window.location.href = 'index.html';
    }
    return;
  }

  const role = auth.role;

  // 權限不足：顯示警告後導回儀表板
  if (allowedRoles && !allowedRoles.includes(role)) {
    document.body.innerHTML = `
      <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100vh;
        background:#0a0e17;color:white;font-family:Inter,sans-serif;gap:16px;text-align:center">
        <div style="font-size:64px">🚫</div>
        <h2 style="font-size:24px">無存取權限</h2>
        <p style="color:#9ca3af">您的職位「${ROLE_CONFIG[role]?.label}」無法存取此頁面</p>
        <a href="index.html" style="padding:10px 24px;background:#3b82f6;color:white;border-radius:8px;text-decoration:none;margin-top:8px">返回儀表板</a>
      </div>`;
    return;
  }

  _renderNav(pageId, auth, role);
  _applyRoleVisibility(role);
}

function _renderNav(pageId, auth, role) {
  const config = ROLE_CONFIG[role] || ROLE_CONFIG.admin;
  const allowed = ROLE_NAV[role] || [];

  // 渲染導覽選單
  const navEl = document.getElementById('auth-nav');
  if (navEl) {
    navEl.innerHTML = ALL_NAV
      .filter(item => allowed.includes(item.id))
      .map(item => `
        <a href="${item.href}" class="nav-item ${item.id === pageId ? 'active' : ''}">
          <i class="ph ${item.icon}"></i>
          <span>${item.label}</span>
        </a>`).join('');
  }

  // 渲染使用者資訊
  const profileEl = document.getElementById('auth-profile');
  if (profileEl) {
    const initial = (auth.name || '?').charAt(0).toUpperCase();
    profileEl.innerHTML = `
      <div class="avatar" style="background:${config.color}">${initial}</div>
      <div class="user-info">
        <span class="user-name">${auth.name}</span>
        <span class="user-role">${config.label}</span>
      </div>
      <button onclick="wmsLogout()" title="登出"
        style="background:none;border:none;color:var(--text-muted);cursor:pointer;
               padding:4px;margin-left:auto;font-size:18px;display:flex;align-items:center;
               transition:color 0.2s" onmouseover="this.style.color='#ef4444'" onmouseout="this.style.color='var(--text-muted)'">
        <i class="ph ph-sign-out"></i>
      </button>`;
  }
}

// 根據 data-allow-roles 屬性控制元素的顯示/隱藏
function _applyRoleVisibility(role) {
  document.querySelectorAll('[data-allow-roles]').forEach(el => {
    const allowed = el.getAttribute('data-allow-roles').split(',').map(s => s.trim());
    el.style.display = allowed.includes(role) ? '' : 'none';
  });
}

// 便利函式：判斷目前角色是否有某操作權限
function canDo(allowedRoles) {
  return allowedRoles.includes(getCurrentRole() || '');
}

// ============================================================
//  裝置偵測與自動導向（手機 ↔ 桌面）
// ============================================================

// 判斷是否為手機（依 UA + 螢幕寬度雙重判斷）
function isMobileDevice() {
  const ua = navigator.userAgent || '';
  const uaMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini|Mobile/i.test(ua);
  const narrow = window.innerWidth <= 820;
  return uaMobile || narrow;
}

// 桌面頁面呼叫此函式：若手機開啟，且角色為倉管 → 跳轉 mobile.html
// 其他角色用手機開：顯示提示但仍可看（因為跑版警告）
function mobileRedirectGuard() {
  if (!isMobileDevice()) return;            // 不是手機 → 不處理
  const auth = getAuth();
  if (!auth) return;                         // 未登入 → 讓登入流程先走
  const role = auth.role;
  // 倉管 → 自動跳轉
  if (role === 'warehouse') {
    if (!location.pathname.endsWith('/mobile.html')) {
      window.location.replace('mobile.html');
    }
    return;
  }
  // 其他角色用手機開 → 在頁面頂部顯示提示橫幅
  if (!document.getElementById('mobile-warn-banner')) {
    const banner = document.createElement('div');
    banner.id = 'mobile-warn-banner';
    banner.style.cssText =
      'position:fixed;top:0;left:0;right:0;z-index:9999;' +
      'background:#f59e0b;color:#1f2937;padding:10px 14px;' +
      'font-size:13px;text-align:center;font-weight:600;' +
      'box-shadow:0 2px 8px rgba(0,0,0,0.3);line-height:1.4';
    banner.innerHTML =
      '⚠️ 此頁面建議在電腦上瀏覽（畫面在手機上可能顯示不全）' +
      '<button onclick="this.parentElement.remove()" ' +
      'style="margin-left:12px;background:rgba(0,0,0,0.15);border:none;' +
      'color:inherit;padding:3px 10px;border-radius:4px;font-weight:600;cursor:pointer">關閉</button>';
    document.body.prepend(banner);
  }
}

// mobile.html 呼叫此函式：若桌面開啟，給溫和提示（不強制跳轉，方便測試）
function desktopOpenedMobileNotice() {
  if (isMobileDevice()) return;
  if (document.getElementById('desktop-on-mobile-banner')) return;
  const banner = document.createElement('div');
  banner.id = 'desktop-on-mobile-banner';
  banner.style.cssText =
    'position:fixed;top:0;left:0;right:0;z-index:9999;' +
    'background:#3b82f6;color:white;padding:8px 14px;' +
    'font-size:13px;text-align:center';
  banner.innerHTML =
    'ℹ️ 這是手機端介面，相機掃碼功能建議在手機上使用。' +
    '<a href="index.html" style="color:white;text-decoration:underline;margin-left:8px">回桌面版</a>';
  document.body.prepend(banner);
}
