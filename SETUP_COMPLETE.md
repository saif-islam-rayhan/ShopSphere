# 🚀 Complete ShopSphere Setup Guide

This guide walks you through setting up the entire ShopSphere e-commerce platform from scratch.

## 📋 Prerequisites

Before you start, ensure you have:
- **Node.js** 16+ ([Download](https://nodejs.org/))
- **Python** 3.8+ ([Download](https://www.python.org/))
- **MongoDB** ([Local](https://www.mongodb.com/try/download/community) or [Cloud](https://cloud.mongodb.com))
- **Git** ([Download](https://git-scm.com/))
- **Code Editor** (VS Code recommended)

## 🎯 Step-by-Step Setup

### Phase 1: MongoDB Setup

#### Option A: Local MongoDB
```bash
# Install MongoDB Community Edition
# Follow: https://docs.mongodb.com/manual/installation/

# Start MongoDB service
# macOS/Linux:
mongod

# Windows (if installed as service):
# MongoDB should start automatically
```

#### Option B: MongoDB Atlas (Cloud)
```
1. Go to https://cloud.mongodb.com
2. Create free account
3. Create a cluster
4. Get connection string: mongodb+srv://username:password@cluster.mongodb.net/dbname
```

### Phase 2: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### Configure Backend Environment

```bash
# Create .env file
cp .env.example .env

# Edit .env with your configuration:
MONGODB_URL=mongodb://localhost:27017/shopverse
# OR for MongoDB Atlas:
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/shopverse

JWT_SECRET=your-secret-key-here-min-32-chars
FRONTEND_URL=http://localhost:5173
ENV=development
```

### Start Backend Server

```bash
# From backend directory
uvicorn main:app --reload

# Output:
# Uvicorn running on http://127.0.0.1:8000
# Swagger docs at http://127.0.0.1:8000/docs
```

✅ Backend is now running!

---

### Phase 3: Frontend Setup

```bash
# In a new terminal, navigate to frontend
cd frontend

# Install Node dependencies
npm install

# Install Lucide Icons if needed
npm install lucide-react
```

### Configure Frontend Environment

```bash
# Create .env file
cp .env.example .env

# Edit .env:
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=ShopSphere
```

### Start Frontend Server

```bash
# From frontend directory
npm run dev

# Output:
# VITE v5.0.X  ready in XXX ms
# ➜  Local:   http://localhost:5173/
# ➜  Press q to quit
```

✅ Frontend is now running!

---

## 🧪 Testing the Application

### 1. Open Application
- Go to http://localhost:5173 in your browser

### 2. Test User Registration
```
Email: test@example.com
Name: Test User
Password: Test@1234
```

### 3. Test User Login
```
Email: test@example.com
Password: Test@1234
```

### 4. Test Product Browsing
- Click "Shop" in navigation
- Browse products
- Use filters (category, price, rating)

### 5. Test Shopping Cart
- Add products to cart
- Update quantities
- Remove items
- Clear cart

### 6. Test Checkout
- Proceed to checkout
- Enter shipping address
- Select payment method
- Place order

### 7. Test Order History
- View your orders
- Check order details
- Cancel pending orders

### 8. Test Reviews
- Go to product details
- Add product review
- Rate the product

### 9. Test Admin Functions (Set is_admin: true in DB)
- View all orders
- Update order status
- Manage products
- View statistics

---

## 📊 Admin Setup

To create an admin user:

### Using MongoDB CLI:
```bash
# Connect to MongoDB
mongosh

# Switch to database
use shopverse

# Find a user and set admin flag
db.users.updateOne(
  { email: "admin@example.com" },
  { $set: { is_admin: true } }
)
```

### Or register a user and manually update:
```bash
# Insert directly
db.users.insertOne({
  email: "admin@example.com",
  password_hash: "$2b$12$...",  # Bcrypt hashed password
  name: "Admin User",
  is_admin: true,
  is_verified: true,
  created_at: new Date(),
  updated_at: new Date()
})
```

---

## 📚 API Testing with Swagger

1. Go to http://localhost:8000/docs
2. All endpoints documented with examples
3. Try out endpoints directly from browser

### Common Test Endpoints:

**Register User:**
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "Password123",
    "name": "Test User"
  }'
```

**Login User:**
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "Password123"
  }'
```

**Get Products:**
```bash
curl -X GET "http://localhost:8000/api/products?skip=0&limit=20"
```

**Create Category (Admin):**
```bash
curl -X POST "http://localhost:8000/api/categories" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Electronics",
    "description": "Electronic products"
  }'
```

---

## 🐛 Troubleshooting

### Issue: MongoDB Connection Refused
```
Error: connect ECONNREFUSED 127.0.0.1:27017

Solution:
- Ensure MongoDB is running
- Check MongoDB connection string in .env
- For MongoDB Atlas: whitelist your IP
```

### Issue: Port Already in Use
```
Error: Port 8000/5173 already in use

Solution:
# Kill process using port (example for 8000)
# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: ModuleNotFoundError
```
Error: No module named 'fastapi'

Solution:
- Ensure virtual environment is activated
- Run: pip install -r requirements.txt
```

### Issue: Cannot POST to Backend
```
Error: CORS error or 404

Solution:
- Ensure backend is running on http://localhost:8000
- Check FRONTEND_URL in .env
- Clear browser cache
```

---

## 📦 Project Structure After Setup

```
shopverse/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── database.py
│   │   │   ├── security.py
│   │   │   ├── logger.py
│   │   │   ├── exceptions.py
│   │   │   └── rate_limiter.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   └── product.py
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   └── product.py
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   └── products.py
│   │   └── utils/
│   │       ├── user_service.py
│   │       ├── product_service.py
│   │       ├── order_service.py
│   │       └── deps.py
│   ├── main.py
│   ├── requirements.txt
│   ├── .env
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Products.jsx
│   │   │   ├── Cart.jsx
│   │   │   ├── Checkout.jsx
│   │   │   ├── Orders.jsx
│   │   │   └── Dashboard.jsx
│   │   ├── components/
│   │   ├── store/
│   │   ├── api/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── .env
│   └── .env.example
├── documentation/
│   ├── PROJECT_COMPLETE.md
│   ├── SETUP_GUIDE.md
│   └── API_DOCS.md
└── README.md
```

---

## 🚦 Running Everything (Quick Start)

### Terminal 1 - Backend:
```bash
cd backend
source venv/bin/activate  # or: venv\Scripts\activate on Windows
uvicorn main:app --reload
# Runs on http://localhost:8000
```

### Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
# Runs on http://localhost:5173
```

### Terminal 3 - MongoDB (if using local):
```bash
mongod
# Runs on localhost:27017
```

✅ **Everything is now running!**

---

## 🔄 Database Seeding (Optional)

To populate with sample data:

### Option 1: Manual Insertion via MongoDB CLI
```bash
mongosh

use shopverse

# Insert sample category
db.categories.insertOne({
  name: "Electronics",
  description: "Electronic products",
  image_url: "https://...",
  created_at: new Date()
})

# Insert sample product
db.products.insertOne({
  name: "Laptop Pro",
  slug: "laptop-pro",
  description: "High-performance laptop",
  price: 1299.99,
  stock: 50,
  category_id: ObjectId("..."),
  image_urls: ["https://..."],
  rating: 4.5,
  reviews_count: 23,
  discount_percent: 10,
  is_featured: true,
  sku: "LAP001",
  specifications: { cpu: "Intel i7", ram: "16GB", storage: "512GB SSD" },
  tags: ["laptop", "electronics", "computers"],
  created_at: new Date(),
  updated_at: new Date()
})
```

### Option 2: Create Seeding Script (Backend)
Create `backend/seed.py`:
```python
import asyncio
from app.core.database import connect_to_mongo, close_mongo_connection
from app.models.product import Category, Product
from bson import ObjectId

async def seed_database():
    db = await connect_to_mongo()
    
    # Create categories
    categories = [
        { "name": "Electronics", "description": "Electronics & Gadgets" },
        { "name": "Clothing", "description": "Fashion & Apparel" },
        { "name": "Books", "description": "Books & More" },
    ]
    
    # ... Insert sample data
    
    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(seed_database())
```

Run with: `python seed.py`

---

## 🔐 Security Setup

### 1. Environment Variables
- Never commit `.env` to git
- Use `.env.example` as template
- Use strong secrets (min 32 characters)

### 2. CORS Configuration
- Update `FRONTEND_URL` in backend `.env`
- List only trusted cross-origin URLs

### 3. JWT Configuration
- Change default `JWT_SECRET`
- Set appropriate `ACCESS_TOKEN_EXPIRE_MINUTES`
- Use HTTPS in production

### 4. MongoDB Security
- Set authentication credentials
- Use connection URL with username & password
- Enable network access restrictions (MongoDB Atlas)

---

## 📈 Performance Optimization

### Backend Optimization:
```python
# Enable query caching
# Add database indices
# Use connection pooling
# Compress responses
# Implement pagination
```

### Frontend Optimization:
```javascript
// Code splitting
// Image lazy loading
// CSS minification
// Bundle analysis
// Caching strategies
```

---

## 🎉 Next Steps

1. ✅ Complete setup and test all features
2. ✅ Review code quality and architecture
3. ✅ Create additional unique features
4. ✅ Write integration tests
5. ✅ Deploy to production
6. ✅ Monitor performance and errors
7. ✅ Gather user feedback
8. ✅ Iterate and improve

---

## 📞 Need Help?

1. **Check logs**: Look for error messages in terminal
2. **Review code**: Comments in code explain key concepts
3. **API docs**: http://localhost:8000/docs
4. **Browser console**: Check for frontend errors (F12)
5. **Database**: Verify data in MongoDB

---

## ✨ Success Checklist

- [ ] Backend running without errors
- [ ] Frontend running without errors
- [ ] Can register new user
- [ ] Can login with credentials
- [ ] Can browse products
- [ ] Can add to cart
- [ ] Can complete checkout
- [ ] Can view orders
- [ ] Can submit reviews
- [ ] Admin functions work

🎊 **Congratulations! Your ShopSphere is ready!** 🎊

---

**Last Updated**: 2024
**Version**: 1.0.0
