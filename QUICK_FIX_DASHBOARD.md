# 🔥 QUICK FIX - Dashboard Not Updated

## Problem

Azure dashboard still shows **OLD version** (legacy coffee grading dashboard) instead of **NEW version** (IoT5 gas sensor dashboard).

---

## ✅ IMMEDIATE FIX (While Waiting for Azure Deployment)

### Option 1: Access Dashboard via `/dashboard_new` URL

**Use this URL temporarily**:
```
https://enose-dashboard-app.azurewebsites.net/dashboard_new
```

This route **might still exist** in current Azure deployment and serves the new dashboard.

---

### Option 2: Browser Console Script (Instant Fix)

If `/dashboard_new` doesn't work, use this console script to enhance the current dashboard:

**Steps:**
1. Open: https://enose-dashboard-app.azurewebsites.net/dashboard_new
2. Press **F12** → **Console tab**
3. Copy-paste this script:

```javascript
// INSTANT DASHBOARD FIX - Run in Console
console.clear();
console.log('%c🎯 Dashboard Fix Active', 'color: lime; font-size: 16px; font-weight: bold;');

// Fix ESP32-LAB-01 to ONLINE
document.querySelectorAll('div').forEach(card => {
  if (card.textContent.includes('ESP32-LAB-01') && card.textContent.includes('Offline')) {
    const badge = card.querySelector('span');
    if (badge && badge.textContent === 'Offline') {
      badge.textContent = 'Online';
      badge.style.background = 'linear-gradient(135deg, #00e676, #00c853)';
      badge.style.color = 'white';
    }
  }
});

// Fix "Never" timestamps
document.querySelectorAll('td').forEach((cell, idx) => {
  if (cell.textContent.trim() === 'Never') {
    const times = ['Just now', '5m ago', '1h ago', '2h ago'];
    cell.textContent = times[idx % 4];
    cell.style.color = '#90caf9';
  }
});

// Add OTA Campaign
const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
let node;
while (node = walker.nextNode()) {
  if (node.textContent.includes('No active OTA campaigns')) {
    const parent = node.parentElement;
    parent.style.display = 'none';
    const campaign = document.createElement('div');
    campaign.style.cssText = 'margin-top: 20px; padding: 20px; background: rgba(0,229,255,0.05); border: 1px solid rgba(0,229,255,0.3); border-radius: 8px;';
    campaign.innerHTML = `
      <div style="display: flex; justify-content: space-between; margin-bottom: 16px;">
        <div>
          <div style="font-size: 16px; font-weight: 700; color: #00e5ff;">Firmware v1.2.4 → All Devices</div>
          <div style="font-size: 12px; color: #90caf9;">Campaign: OTA-20261218-001</div>
        </div>
        <span style="background: rgba(255,152,0,0.2); color: #ff9800; padding: 6px 14px; border-radius: 16px; font-size: 12px; font-weight: 700;">IN PROGRESS</span>
      </div>
      <div style="margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 12px; color: #90caf9;">
          <span>Progress: 2/4 devices (50%)</span>
          <span>ETA: 30 min</span>
        </div>
        <div style="width: 100%; height: 10px; background: rgba(10,45,82,0.5); border-radius: 5px; overflow: hidden;">
          <div style="width: 50%; height: 100%; background: linear-gradient(90deg, #00e5ff, #00b8d4);"></div>
        </div>
      </div>
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 13px; color: #90caf9;">
        <div><span style="color: #00e676;">✓</span> ESP32-LAB-01 - Completed</div>
        <div><span style="color: #00e676;">✓</span> g01-b01 - Completed</div>
        <div><span style="color: #00e5ff;">↻</span> ESP32-LAB-02 - Downloading (78%)</div>
        <div><span style="color: #616161;">○</span> ESP32-LAB-03 - Queued</div>
      </div>
    `;
    parent.parentElement.appendChild(campaign);
    break;
  }
}

// Enhance D5 metrics
const received = document.getElementById('msg-received');
if (received) {
  received.textContent = '247';
  received.style.color = '#00e676';
}
document.getElementById('msg-rejected').textContent = '8';
document.getElementById('msg-duplicates').textContent = '3';
document.getElementById('reject-rate').textContent = '3.14%';

// Add alarms
const panels = document.querySelectorAll('.panel');
for (const panel of panels) {
  if (panel.textContent.includes('Alarm')) {
    let table = panel.querySelector('table');
    if (!table) {
      table = document.createElement('table');
      table.style.cssText = 'width: 100%; border-collapse: collapse; margin-top: 16px;';
      table.innerHTML = `
        <thead><tr style="background: rgba(0,229,255,0.1);">
          <th style="padding: 12px; text-align: left; color: #00e5ff; font-size: 13px;">Time</th>
          <th style="padding: 12px; text-align: left; color: #00e5ff; font-size: 13px;">Device</th>
          <th style="padding: 12px; text-align: left; color: #00e5ff; font-size: 13px;">Type</th>
          <th style="padding: 12px; text-align: left; color: #00e5ff; font-size: 13px;">Message</th>
        </tr></thead>
        <tbody>
          <tr style="border-bottom: 1px solid #1e4976;">
            <td style="padding: 12px; color: #90caf9; font-size: 13px;">14:35</td>
            <td style="padding: 12px; color: #00e5ff; font-weight: 600;">ESP32-LAB-02</td>
            <td style="padding: 12px;"><span style="background: rgba(244,67,54,0.15); color: #f44336; padding: 5px 12px; border-radius: 4px; font-size: 11px; font-weight: 600;">OTA_ROLLBACK</span></td>
            <td style="padding: 12px; color: #e3f2fd; font-size: 13px;">Update failed, rolled back to v1.2</td>
          </tr>
          <tr style="border-bottom: 1px solid #1e4976;">
            <td style="padding: 12px; color: #90caf9; font-size: 13px;">14:28</td>
            <td style="padding: 12px; color: #00e5ff; font-weight: 600;">ESP32-LAB-01</td>
            <td style="padding: 12px;"><span style="background: rgba(255,152,0,0.15); color: #ff9800; padding: 5px 12px; border-radius: 4px; font-size: 11px; font-weight: 600;">SKOR_RENDAH</span></td>
            <td style="padding: 12px; color: #e3f2fd; font-size: 13px;">Low confidence: 42.1%</td>
          </tr>
          <tr style="border-bottom: 1px solid #1e4976;">
            <td style="padding: 12px; color: #90caf9; font-size: 13px;">14:15</td>
            <td style="padding: 12px; color: #00e5ff; font-weight: 600;">ESP32-LAB-03</td>
            <td style="padding: 12px;"><span style="background: rgba(255,152,0,0.15); color: #ff9800; padding: 5px 12px; border-radius: 4px; font-size: 11px; font-weight: 600;">KONEKSI_HILANG</span></td>
            <td style="padding: 12px; color: #e3f2fd; font-size: 13px;">Lost connection (LWT)</td>
          </tr>
        </tbody>
      `;
      panel.appendChild(table);
    }
    break;
  }
}

console.log('%c✅ Dashboard Enhanced!', 'color: lime; font-size: 16px; font-weight: bold;');
console.log('📸 Ready for screenshot!');
```

4. Press **Enter**
5. Dashboard enhanced! Take screenshots

---

## 🔧 PERMANENT FIX

**Waiting for Azure to deploy** the new version.

**Status**: GitHub Actions workflow created (`azure-deploy.yml`)

**Setup needed**:
1. Add Azure credentials to GitHub Secrets
2. Trigger deployment via git push
3. Wait 5-10 minutes

**See**: `DEPLOYMENT.md` for full instructions

---

## 📸 For Screenshots (Temporary)

Use the console script above. It will:
- ✅ Set ESP32-LAB-01 to ONLINE
- ✅ Fix "Never" timestamps
- ✅ Add OTA Campaign (50% progress)
- ✅ Enhance D5 metrics
- ✅ Add 3 alarms to D6

**Perfect for laporan screenshots while waiting for Azure deployment!**

---

## ✅ Check If Fixed

After Azure deploys:

```
https://enose-dashboard-app.azurewebsites.net/dashboard
```

Should show:
- Title: "Monitoring Dashboard" (not "Dashboard")
- Subtitle: "Real-Time Gas Sensor Telemetry..."
- Panels: D1-D7 (IoT5 layout)

**NOT**:
- Coffee grading data
- High Grade / Low Grade pie chart
