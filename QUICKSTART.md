# ShopSphere QUICK START - INDUSTRY EDITION

## ⚡ 60 Second Setup

### Terminal 1: Backend
```bash
cd /home/rayhan/Documents/Shopverse/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
✓ Connected to MongoDB
✓ Database indices created
✓ ShopSphere Backend Started
```

### Terminal 2: Frontend
```bash
cd /home/rayhan/Documents/Shopverse/frontend
npm install
npm run dev
```

**Expected Output**:
```
VITE v5.0.8 ready in 1234 ms
➜ Local: http://localhost:5173
```

### Visit
Open browser: **http://localhost:5173**

---

## 🧪 Quick Testing (2 Minutes)

### Test 1: Register User
1. Click "Register"
2. Fill form:
   - Email: `test@example.com`
   - Password: `password123`
   - First Name: `John`
   - Last Name: `Doe`
3. Submit
4. Should redirect to dashboard

**Expected**: 
- ✅ Toast: "Registration successful!"
- ✅ See dashboard
- ✅ Name shows in navbar

---

### Test 2: Login
1. Click "Logout"
2. Click "Login"
3. Email: `test@example.com`
4. Password: `password123`
5. Submit

**Expected**:
- ✅ Redirects to dashboard
- ✅ Shows user profile
- ✅ JWT token in localStorage

---

### Test 3: Protected Routes
1. Click logout
2. Visit: **http://localhost:5173/dashboard**
3. Should redirect to login

**Expected**:
- ✅ Redirect to login page

---

### Test 4: Rate Limiting (Backend)
```bash
# Try 6 failed logins quickly
for i in {1..6}; do
  curl -X POST http://localhost:8000/api/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email": "test@example.com", "password": "wrongpassword"}'
  echo "Attempt $i"
done
```

**Expected**:
- ✅ First 5 return 401 (Unauthorized)
- ✅ 6th returns 429 (Too Many Requests)

---

### Test 5: Health Check
```bash
curl http://localhost:8000/api/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "service": "ShopSphere API",
  "version": "1.0.0",
  "environment": "development"
}
```

---

### Test 6: Check Logging
```bash
tail -f /home/rayhan/Documents/Shopverse/backend/logs/shopsphere.log
```

**Expected**:
- ✅ Logs appear as you make requests
- ✅ JSON formatted

---

## 📊 API Endpoints Summary

### Authentication

| Method | Endpoint | Public |
|--------|----------|--------|
| POST | `/api/auth/register` | ✅ Yes |
| POST | `/api/auth/login` | ✅ Yes |
| GET | `/api/auth/me` | ❌ No (needs token) |
| POST | `/api/auth/logout` | ❌ No (needs token) |

### System

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | Health check (public) |
| GET | `/api/status` | Status check (public) |
| GET | `/` | API info (public) |

---

## 🔍 Logs & Monitoring

### View Backend Logs
```bash
tail -f logs/shopsphere.log | jq '.'
```

### Parse Specific Events
```bash
# See all registration attempts
grep "User registered" logs/shopsphere.log

# See all login failures
grep "Failed login" logs/shopsphere.log

# See all rate limit violations
grep "Rate limit exceeded" logs/shopsphere.log
```

---

## 🎯 Features to Try

### User Registration
- [x] Valid registration
- [x] Duplicate email error
- [x] Password too short (< 6 chars)
- [x] Invalid email format
- [x] Rate limit (10 per hour)

### User Login
- [x] Valid login
- [x] Wrong password
- [x] Non-existent email
- [x] Rate limit (5 per 5 minutes)
- [x] Token persistence (refresh page)

### Protected Features
- [x] View dashboard (requires login)
- [x] View user profile
- [x] Auto-logout on token expiry
- [x] Redirect when not authenticated

---

## 🔧 Troubleshooting

### Backend won't start?
```bash
# Check Python version
python --version  # Should be 3.9+

# Check dependencies
pip list | grep fastapi

# Try reinstalling
pip install -r requirements.txt --force-reinstall

# Check MongoDB
# Make sure MongoDB is running (local: mongod)
```

### Frontend won't start?
```bash
# Check Node version
node --version  # Should be 18+

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Try different port
npm run dev -- --port 3000
```

### Port already in use?
```bash
# Kill process on port 8000
lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9

# Kill process on port 5173
lsof -i :5173 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

### MongoDB not found?
```bash
# Check if MongoDB is running
sudo systemctl status mongod

# Start MongoDB
sudo systemctl start mongod

# Or use MongoDB Atlas (cloud)
# Update MONGODB_URL in .env
```

---

## 📈 Performance Testing

### Test Login Speed
```bash
time curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'

# Should be < 100ms
```

### Test Database Query
```bash
# Check database indices
mongosh
> use shopsphere
> db.users.getIndexes()

# Should show: email (unique, sparse)
```

---

## 🚀 Next Steps

### To Deploy to Production
1. Review `DEPLOYMENT_GUIDE.md`
2. Choose hosting (Heroku, AWS, Docker, etc.)
3. Set environment variables
4. Deploy backend first
5. Deploy frontend
6. Test endpoints
7. Setup monitoring (Sentry)

### To Proceed to STEP 2
1. Confirm STEP 1 is working
2. Ready for User Profile features
3. Edit profile info
4. Upload profile image
5. Change password
6. Manage addresses

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Main project overview |
| `STEP1_AUTHENTICATION.md` | Technical details |
| `INDUSTRY_STANDARDS.md` | Production features |
| `DEPLOYMENT_GUIDE.md` | How to deploy |
| `IMPLEMENTATION_SUMMARY.md` | What was enhanced |
| `STEP1_ENHANCED_SUMMARY.md` | Before/after comparison |

---

## 🎯 Verification Checklist

Before confirming STEP 1 complete:

- [ ] Backend running on :8000
- [ ] Frontend running on :5173
- [ ] Can register new user
- [ ] Can login with credentials
- [ ] Dashboard shows user info
- [ ] Protected routes redirect to login
- [ ] Rate limiting works (6th login attempt fails)
- [ ] Logs appear in `logs/shopsphere.log`
- [ ] Health check returns 200
- [ ] No errors in console/terminal

---

## ✅ STEP 1 Complete!

**Everything works?** → Ready for STEP 2!

---

## 🆘 Quick Help

**Q: How to reset a user?**
```bash
# Connect to MongoDB and delete user
mongosh
> use shopsphere
> db.users.deleteOne({email: "test@example.com"})
```

**Q: How to see request IDs?**
```bash
curl -i http://localhost:8000/api/health
# Look for: X-Request-ID header

# Or in logs
tail logs/shopsphere.log | grep request_id
```

**Q: How to test error handling?**
```bash
# Invalid email
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "invalid", "password": "pass", "first_name": "J", "last_name": "D"}'

# Missing fields
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'
```

**Q: Performance too slow?**
- Check MongoDB connection
- Check database indices
- Monitor CPU/Memory
- Check network latency

---

## 📞 Support

Need help? Check:
1. Log files: `logs/shopsphere.log`
2. Error codes in response
3. Console warnings
4. Network tab (browser dev tools)
5. This quick start guide

---

**Ready to go! 🚀**

Visit: http://localhost:5173
