# Automated Deployment Guide

Your backend is now configured for **fully automated deployment**. Choose one:

## ✅ Option 1: GitHub Actions → Render (Recommended - Fully Automated)

This is the **easiest** - once set up, every push deploys automatically.

### Setup (5 minutes, one-time):

1. **Create Render account & service** (manual, 2 min):
   - Go to https://render.com
   - Sign up (GitHub, Google, or email)
   - Go to Dashboard → Click "New Web Service"
   - Choose "Public Git repository"
   - Paste: `https://github.com/[your-username]/[repo-name]`
   - Root directory: `backend`
   - Start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
   - Keep Advanced settings on free tier
   - Click "Create Web Service"
   - Wait ~30 seconds, you get a URL like: `https://nive-ai-backend-xxxx.onrender.com`

2. **Get Deploy Hook** (manual, 1 min):
   - In Render dashboard, go to your service
   - Settings tab → Copy "Deploy Hook" URL

3. **Add GitHub Secret** (manual, 1 min):
   - Go to your repo on GitHub
   - Settings → Secrets and variables → Actions
   - Click "New repository secret"
   - Name: `RENDER_DEPLOY_HOOK`
   - Value: Paste the Deploy Hook URL from step 2
   - Click "Add secret"

### Done! Now automatic:
```bash
git push origin main  # Triggers GitHub Actions
# → Render deploys in ~30 seconds automatically
```

Then update frontend to point to your new backend:

```bash
# Edit frontend/.env
REACT_APP_BACKEND_URL=https://nive-ai-backend-xxxx.onrender.com

# Rebuild and deploy frontend
cd frontend && yarn build
netlify deploy --dir=build --prod
```

---

## ✅ Option 2: Deploy Locally with Docker (For Testing)

Test everything locally before pushing:

```bash
# Start all services (MongoDB, Backend, Frontend)
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop
docker-compose down
```

Access at:
- Backend: http://localhost:8000/api/health
- Frontend: http://localhost:3000

---

## ✅ Option 3: Manual Docker Push + Deploy

If you want to push Docker image to Docker Hub:

```bash
# Build backend image
docker build -t your-dockerhub-username/nive-ai-backend:latest ./backend

# Login and push
docker login
docker push your-dockerhub-username/nive-ai-backend:latest

# Deploy from Docker Hub image to Render/Railway/anywhere
```

---

## ⚙️ Environment Variables Needed on Render

Once service is live, add these in Render Dashboard → Environment:

```
MONGO_URL=mongodb+srv://[user]:[pass]@cluster.mongodb.net/?retryWrites=true
DB_NAME=test_database
CORS_ORIGINS=https://nive-ai.netlify.app
RAZORPAY_KEY_ID=rzp_live_T4OCppGEN1u7ax
RAZORPAY_KEY_SECRET=[from backend/.env]
HF_API_URL=https://4idn-my-lovable-api.hf.space/v1/chat/completions
JWT_SECRET=[from backend/.env]
```

---

## 🔗 MongoDB Setup (Cloud)

Your backend needs a cloud MongoDB connection string. Options:

### Free Tier (Recommended):
1. Go to https://mongodb.com/cloud/atlas
2. Sign up → Create Free Cluster
3. Create database user
4. Whitelist all IPs (0.0.0.0/0)
5. Copy connection string: `mongodb+srv://user:pass@...`
6. Add to Render environment as `MONGO_URL`

---

## ✅ What's Configured

- ✅ Docker setup for backend (FastAPI + Python 3.11)
- ✅ Docker setup for frontend (Node.js build)
- ✅ docker-compose for local testing
- ✅ render.yaml for Render deployment
- ✅ GitHub Actions workflow for auto-deploy
- ✅ Dockerfile for both services

## Next Steps

1. Push code to GitHub: `git push origin main`
2. Complete Render setup above (one-time)
3. Add GitHub secret (one-time)
4. Every future push auto-deploys!
