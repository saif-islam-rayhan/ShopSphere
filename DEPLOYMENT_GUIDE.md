# ShopSphere - Production Deployment Guide

## 🚀 Quick Deployment Overview

This guide covers deploying ShopSphere to production with industry best practices.

---

## Part 1: Backend Deployment (FastAPI)

### Option A: Deploy to Heroku (Easiest)

#### Step 1: Prepare Backend

```bash
cd backend

# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port $PORT" > Procfile

# Create runtime.txt
echo "python-3.11.7" > runtime.txt

# Create .gitignore
cat > .gitignore << EOF
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
logs/
*.log
.env
*.sqlite
.DS_Store
EOF

# Initialize git
git init
git add .
git commit -m "Initial commit"
```

#### Step 2: Create Heroku App

```bash
# Install heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login
heroku login

# Create app
heroku create shopsphere-api

# Set environment variables
heroku config:set SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
heroku config:set MONGODB_URL="mongodb+srv://user:pass@cluster.mongodb.net/shopsphere"
heroku config:set ENV="production"
heroku config:set FRONTEND_URL="https://shopsphere.netlify.app"

# Deploy
git push heroku main
```

---

### Option B: Deploy to AWS EC2

#### Step 1: Launch EC2 Instance

```bash
# Use Ubuntu 22.04 LTS
# Instance type: t2.micro (free tier eligible)
# Storage: 20GB
# Security Group: Allow ports 22 (SSH), 80 (HTTP), 443 (HTTPS), 8000 (API)
```

#### Step 2: Setup Server

```bash
# SSH into instance
ssh -i "your-key.pem" ubuntu@your-instance.public-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3.11 python3-pip python3-venv nginx supervisor certbot python3-certbot-nginx

# Clone repository
git clone <your-repo-url> shopsphere
cd shopsphere/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net/shopsphere
DATABASE_NAME=shopsphere
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENV=production
FRONTEND_URL=https://yourdomain.com
EOF

# Test application
python -m uvicorn main:app --host 0.0.0.0 --port 8000
# Should see: Uvicorn running on http://0.0.0.0:8000
```

#### Step 3: Setup Supervisor (Process Manager)

```bash
# Create supervisor config
sudo cat > /etc/supervisor/conf.d/shopsphere.conf << EOF
[program:shopsphere]
directory=/home/ubuntu/shopsphere/backend
command=/home/ubuntu/shopsphere/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
autostart=true
autorestart=true
stderr_logfile=/var/log/shopsphere.err.log
stdout_logfile=/var/log/shopsphere.out.log
environment=PATH="/home/ubuntu/shopsphere/backend/venv/bin"
EOF

# Start service
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start shopsphere
```

#### Step 4: Setup Nginx (Reverse Proxy)

```bash
# Create nginx config
sudo cat > /etc/nginx/sites-available/shopsphere << EOF
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support (for future features)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # Cache static files
    location /docs {
        expires 1h;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/shopsphere /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL with Let's Encrypt
sudo certbot --nginx -d yourdomain.com

# Auto-renewal
sudo systemctl enable certbot.timer
```

---

### Option C: Deploy to Docker

#### Step 1: Create Dockerfile

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Step 2: Create Docker Compose

```yaml
# backend/docker-compose.yml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongo:27017
      - DATABASE_NAME=shopsphere
      - SECRET_KEY=${SECRET_KEY}
      - ENV=production
    depends_on:
      - mongo
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  mongo:
    image: mongo:7.0
    volumes:
      - mongo_data:/data/db
    restart: always
    healthcheck:
      test: ["CMD", "mongosh", "--eval", "db.adminCommand('ping')"]
      interval: 10s
      timeout: 5s
      retries: 3

volumes:
  mongo_data:
```

#### Step 3: Deploy to Docker Hub / AWS ECR

```bash
# Build image
docker build -t shopsphere-api .

# Tag image
docker tag shopsphere-api:latest username/shopsphere-api:latest

# Push to Docker Hub
docker login
docker push username/shopsphere-api:latest

# Or push to AWS ECR
aws ecr create-repository --repository-name shopsphere-api
docker tag shopsphere-api:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/shopsphere-api:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/shopsphere-api:latest
```

---

## Part 2: Frontend Deployment (React)

### Option A: Deploy to Netlify (Easiest)

```bash
cd frontend

# Build
npm run build

# Install Netlify CLI
npm install -g netlify-cli

# Login and deploy
netlify login
netlify deploy --prod

# Or connect GitHub repo for auto-deployment
# Site will redeploy on every push to main branch
```

**Environment Variables on Netlify**:
- `VITE_API_URL=https://shopsphere-api.herokuapp.com`

---

### Option B: Deploy to Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Deploy
vercel --prod

# Follow prompts to configure
```

---

### Option C: Deploy to AWS S3 + CloudFront

```bash
cd frontend

# Build
npm run build

# Create S3 bucket
aws s3 mb s3://shopsphere-frontend

# Upload files
aws s3 sync dist/ s3://shopsphere-frontend --delete

# Create CloudFront distribution (via AWS Console)
# Point to S3 bucket
```

---

## Part 3: Database Setup (MongoDB)

### Option A: MongoDB Atlas (Cloud) - Recommended

1. Go to https://www.mongodb.com/cloud/atlas
2. Create account
3. Create cluster (Free tier available)
4. Get connection string
5. Update `.env`:

```
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/shopsphere?retryWrites=true&w=majority
```

### Option B: Self-Hosted MongoDB

```bash
# On server
sudo apt install -y mongodb

# Create admin user
mongosh
> use admin
> db.createUser({user: "admin", pwd: "password", roles: ["root"]})
> exit

# Update MongoDB config for remote access
sudo nano /etc/mongod.conf
# Change: bindIp: 0.0.0.0

sudo systemctl restart mongod

# Connection string:
# mongodb://admin:password@your-server-ip:27017/shopsphere
```

---

## Part 4: Monitoring & Logging

### Setup Error Tracking (Sentry)

#### Backend:

```bash
# Install
pip install sentry-sdk

# Configure in main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://your-sentry-dsn@sentry.io/project-id",
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
    environment="production"
)
```

#### Frontend:

```bash
# Install
npm install @sentry/react

# Configure in main.jsx
import * as Sentry from "@sentry/react";

Sentry.init({
  dsn: "https://your-sentry-dsn@sentry.io/project-id",
  environment: "production",
  tracesSampleRate: 1.0,
});
```

---

### Setup Log Aggregation

**Using Papertrail**:
```bash
# Backend logs automatically sent to Papertrail via syslog
# Configure in /etc/rsyslog.d/

# Or use CloudWatch (AWS):
pip install watchtower

# In logger.py
import watchtower
handler = watchtower.CloudWatchLogHandler()
logger.addHandler(handler)
```

---

## Part 5: Security Hardening

### Backend Security

```bash
# 1. Update dependencies regularly
pip install --upgrade -r requirements.txt

# 2. Scan for vulnerabilities
pip install safety
safety check

# 3. Generate strong SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# 4. Enable HTTPS only
# In main.py add:
from fastapi.middleware.trustedhost import TrustedHostMiddleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["yourdomain.com"])

# 5. Add security headers
from fastapi.middleware.gzip import GZIPMiddleware
app.add_middleware(GZIPMiddleware, minimum_size=1000)
```

### Frontend Security

```javascript
// Add to index.html
<meta http-equiv="Content-Security-Policy" 
      content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'">
```

---

## Part 6: Performance Optimization

### Backend

```python
# Add Redis caching (in future steps)
from aioredis import create_redis_pool

redis = None

@app.on_event("startup")
async def startup():
    global redis
    redis = await create_redis_pool('redis://[::1]')

@app.on_event("shutdown")
async def shutdown():
    redis.close()
    await redis.wait_closed()
```

### Frontend

```bash
# Build with optimizations
npm run build

# Check bundle size
npm install -g source-map-explorer
source-map-explorer 'dist/**/*.js'

# Use lazy loading for routes
const Dashboard = lazy(() => import('./pages/Dashboard'))

# Use React.memo for expensive components
export default memo(Dashboard)
```

---

## Part 7: Backup & Recovery

### MongoDB Backup

```bash
# Create backup
mongodump --uri "mongodb+srv://user:pass@cluster.mongodb.net/shopsphere" \
          --out ~/shopsphere_backup

# Restore from backup
mongorestore --uri "mongodb+srv://user:pass@cluster.mongodb.net/shopsphere" \
             ~/shopsphere_backup/shopsphere

# Schedule daily backups (on server)
# Add to crontab:
0 2 * * * /usr/bin/mongodump --out /backups/mongo-$(date +\%Y\%m\%d)
```

---

## Part 8: Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] No console errors/warnings
- [ ] Environment variables configured
- [ ] Database migrations run
- [ ] API endpoints tested
- [ ] Frontend builds successfully
- [ ] Security headers configured
- [ ] SSL certificates prepared
- [ ] Monitoring configured

### Deployment
- [ ] Backend deployed
- [ ] Frontend deployed
- [ ] Database migrated
- [ ] DNS configured
- [ ] SSL activated
- [ ] Health checks pass

### Post-Deployment
- [ ] Test all features
- [ ] Monitor error rates
- [ ] Check log aggregation
- [ ] Verify backups
- [ ] Update documentation
- [ ] Announce to users

---

## Part 9: Continuous Deployment (GitHub Actions)

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy Backend
        run: |
          git push heroku main
        env:
          HEROKU_API_KEY: ${{ secrets.HEROKU_API_KEY }}
      
      - name: Deploy Frontend
        run: |
          npm install
          npm run build
          netlify deploy --prod
        env:
          NETLIFY_AUTH_TOKEN: ${{ secrets.NETLIFY_AUTH_TOKEN }}
          NETLIFY_SITE_ID: ${{ secrets.NETLIFY_SITE_ID }}
```

---

## Troubleshooting

### Backend won't start
```bash
# Check logs
journalctl -u shopsphere -f

# Verify dependencies
pip install -r requirements.txt

# Test database connection
python -c "from app.core.database import *; import asyncio; asyncio.run(connect_to_mongo())"
```

### Frontend build fails
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check for TypeScript errors
npm run build

# View build output
npm run build --verbose
```

### High latency
- Check database indices
- Enable caching with Redis
- Use CDN for static files
- Monitor slow queries
- Scale database

---

## Cost Estimation

| Component | Provider | Cost/Month |
|-----------|----------|-----------|
| Backend | Heroku | $7 (Hobby) - $25 (Standard) |
| Frontend | Netlify | FREE |
| Database | MongoDB Atlas | FREE - $57 (M10) |
| Domain | GoDaddy | $12 |
| **Total** | | **$19-94** |

---

## Production URLs Example

```
API: https://api.shopsphere.com
Frontend: https://shopsphere.com
Docs: https://api.shopsphere.com/docs
Admin: https://admin.shopsphere.com (future)
```

---

**Deployment Ready!** ✨

Choose your deployment option and follow the steps. For questions, check logs and monitoring.

