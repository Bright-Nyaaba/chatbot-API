# Step-by-Step: Deploy to Google Cloud Run via GitHub

## Prerequisites
- GitHub account (free at https://github.com)
- Google Cloud account (free tier available at https://cloud.google.com)
- Your chatbot code ready

## Step 1: Initialize Git Repository

```powershell
cd c:\Users\PC\Desktop\chatbot

# Initialize git
git init

# Configure git
git config --global user.name "Your Name"
git config --global user.email "your@email.com"

# Add all files
git add .

# Initial commit
git commit -m "Initial chatbot API deployment"
```

## Step 2: Create GitHub Repository

1. Go to https://github.com/new
2. Create repository named `chatbot-api`
3. **Do NOT initialize** with README (you have one)
4. Click "Create repository"
5. Copy the repository URL (looks like: `https://github.com/YOUR_USERNAME/chatbot-api.git`)

## Step 3: Push Code to GitHub

```powershell
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/chatbot-api.git

# Rename branch to main
git branch -M main

# Push code
git push -u origin main
```

**Verify**: Visit `https://github.com/YOUR_USERNAME/chatbot-api` - your code should be there!

## Step 4: Setup Google Cloud Project

### 4.1 Create GCP Project
1. Go to https://console.cloud.google.com
2. Click the project dropdown at top
3. Click "New Project"
4. Name: `chatbot-api-prod`
5. Click "Create"
6. Wait for project to activate

### 4.2 Enable Required APIs
1. Use search bar to find: "Cloud Run API"
2. Click it and press "Enable"
3. Repeat for: "Container Registry API"

### 4.3 Create Service Account
1. Go to: https://console.cloud.google.com/iam-admin/serviceaccounts
2. Click "Create Service Account"
3. Service account ID: `github-deployer`
4. Click "Create and Continue"
5. Grant this role: "Cloud Run Admin"
6. Click "Continue" then "Done"

### 4.4 Generate Service Account Key
1. Click on the service account you just created
2. Go to "Keys" tab
3. Click "Add Key" > "Create new key"
4. Select "JSON"
5. Click "Create"
6. A JSON file downloads - **save this securely**

## Step 5: Add Secrets to GitHub

1. Go to: `https://github.com/YOUR_USERNAME/chatbot-api/settings/secrets/actions`
2. Click "New repository secret" for each:

### Secret 1: GCP_PROJECT_ID
- **Name**: `GCP_PROJECT_ID`
- **Value**: Get from https://console.cloud.google.com (shown at top, looks like: `chatbot-api-prod-123456`)
- Click "Add secret"

### Secret 2: GCP_SA_KEY
- **Name**: `GCP_SA_KEY`
- **Value**: Copy entire contents of the JSON file downloaded earlier
- Click "Add secret"

### Secret 3: GCP_REGION
- **Name**: `GCP_REGION`
- **Value**: `us-central1` (or your preferred region)
- Click "Add secret"

### Secret 4: SECRET_KEY
- **Name**: `SECRET_KEY`
- **Value**: `78b4fd359a10e62c78b4fd359a10e62c78b4fd359a10e62c78b4fd359a10e62c` (from your .env)
- Click "Add secret"

### Secret 5: OPENAI_API_KEY
- **Name**: `OPENAI_API_KEY`
- **Value**: `sk-proj-YOUR-ACTUAL-API-KEY-HERE-REPLACE` (your OpenAI key from .env)
- Click "Add secret"

### Secret 6: DATABASE_URL
- **Name**: `DATABASE_URL`
- **Value**: `sqlite:///./chatbot.db`
- Click "Add secret"

**Verify**: You should have 6 secrets listed.

## Step 6: Trigger Deployment

1. Go to your repository: `https://github.com/YOUR_USERNAME/chatbot-api`
2. Click "Actions" tab
3. Click "Deploy to Google Cloud Run" workflow
4. Click "Run workflow" > "Run workflow"
5. Watch the deployment happen in real-time!

## Step 7: Monitor Deployment

1. During deployment, check:
   - GitHub Actions tab for logs
   - https://console.cloud.google.com/run for Cloud Run services

2. When complete, you'll see a URL like:
   ```
   https://chatbot-api-xxxxx.run.app
   ```

## Step 8: Test Your Deployment

```powershell
# Test if running
curl https://chatbot-api-xxxxx.run.app/docs

# Register user
curl -X POST https://chatbot-api-xxxxx.run.app/register `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=admin&password=SecurePass123"

# Login
curl -X POST https://chatbot-api-xxxxx.run.app/login `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=admin&password=SecurePass123"

# Try chat (replace TOKEN with your login token)
curl -X POST https://chatbot-api-xxxxx.run.app/chat `
  -H "Authorization: Bearer TOKEN" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "message=Hello!"
```

## Future Deployments

Now every time you push to GitHub:
```powershell
git add .
git commit -m "Your changes"
git push origin main
```

Automatic deployment will happen! Check the "Actions" tab to watch it deploy.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Workflow fails | Check GitHub Actions logs |
| 401 Unauthorized | Check all secrets are correct |
| Service won't start | Check logs in Cloud Run console |
| 403 Permission Denied | Verify service account has "Cloud Run Admin" role |
| Build times out | Increase timeout in deploy.yml |

## Cost Estimate (Google Cloud Free Tier Covers)

- ✅ **Cloud Run**: 180k requests/month free
- ✅ **Cloud Build**: 120 build-minutes/day free
- ✅ **Container Registry**: 1 store/month free
- 📊 **Monitoring**: Free tier included

You won't be charged unless you exceed these limits.

## Dashboard

Access your deployed chatbot:
- **App**: https://chatbot-api-xxxxx.run.app/docs
- **GCP Console**: https://console.cloud.google.com/run
- **GitHub Actions**: https://github.com/YOUR_USERNAME/chatbot-api/actions

---

✅ **All done!** Your chatbot is now continuously deployed from GitHub to Google Cloud Run.
