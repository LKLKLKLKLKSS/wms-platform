// main.js - Mobile WMS Platform 主要前端邏輯處理

// === API 基底位址：使用相對路徑以支援區網／手機連線 ===
// FastAPI 後端與前端同源（後端 8000 port 同時提供 HTML 與 API）
// 不寫死 127.0.0.1，這樣手機連進來時 API 會自動指向同一台伺服器
const API_BASE = window.location.origin;

document.addEventListener('DOMContentLoaded', () => {
  // ================= 倉儲文字清單（取代原熱區圖） =================
  const whTbody = document.getElementById('wh-tbody');
  if (whTbody) {
    let inventoryCache = [];
    let sortKey = 'location';
    let sortAsc = true;

    const $ = (id) => document.getElementById(id);
    const searchInput = $('wh-search');
    const viewSel = $('wh-view-mode');
    const statusSel = $('wh-status-filter');
    const btnRefresh = $('btn-wh-refresh');

    const statusOf = (item) => {
      const t = item.warning_threshold || 0;
      if (item.quantity <= t) return 'low';
      if (item.quantity >= t * 3 && t > 0) return 'full';
      return 'normal';
    };
    const statusLabel = { low: '低庫存', normal: '正常', full: '充足' };

    const escapeHtml = (s) => String(s ?? '').replace(/[&<>"']/g,
      m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));

    const renderRow = (item) => {
      const st = statusOf(item);
      return `<tr>
        <td><span class="wh-loc">${escapeHtml(item.location)}</span></td>
        <td style="font-family:'Outfit',monospace">${escapeHtml(item.part_no)}</td>
        <td>${escapeHtml(item.name)}</td>
        <td style="text-align:right" class="wh-qty">${item.quantity} <span style="color:var(--text-muted);font-weight:400;font-size:11px">${escapeHtml(item.unit||'')}</span></td>
        <td><span class="wh-status ${st}">${statusLabel[st]}</span></td>
      </tr>`;
    };

    const render = () => {
      const q = (searchInput.value || '').trim().toLowerCase();
      const view = viewSel.value;
      const stFilter = statusSel.value;

      let list = inventoryCache.filter(it => {
        if (stFilter !== 'all' && statusOf(it) !== stFilter) return false;
        if (!q) return true;
        return (it.part_no + ' ' + it.name + ' ' + it.location).toLowerCase().includes(q);
      });

      // 排序
      list.sort((a, b) => {
        let va = a[sortKey], vb = b[sortKey];
        if (sortKey === 'status') { va = statusOf(a); vb = statusOf(b); }
        if (typeof va === 'number') return sortAsc ? va - vb : vb - va;
        va = String(va || ''); vb = String(vb || '');
        return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
      });

      if (list.length === 0) {
        whTbody.innerHTML = '<tr><td colspan="5" style="text-align:center;padding:24px;color:var(--text-muted)">沒有符合條件的品項</td></tr>';
        return;
      }

      // 分組
      let html = '';
      if (view === 'flat') {
        html = list.map(renderRow).join('');
      } else {
        const key = view === 'location' ? 'location' : 'part_no';
        const groups = {};
        list.forEach(it => {
          const k = it[key];
          (groups[k] = groups[k] || []).push(it);
        });
        const sortedKeys = Object.keys(groups).sort();
        sortedKeys.forEach(k => {
          const items = groups[k];
          const totalQty = items.reduce((s, it) => s + it.quantity, 0);
          const headerLabel = view === 'location'
            ? `儲位 ${escapeHtml(k)}　・　${items.length} 項商品　・　共 ${totalQty} 件`
            : `${escapeHtml(items[0].name)}（${escapeHtml(k)}）　・　${items.length} 個儲位　・　共 ${totalQty} 件`;
          html += `<tr class="wh-group-header"><td colspan="5">${headerLabel}</td></tr>`;
          html += items.map(renderRow).join('');
        });
      }
      whTbody.innerHTML = html;
    };

    const updateSummary = () => {
      const total = inventoryCache.length;
      const low = inventoryCache.filter(it => statusOf(it) === 'low').length;
      const qty = inventoryCache.reduce((s, it) => s + it.quantity, 0);
      $('wh-stat-total').textContent = total;
      $('wh-stat-low').textContent = low;
      $('wh-stat-qty').textContent = qty.toLocaleString();
      const t = new Date();
      $('wh-stat-time').textContent = '更新於 ' + t.toLocaleTimeString();
    };

    const loadInventory = async () => {
      try {
        const resp = await fetch(API_BASE + '/api/inventory');
        if (!resp.ok) throw new Error('API ' + resp.status);
        inventoryCache = await resp.json();
        updateSummary();
        render();
      } catch (e) {
        whTbody.innerHTML = `<tr><td colspan="5" style="text-align:center;padding:24px;color:#fca5a5">
          無法連線至伺服器（${escapeHtml(e.message)}）。請確認後端是否啟動。
        </td></tr>`;
      }
    };

    // 事件綁定
    searchInput.addEventListener('input', render);
    viewSel.addEventListener('change', render);
    statusSel.addEventListener('change', render);
    btnRefresh.addEventListener('click', loadInventory);

    document.querySelectorAll('#wh-table thead th[data-sort]').forEach(th => {
      th.addEventListener('click', () => {
        const k = th.dataset.sort;
        if (sortKey === k) sortAsc = !sortAsc;
        else { sortKey = k; sortAsc = true; }
        render();
      });
    });

    loadInventory();
    // 每 30 秒自動刷新
    setInterval(loadInventory, 30000);
  }

  // 模擬收到即時通知時的警報卡片動畫效果
  const alertCard = document.getElementById('alert-card');
  if (alertCard) {
    setInterval(() => {
      alertCard.style.transform = 'scale(1.02)';
      alertCard.style.boxShadow = '0 0 20px rgba(239, 68, 68, 0.4)';
      setTimeout(() => {
        alertCard.style.transform = 'scale(1)';
        alertCard.style.boxShadow = 'var(--glass-shadow)';
      }, 500);
    }, 5000); // Pulsate alert every 5 seconds
  }

  // 從後端 FastAPI (SQLite) 獲取真實的儀表板統計數據
  const fetchDashboardStats = async () => {
    try {
      const resp = await fetch(API_BASE + '/api/dashboard/stats');
      if (resp.ok) {
        const stats = await resp.json();
        
        // Update DOM elements if they exist
        const statValues = document.querySelectorAll('.stat-value');
        if (statValues.length >= 3) {
          // Format numbers with commas
          statValues[0].innerHTML = stats.total_inventory.toLocaleString();
          statValues[1].innerHTML = stats.scans_today.toLocaleString();
          statValues[2].innerHTML = stats.low_stock_alerts + ' <span style="font-size:14px; font-weight:400; color:var(--text-secondary)">項物品</span>';
        }
      }
    } catch (e) {
      console.warn("無法連接至 API，目前顯示預設假資料。");
    }
  };

  fetchDashboardStats();
  // 每 30 秒自動刷新一次統計數據
  setInterval(fetchDashboardStats, 30000);

  // ================= 登入與視圖切換邏輯 =================
  const btnEmployeeLogin = document.getElementById('btn-employee-login');
  const btnManagerLogin = document.getElementById('btn-manager-login');
  const modalOverlay = document.getElementById('login-modal-overlay');
  const btnSubmitLogin = document.getElementById('btn-submit-login');
  const btnCancelLogin = document.getElementById('btn-cancel-login');
  
  const managerView = document.getElementById('manager-view');
  const employeeView = document.getElementById('employee-view');
  const pageTitle = document.getElementById('page-title');
  const sidebarNav = document.querySelector('.nav-menu'); // 側邊欄選單
  
  // 開啟登入彈窗
  if(btnEmployeeLogin) {
    btnEmployeeLogin.addEventListener('click', () => {
      modalOverlay.classList.add('active');
    });
  }
  
  // 關閉登入彈窗
  if(btnCancelLogin) {
    btnCancelLogin.addEventListener('click', () => {
      modalOverlay.classList.remove('active');
    });
  }
  
  // 執行員工登入
  if(btnSubmitLogin) {
    btnSubmitLogin.addEventListener('click', () => {
      const acc = document.getElementById('emp-account').value;
      const pwd = document.getElementById('emp-password').value;
      
      // 前端簡易驗證 (先寫死預設密碼)
      if (acc && pwd === '1234') {
        modalOverlay.classList.remove('active');
        
        // UI 切換為員工模式
        if(managerView) managerView.style.display = 'none';
        if(employeeView) employeeView.style.display = 'block';
        if(btnEmployeeLogin) btnEmployeeLogin.style.display = 'none';
        if(btnManagerLogin) btnManagerLogin.style.display = 'inline-block';
        if(pageTitle) pageTitle.innerText = '員工工作站';
        
        // 隱藏側邊欄的其他功能，讓員工只能看當前畫面
        if(sidebarNav) sidebarNav.style.display = 'none';
        const userNameEl = document.querySelector('.user-name');
        if(userNameEl) userNameEl.innerText = acc;
        const userRoleEl = document.querySelector('.user-role');
        if(userRoleEl) userRoleEl.innerText = '前線員工';
        const avatarEl = document.querySelector('.avatar');
        if(avatarEl) avatarEl.innerText = 'E';
        
        // 載入員工的貨物資料
        loadEmployeeInventory();
        
      } else {
        alert('帳號或密碼錯誤！(測試密碼為 1234)');
      }
    });
  }
  
  // 切換回主管
  if(btnManagerLogin) {
    btnManagerLogin.addEventListener('click', () => {
      // 這裡可以直接切換回來
      if(managerView) managerView.style.display = 'block';
      if(employeeView) employeeView.style.display = 'none';
      if(btnEmployeeLogin) btnEmployeeLogin.style.display = 'inline-block';
      if(btnManagerLogin) btnManagerLogin.style.display = 'none';
      if(pageTitle) pageTitle.innerText = '儀表板與熱區分析';
      
      if(sidebarNav) sidebarNav.style.display = 'flex';
      const userNameEl = document.querySelector('.user-name');
      if(userNameEl) userNameEl.innerText = 'Admin';
      const userRoleEl = document.querySelector('.user-role');
      if(userRoleEl) userRoleEl.innerText = '系統管理員';
      const avatarEl = document.querySelector('.avatar');
      if(avatarEl) avatarEl.innerText = 'A';
    });
  }
  
  // 載入員工專屬畫面的貨物清單
  async function loadEmployeeInventory() {
    const tbody = document.getElementById('employee-inventory-list');
    if (!tbody) return;

    try {
      tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; padding:12px;">資料載入中...</td></tr>';
      const resp = await fetch(API_BASE + '/api/inventory');
      if (resp.ok) {
        const data = await resp.json();
        tbody.innerHTML = '';
        if (data.length === 0) {
          tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; padding:12px;">目前無任何貨物資料。</td></tr>';
          return;
        }
        data.forEach(item => {
          const tr = document.createElement('tr');
          tr.style.borderBottom = '1px solid rgba(255,255,255,0.05)';
          tr.innerHTML =
            '<td style="padding: 12px 8px; font-family: \'Outfit\', sans-serif;">' + item.part_no + '</td>' +
            '<td style="padding: 12px 8px;">' + item.name + '</td>' +
            '<td style="padding: 12px 8px;">' +
              '<span style="background: rgba(59, 130, 246, 0.2); color: var(--accent-primary); padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold;">' +
                '<i class="ph ph-map-pin"></i> ' + item.location +
              '</span>' +
            '</td>';
          tbody.appendChild(tr);
        });
      }
    } catch (e) {
      tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; padding:12px; color: #ef4444;">無法連線至伺服器獲取資料。</td></tr>';
    }
  }

  // ================= 模擬相機掃描邏輯 =================
  const btnOpenScanner = document.getElementById('btn-open-scanner');
  const btnCancelScanner = document.getElementById('btn-cancel-scanner');
  const scannerModal = document.getElementById('scanner-modal-overlay');
  const laserLine = document.getElementById('laser-line');
  const scannerTitle = document.getElementById('scanner-title');
  const scannerStatusText = document.getElementById('scanner-status-text');

  let scanTimeout;

  if (btnOpenScanner) {
    btnOpenScanner.addEventListener('click', () => {
      scannerModal.classList.add('active');
      laserLine.style.display = 'block';
      scannerTitle.innerText = '掃描條碼中';
      scannerTitle.style.color = 'inherit';
      scannerStatusText.innerText = '請將鏡頭對準貨物條碼或 QR Code';

      // 模擬 2 秒後掃描成功
      scanTimeout = setTimeout(async () => {
        laserLine.style.display = 'none';
        scannerTitle.innerText = '✅ 掃描成功！';
        scannerTitle.style.color = 'var(--accent-success)';
        scannerStatusText.innerText = '識別到料號: SKU-8821，正在同步資料...';

        try {
          const resp = await fetch(API_BASE + '/api/inventory/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ part_no: 'SKU-8821' })
          });
          if (resp.ok) {
            setTimeout(() => {
              scannerModal.classList.remove('active');
              loadEmployeeInventory();
            }, 1000);
          }
        } catch (e) {
          scannerStatusText.innerText = '❌ 同步失敗，請檢查網路連線。';
        }
      }, 2000);
    });
  }

  if (btnCancelScanner) {
    btnCancelScanner.addEventListener('click', () => {
      clearTimeout(scanTimeout);
      scannerModal.classList.remove('active');
      laserLine.style.display = 'none';
    });
  }

  // ================= 多頁籤切換邏輯 =================
  const tabBtns = document.querySelectorAll('.emp-tab-btn');
  const tabContents = document.querySelectorAll('.emp-tab-content');

  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      tabBtns.forEach(b => b.classList.remove('active'));
      tabContents.forEach(c => c.classList.remove('active'));
      btn.classList.add('active');
      const targetId = btn.getAttribute('data-target');
      const targetContent = document.getElementById(targetId);
      if (targetContent) targetContent.classList.add('active');
    });
  });

});
