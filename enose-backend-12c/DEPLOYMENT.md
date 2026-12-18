# 🚀 Deployment Guide

## Current Issue

Azure App Service (`enose-dashboard-app.azurewebsites.net`) is not auto-deploying from GitHub.

**Symptom**: Route `/dashboard` still shows old dashboard (legacy measurements) instead of new dashboard_new.html (IoT5 telemetry).

---

## ✅ Solution Options

### Option 1: Setup GitHub Actions (Recommended)

A GitHub Actions workflow has been created at `.github/workflows/azure-deploy.yml`.

**Setup Steps:**

1. **Get Azure Container Registry credentials**:
   ```bash
   az acr credential show --name enosedashboard2024 --query "{username:username, password:passwords[0].value}"
   ```

2. **Get Azure Web App Publish Profile**:
   - Go to Azure Portal → `enose-dashboard-app`
   - Click "Get publish profile" (download XML)
   - Copy the entire XML content

3. **Add GitHub Secrets**:
   - Go to: https://github.com/mahendrafhrz/backend/settings/secrets/actions
   - Add these secrets:
     - `AZURE_REGISTRY_USERNAME` = (from step 1)
     - `AZURE_REGISTRY_PASSWORD` = (from step 1)
     - `AZURE_WEBAPP_PUBLISH_PROFILE` = (from step 2, full XML)

4. **Trigger deployment**:
   ```bash
   git commit --allow-empty -m "Trigger GitHub Actions deployment"
   git push origin main
   ```

5. **Monitor deployment**:
   - Go to: https://github.com/mahendrafhrz/backend/actions
   - Watch the workflow run
   - Should complete in 5-10 minutes

---

### Option 2: Manual Docker Deploy

If GitHub Actions is not desired, deploy manually:

```bash
# 1. Build Docker image
cd enose-backend-12c
docker build -t enosedashboard2024.azurecr.io/enose-backend:latest .

# 2. Login to Azure Container Registry
az acr login --name enosedashboard2024

# 3. Push image
docker push enosedashboard2024.azurecr.io/enose-backend:latest

# 4. Restart Azure Web App
az webapp restart --name enose-dashboard-app --resource-group <resource-group>

# 5. Wait 2-3 minutes, then verify
curl https://enose-dashboard-app.azurewebsites.net/dashboard
```

---

### Option 3: Azure Portal Manual Redeploy

1. Go to Azure Portal: https://portal.azure.com
2. Search for `enose-dashboard-app`
3. Click **Deployment Center** (left sidebar)
4. If source is GitHub:
   - Click **Sync** or **Redeploy**
5. If source is Container Registry:
   - Click **Restart** at top
   - Or manually pull latest image

---

## 🧪 Verify Deployment

After deployment, check:

```bash
# Should return HTML starting with "IOT5 CLASS 5C" and "Monitoring Dashboard"
curl https://enose-dashboard-app.azurewebsites.net/dashboard | head -20

# Should show IoT5 dashboard in browser (not legacy dashboard)
# Open: https://enose-dashboard-app.azurewebsites.net/dashboard
```

**Expected**: 
- Title: "Monitoring Dashboard"
- Subtitle: "Real-Time Gas Sensor Telemetry And OTA Management"
- Panels: D1-D7 (Device List, Firmware, Analytics, OTA, System Health, Alarms, Historical Data)

**Wrong (old dashboard)**:
- Title: "Dashboard"  
- Shows: Coffee grading data (High Grade / Low Grade)

---

## 📋 Changes Made

**Commit**: `Cleanup: Remove unused files and make dashboard_new.html the default dashboard`

**Key changes**:
- Route `/dashboard` now serves `dashboard_new.html` (was `dashboard.html`)
- Removed routes `/dashboard_new` and `/dashboard_fixed`
- Deleted old `dashboard.html` file
- Backend function `dashboard()` now includes `dashboard_new.html`

**Files changed**:
- `src/main.rs` - Updated route handler
- `dashboard.html` - Deleted
- `dashboard_new.html` - Now the default dashboard

---

## 🐛 Troubleshooting

**Issue**: Dashboard still shows old version after 10+ minutes

**Possible causes**:

1. **Azure not connected to GitHub**
   - Check Deployment Center → Source
   - If not GitHub, need to setup CI/CD

2. **Browser cache**
   - Hard refresh: Ctrl+Shift+R
   - Or open in Incognito mode

3. **Azure cached old container image**
   - Go to Azure Portal → enose-dashboard-app → Restart
   - Or redeploy via Deployment Center

4. **Wrong repository**
   - Verify Deployment Center points to: `mahendrafhrz/backend`
   - Branch: `main`

**Solution**: Use Option 1 (GitHub Actions) for reliable auto-deployment.

---

## 📞 Support

If deployment still fails after trying all options:

1. Check Azure logs:
   ```bash
   az webapp log tail --name enose-dashboard-app --resource-group <rg-name>
   ```

2. Check GitHub Actions logs:
   https://github.com/mahendrafhrz/backend/actions

3. Verify Docker image exists:
   ```bash
   az acr repository show-tags --name enosedashboard2024 --repository enose-backend
   ```
