// main.js - Mobile WMS Platform logic

document.addEventListener('DOMContentLoaded', () => {
  // Generate Heatmap Data
  const heatmapContainer = document.getElementById('heatmap');
  
  if (heatmapContainer) {
    const zones = ['A', 'B', 'C', 'D'];
    const generateHeatmap = () => {
      heatmapContainer.innerHTML = '';
      
      // 20 grids total
      for (let i = 0; i < 20; i++) {
        const cell = document.createElement('div');
        cell.className = 'heatmap-cell';
        
        // Random usage intensity 0 to 100
        const intensity = Math.floor(Math.random() * 100);
        
        // Determine color based on intensity
        // Low: transparent/slight blue. High: Bright red for "Heat"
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
        
        // Add hover tooltip (simple title for now)
        cell.title = `區塊 ${zoneChar}-${rowNum}\n活動頻率: ${intensity}%`;
        
        heatmapContainer.appendChild(cell);
      }
    };

    generateHeatmap();

    // Re-generate every 10 seconds to simulate real-time updates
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

  // Simulate incoming real-time notifications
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

  // Fetch real Dashboard Stats from FastAPI SQLite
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
  // refresh stats every 30 seconds
  setInterval(fetchDashboardStats, 30000);
});
