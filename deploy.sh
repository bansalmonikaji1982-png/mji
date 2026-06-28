#!/bin/bash
set -e

echo "🚀 Nive AI Deployment Script"
echo "=============================="

# Check Git
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo "❌ Not a git repository"
    exit 1
fi

# Stage all changes
echo "📦 Staging changes..."
git add -A
git commit -m "Deploy: Updated backend and frontend" || echo "No changes to commit"

# Push to GitHub
echo "📤 Pushing to GitHub..."
git push origin main || echo "⚠️  Push failed - check your GitHub connection"

echo ""
echo "✅ Push complete!"
echo ""
echo "Next: Go to https://render.com/dashboard and add RENDER_DEPLOY_HOOK secret"
echo "Or use Docker locally: docker-compose up"
