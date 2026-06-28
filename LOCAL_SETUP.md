# Local Setup Guide - Nive AI

Your app has been successfully disconnected from emergent's server. Follow these steps to run it completely locally on your laptop.

## Prerequisites

Ensure you have installed:
- **Node.js** 16+ and **Yarn** 1.22.x
- **Python** 3.9+
- **MongoDB** 5.0+ (community edition)
- **Git**

## Step 1: MongoDB Setup

### Option A: Docker (Recommended - Easiest)
```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### Option B: Local Installation
- **macOS**: `brew install mongodb-community`
- **Ubuntu/Debian**: Follow [MongoDB installation guide](https://docs.mongodb.com/manual/tutorial/install-mongodb-on-ubuntu/)
- **Windows**: Download from [MongoDB Community](https://www.mongodb.com/try/download/community)

**Verify MongoDB is running:**
```bash
mongosh --eval "db.adminCommand('ping')"
# Should return: { ok: 1 }
```

## Step 2: Backend Setup

```bash
cd /path/to/app/backend

# Create Python virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 3: Configure Backend Environment

The `backend/.env` file is already configured for localhost:
```
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
```

**Optional: Rotate Sensitive Keys** (Recommended for production)
- Update `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` with your own credentials
- Replace `EMERGENT_LLM_KEY` with your preferred LLM provider key
- Update `HF_API_URL` if needed

## Step 4: Start Backend Server

```bash
cd backend
source venv/bin/activate  # If not already activated
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

The backend will start at: **http://localhost:8000**

**Health check:**
```bash
curl http://localhost:8000/api/health
```

## Step 5: Frontend Setup

```bash
cd /path/to/app/frontend

# Install dependencies
yarn install

# The .env is already configured for localhost:
# REACT_APP_BACKEND_URL=http://localhost:8000
```

## Step 6: Start Frontend Development Server

```bash
cd frontend
yarn start
```

The frontend will start at: **http://localhost:3000** and automatically open in your browser.

## Troubleshooting

### Port Already in Use
If port 8000 or 3000 is already in use:

```bash
# Backend on different port
uvicorn server:app --reload --host 0.0.0.0 --port 9000

# Update frontend .env:
# REACT_APP_BACKEND_URL=http://localhost:9000

# Frontend on different port
PORT=4000 yarn start
```

### MongoDB Connection Issues
```bash
# Check if MongoDB is running
ps aux | grep mongod

# Verify connection
mongosh --eval "db.adminCommand('ping')"

# Check MongoDB logs
cat /var/log/mongodb/mongod.log  # macOS/Linux
```

### Dependencies Installation Fails
```bash
# Clear caches and retry
rm -rf node_modules yarn.lock
yarn cache clean
yarn install

# For Python
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### API Not Responding
1. Verify backend is running: `curl http://localhost:8000/api/health`
2. Check browser console for CORS errors
3. Verify `REACT_APP_BACKEND_URL` in `frontend/.env` matches your backend URL
4. Restart both backend and frontend

## Development Workflow

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2: Frontend
```bash
cd frontend
yarn start
```

### Terminal 3: MongoDB (if not using Docker)
```bash
mongod
```

## Database Initialization

The backend automatically creates indexes on startup. To reset the database:

```bash
mongosh
> db.dropDatabase()
> exit
```

Then restart the backend to recreate indexes.

## Building for Production

### Frontend Build
```bash
cd frontend
yarn build
# Output: build/ directory (publish to Netlify or static host)
```

### Deploy Frontend to Netlify
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
cd frontend
netlify init  # First time only
yarn deploy   # Runs: npx netlify deploy --dir=build --prod
```

### Backend Deployment
Deploy using:
- **Railway**: `railway init` + `railway up`
- **Render**: Create new Web Service → connect Git repo
- **Fly.io**: `flyctl launch`
- **AWS**: Deploy to EC2, ECS, or Lambda with serverless framework

## Security Notes

⚠️ **Before deploying to production:**

1. **Rotate all credentials** in `backend/.env`
   - Generate new MongoDB connection string
   - Use production Razorpay keys
   - Use production LLM API keys
   
2. **Remove `.env` from git**
   ```bash
   echo "backend/.env" >> .gitignore
   echo "frontend/.env" >> .gitignore
   git rm --cached backend/.env frontend/.env
   ```

3. **Update CORS settings**
   ```python
   # In backend/server.py, replace:
   CORS_ORIGINS="*"
   # With:
   CORS_ORIGINS=["https://yourdomain.com"]
   ```

4. **Enable HTTPS** in production
   - Use Let's Encrypt (free SSL certificates)
   - Set `Strict-Transport-Security` headers

## Next Steps

1. ✅ Complete local setup above
2. 🔧 Test all features locally
3. 🚀 Deploy frontend to Netlify
4. 🌐 Deploy backend to a hosting service
5. 📡 Update frontend `.env` to point to production backend URL

## Support

For issues:
1. Check logs in each terminal
2. Verify all ports are accessible: `lsof -i :8000` (macOS/Linux)
3. Check MongoDB is running: `mongosh`
4. Clear browser cache: `Ctrl+Shift+Delete` (or `Cmd+Shift+Delete` on Mac)

---

**You're now completely disconnected from emergent's server!** 🎉
