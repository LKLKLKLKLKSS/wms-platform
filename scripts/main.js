// main.js - Mobile WMS Platform 主要前端邏輯處理

document.addEventListener('DOMContentLoaded', () => {
  // 產生熱區圖 (Heatmap) 的模擬數據與畫面
  const heatmapContainer = document.getElementById('heatmap');
  
  if (heatmapContainer) {
    const zones = ['A', 'B', 'C', 'D'];
    const generateHeatmap = () => {
      heatmapContainer.innerHTML = '';
      
      // 20 grids total
      for (let i = 0; i < 20; i++) {
        const cell = document.createElement('div');
        cell.className = 'heatmap-cell';
        
        // 隨機產生 0 到 100 的使用強度 (模擬進出頻率)
        const intensity = Math.floor(Math.random() * 100);
        
        // 根據強度決定背景顏色 (熱度高顯示紅色，中等顯示橘黃，低顯示藍色透明)
        let bgColor;
        if (intensity > 80) {
          bgColor = `rgba(239, 68, 68, ${0.4 + (intensity / 200)})`; // High heat (Red)
        } else if (intensity > 50) {
          bgColor = `rgba(245, 158, 11, ${0.3 + (intensity / 300)})`; // Medium heat (Amber)
        } else {
          bgColor = `rgba(59, 130, 246, ${0.1 + (intensity / 500)})`; // Low heat (Blue/Transparent)
        }
        
        cell.style.background = bgColor;
        
        // Name the zone e.g., A-1
        const zoneChar = zones[i % 4];
        const rowNum = Math.floor(i / 4) + 1;
        cell.innerText = `${zoneChar}-${rowNum}`;
        
        // 加入滑鼠懸停時的提示文字 (Tooltip)
        cell.title = `區塊 ${zoneChar}-${rowNum}\n活動頻率: ${intensity}%`;
        
        heatmapContainer.appendChild(cell);
      }
    };

    generateHeatmap();

    // 每 10 秒重新產生一次熱區數據，模擬即時更新的視覺效果
    setInterval(() => {
      // Small animation to show refresh
      heatmapContainer.style.opacity = '0.5';
      setTimeout(() => {
        generateHeatmap();
        heatmapContainer.style.opacity = '1';
        heatmapContainer.style.transition = 'opacity 0.3s';
      }, 300);
    }, 10000);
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
      const resp = await fetch('http://127.0.0.1:8000/api/dashboard/stats');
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
      const resp = await fetch('http://127.0.0.1:8000/api/inventory');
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
          tr.innerHTML = `
            <td style="padding: 12px 8px; font-family: \'Outfit\', sans-serif;">${item.part_no}</td>
            <td style="padding: 12px 8px;">${item.name}</td>
            <td style="padding: 12px 8px;">
               <span style="background: rgba(59, 130, 246, 0.2); color: var(--accent-primary); padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold;">
                 <i class="ph ph-map-pin"></i> ${item.location}
               </span>
            </td>
          `;
          tbody.appendChild(tr);
        });
      }
    } catch(e) {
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

  if(btnOpenScanner) {
    btnOpenScanner.addEventListener('click', () => {
      scannerModal.classList.add('active');
      laserLine.style.display = 'block';
      scannerTitle.innerText = '掃描條碼中';
      scannerTitle.style.color = 'inherit';
      scannerStatusText.innerText = '請將鏡頭對準貨物條碼或 QR Code';
      
      // 模擬 2 秒後掃描成功
      scanTimeout = setTimeout(async () => {
        // 視覺回饋：停止雷射，變更標題為綠色成功
        laserLine.style.display = 'none';
        scannerTitle.innerText = '✅ 掃描成功！';
        scannerTitle.style.color = 'var(--accent-success)';
        scannerStatusText.innerText = '識別到料號: SKU-8821，正在同步資料...';
        
        // 呼叫後端 API 更新資料
        try {
          const resp = await fetch('http://127.0.0.1:8000/api/inventory/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ part_no: 'SKU-8821' })
          });
          if(resp.ok) {
            setTimeout(() => {
              scannerModal.classList.remove('active');
              loadEmployeeInventory(); // 重新載入列表，顯示新的庫存
            }, 1000); // 讓使用者看 1 秒的成功畫面再關閉
          }
        } catch(e) {
          scannerStatusText.innerText = '❌ 同步失敗，請檢查網路連線。';
        }
      }, 2000);
    });
  }

  if(btnCancelScanner) {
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
      // 移除所有按鈕的 active 狀態
      tabBtns.forEach(b => b.classList.remove('active'));
      // 隱藏所有內容
      tabContents.forEach(c => c.classList.remove('active'));
      
      // 啟用當前按鈕與對應內容
      btn.classList.add('active');
      const targetId = btn.getAttribute('data-target');
      const targetContent = document.getElementById(targetId);
      if(targetContent) {
        targetContent.classList.add('active');
      }
    });
  });

});
