# GitHub Secrets Setup for Auto-Deployment

Follow these steps to enable automatic deployment to Azure whenever you push to GitHub.

## Step 1: Go to GitHub Secrets Page

Open this URL in your browser:
```
https://github.com/mahendrafhrz/backend/settings/secrets/actions
```

## Step 2: Add Three Secrets

Click "New repository secret" for each of these:

### Secret 1: `AZURE_REGISTRY_USERNAME`
**Value:**
```
enosedashboard2024
```

---

### Secret 2: `AZURE_REGISTRY_PASSWORD`
**Value:**
```
EK8TZY5RZtzFRDiyEt2L5xFWZlnlln7IWUidixYevi2c5Fa8jPf7JQQJ99CIACyXRr3Eqg7NAAACAZCRv620
```

---

### Secret 3: `AZURE_WEBAPP_PUBLISH_PROFILE`
**Value:** (copy entire XML below)
```xml
<publishData><publishProfile profileName="enose-dashboard-app - Web Deploy" publishMethod="MSDeploy" publishUrl="enose-dashboard-app.scm.azurewebsites.net:443" msdeploySite="enose-dashboard-app" userName="REDACTED" userPWD="REDACTED" destinationAppUrl="http://enose-dashboard-app.azurewebsites.net" SQLServerDBConnectionString="REDACTED" mySQLDBConnectionString="" hostingProviderForumLink="" controlPanelLink="https://portal.azure.com" webSystem="WebSites"><databases /></publishProfile><publishProfile profileName="enose-dashboard-app - FTP" publishMethod="FTP" publishUrl="ftps://waws-prod-hk1-037.ftp.azurewebsites.windows.net/site/wwwroot" ftpPassiveMode="True" userName="REDACTED" userPWD="REDACTED" destinationAppUrl="http://enose-dashboard-app.azurewebsites.net" SQLServerDBConnectionString="REDACTED" mySQLDBConnectionString="" hostingProviderForumLink="" controlPanelLink="https://portal.azure.com" webSystem="WebSites"><databases /></publishProfile><publishProfile profileName="enose-dashboard-app - Zip Deploy" publishMethod="ZipDeploy" publishUrl="enose-dashboard-app.scm.azurewebsites.net:443" userName="REDACTED" userPWD="REDACTED" destinationAppUrl="http://enose-dashboard-app.azurewebsites.net" SQLServerDBConnectionString="REDACTED" mySQLDBConnectionString="" hostingProviderForumLink="" controlPanelLink="https://portal.azure.com" webSystem="WebSites"><databases /></publishProfile></publishData>
```

## Step 3: Trigger Deployment

After adding all 3 secrets, make a small change and push to trigger the workflow:

```bash
cd c:\Users\User\group-a2-c12-iot\enose-backend-12c
git commit --allow-empty -m "Trigger deployment"
git push origin main
```

## Step 4: Monitor Deployment

Go to GitHub Actions to watch the deployment:
```
https://github.com/mahendrafhrz/backend/actions
```

The workflow will:
1. Build a new Docker image with your latest code
2. Push it to Azure Container Registry as `v8`
3. Update Azure App Service to use the new image
4. Restart the app

This takes about 5-10 minutes. After it completes, check:
```
https://enose-dashboard-app.azurewebsites.net/dashboard
```

It should now show the NEW IoT5 dashboard instead of the old coffee dashboard.

---

## Alternative: Manual Trigger Without Secrets

If you don't want to set up secrets, you can manually trigger deployment from Azure Portal:

1. Go to: https://portal.azure.com
2. Find your App Service: `enose-dashboard-app`
3. Go to **Deployment Center** in the left menu
4. Click **Sync** or **Redeploy**
5. Wait 5-10 minutes

---

## For Immediate Screenshots (while waiting for deployment)

Use this URL directly:
```
https://enose-dashboard-app.azurewebsites.net/dashboard_new
```

Or use the console script from `QUICK_FIX_DASHBOARD.md` on the current dashboard.
