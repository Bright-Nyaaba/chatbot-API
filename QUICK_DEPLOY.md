# 🚀 Quick Cloud Deployment Guide

## Skip Local Setup - Deploy Directly from GitHub

### Option 1: Google Cloud Run (Recommended)
**No Docker/gcloud needed - just push to GitHub**

1. **Initialize Git**
```bash
cd c:\Users\PC\Desktop\chatbot
git init
git add .
git commit -m "Initial chatbot deployment"
```

2. **Create GitHub Repository**
   - Go to https://github.com/new
   - Create `chatbot-api` repository
   - Don't initialize with README (you have one)

3. **Push to GitHub**
```bash
git remote add origin https://github.com/YOUR_USERNAME/chatbot-api.git
git branch -M main
git push -u origin main
```

4. **Deploy to Cloud Run**
   - Go to: https://console.cloud.google.com/run
   - Click "Create Service"
   - Select "Continuously deploy from a repository"
   - Authorize GitHub and select your `chatbot-api` repo
   - Build settings:
     - Dockerfile: `Dockerfile` (root)
     - Build type: Docker
   - Runtime settings:
     - Memory: 512 MB (minimum)
     - CPU: 2
     - Timeout: 3600s
   - Environment variables:
     - `APP_ENV`: `production`
     - `SECRET_KEY`: Generate and paste your 64-char key
     - `OPENAI_API_KEY`: sk-your-api-key
   - Click "Deploy"

**Result**: Your chatbot runs at `https://chatbot-api-<random>.run.app`

---

### Option 2: Heroku (Simplest if you have account)

1. **Connect GitHub to Heroku**
   - Log in at https://dashboard.heroku.com
   - Create new app
   - Go to Deploy tab
   - Connect to GitHub
   - Select your `chatbot-api` repository
   - Enable "Automatic deploys"

2. **Set Environment Variables**
   - Go to Settings tab
   - Add Config Vars:
     - `APP_ENV`: `production`
     - `SECRET_KEY`: Your 64-char key
     - `OPENAI_API_KEY`: Your API key
     - `DATABASE_URL`: (Heroku Postgres recommended)

3. **Deploy**
   - Click "Deploy Branch"

**Result**: Your chatbot runs at `https://your-app-name.herokuapp.com`

---

### Option 3: AWS Elastic Beanstalk

1. **Install AWS CLI**
```bash
pip install awsebcli
```

2. **Initialize EB**
```bash
cd c:\Users\PC\Desktop\chatbot
eb init -p docker chatbot-api
```

3. **Deploy**
```bash
eb create chatbot-env
eb setenv APP_ENV=production SECRET_KEY=your-key OPENAI_API_KEY=sk-your-key
eb deploy
```

---

### Option 4: DigitalOcean App Platform

1. **Fork or clone repo to GitHub**

2. **Go to App Platform**
   - https://cloud.digitalocean.com/apps
   - Click "Create App"
   - Connect GitHub and select repo
   - Choose Dockerfile build

3. **Set Environment**
   - Add as env vars:
     - `APP_ENV`: `production`
     - `SECRET_KEY`: Your key
     - `OPENAI_API_KEY`: Your key

4. **Deploy** - Click "Deploy"

---

## Quick Commands Reference

### Test Deployment
```bash
# Register
curl -X POST https://your-domain/register \
  -d "username=testuser&password=TestPass123"

# Login
curl -X POST https://your-domain/login \
  -d "username=testuser&password=TestPass123"

# Chat
curl -X POST https://your-domain/chat \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d "message=Hello!"
```

### Monitor
- **Cloud Run**: https://console.cloud.google.com/run
- **Heroku**: https://dashboard.heroku.com
- **AWS**: https://console.aws.amazon.com/elasticbeanstalk
- **DigitalOcean**: https://cloud.digitalocean.com/apps

---

## 🔐 Security Checklist

- [ ] Change `SECRET_KEY` to random value
- [ ] Add your real `OPENAI_API_KEY`
- [ ] Enable HTTPS (automatic on Cloud Run/Heroku)
- [ ] Set `APP_ENV=production`
- [ ] Use managed database service (not SQLite in production)
- [ ] Set up API key rotation
- [ ] Enable logging and monitoring

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| 401 Invalid Token | Token expired or invalid; get new token |
| 503 Service Unavailable | OpenAI API down or invalid key |
| Database locked | Upgrade to PostgreSQL (managed) |
| CORS error | Update `allow_origins` in chatbot.py |

---

**🎯 Recommended Path**: Github → Google Cloud Run (free tier, easiest)
