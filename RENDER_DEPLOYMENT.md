# Backend Deployment to Render (with MongoDB)

## Quick Start (3 steps)

### Step 1: Push Code to GitHub
```bash
cd /app
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/nive-ai.git
git push -u origin main
```

### Step 2: Set Up MongoDB on Render
1. Go to [render.com](https://render.com)
2. Sign up / Log in
3. Click "New +" → "MongoDB"
4. Create a free MongoDB instance
5. Copy the **MongoDB connection string** (save it!)

### Step 3: Deploy Backend
1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repo (`nive-ai`)
4. Configure:
   - **Name**: `nive-ai-backend`
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn server:app --host 0.0.0.0 --port 8000`
   - **Root Directory**: `backend`

5. Add Environment Variables:
   - `MONGO_URL` → Paste your MongoDB connection string from Step 2
   - `DB_NAME` → `test_database`
   - `CORS_ORIGINS` → `https://nive-ai.netlify.app`
   - `JWT_SECRET` → Generate a strong random string (or use existing)
   - `RAZORPAY_KEY_ID` → Your key
   - `RAZORPAY_KEY_SECRET` → Your key
   - `HF_API_URL` → Your API URL
   - `EMERGENT_LLM_KEY` → (optional, not used anymore)

6. Click "Create Web Service"
7. Wait for deployment (2-5 minutes)
8. Copy the deployed URL (e.g., `https://nive-ai-backend.onrender.com`)

### Step 4: Update Frontend
```bash
# Edit frontend/.env
REACT_APP_BACKEND_URL=https://nive-ai-backend.onrender.com

# Rebuild and redeploy
cd frontend
yarn build
netlify deploy --dir=build --prod
```

## If Using render.yaml Auto-Config
The `render.yaml` file in the root is pre-configured. Render will auto-detect it and use those settings.

## Troubleshooting

**Deployment fails during build:**
- Check your requirements.txt is in `/app/backend/`
- Ensure your GitHub repo is public or grant access to Render

**Backend won't start:**
- Check MongoDB connection string is correct
- Verify all environment variables are set
- Check backend logs in Render dashboard

**CORS errors:**
- Update `CORS_ORIGINS` in backend env vars to include your frontend URL
- Example: `https://nive-ai.netlify.app,http://localhost:3000`

**Still won't connect:**
- Test backend directly: `curl https://your-backend-url/api/health`
- Check frontend browser console (F12) for exact error

## MongoDB on Render Alternatives

**Option A: Free MongoDB Atlas (Recommended)**
1. Go to [mongodb.com/cloud/atlas](https://mongodb.com/cloud/atlas)
2. Sign up free
3. Create a cluster
4. Get connection string
5. Use in `MONGO_URL`

**Option B: Render's MongoDB**
- Easy but less free tier
- Set up in Render dashboard

**Option C: Local MongoDB (for testing)**
- Not recommended for production

---

Once deployed, your app will be fully functional! ✅
