# ShopHub E-Commerce Platform - Quick Start Guide

## 📦 What You Get

✅ **FastAPI Backend** - RESTful API with webhook support  
✅ **React Frontend** - Modern e-commerce UI with Tailwind CSS  
✅ **Excel Database** - Simple file-based storage (no installation needed)  
✅ **Bot Integration** - Webhook system for external automation  
✅ **GitHub Ready** - Deploy directly to GitHub Pages + cloud backend  

---

## 🚀 Installation (5 minutes)

### 1️⃣ Clone/Download Files
```bash
git clone https://github.com/yourusername/ecommerce-app.git
cd ecommerce-app
```

### 2️⃣ Backend Setup (Python)
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
python main.py
```
✅ Backend running at: **http://localhost:8000**  
📚 API Docs at: **http://localhost:8000/docs**

### 3️⃣ Frontend Setup (Node.js)
Open a **new terminal**:
```bash
# Create React app (if starting from scratch)
npx create-react-app ecommerce-frontend
cd ecommerce-frontend

# Install dependencies
npm install lucide-react
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p

# Copy App.jsx to src/ and index.html to public/
# (See "File Structure" below)

# Start frontend
npm start
```
✅ Frontend running at: **http://localhost:3000**

### 4️⃣ Seed Initial Data
Open another terminal:
```bash
python seed_data.py
```
This adds 10 sample products.

---

## 📁 File Structure

```
ecommerce-app/
├── main.py                 ← FastAPI backend
├── bot_webhook_example.py  ← Bot webhook receiver
├── seed_data.py           ← Populate sample data
├── requirements.txt       ← Python dependencies
├── package.json          ← Node.js dependencies
├── .gitignore
│
├── Frontend Files (React)
│  ├── App.jsx            ← Copy to: src/App.jsx
│  ├── index.html         ← Copy to: public/index.html
│  └── src/index.css      ← Add Tailwind imports
│
├── data/                 ← Auto-created Excel files
│  ├── products.xlsx
│  ├── orders.xlsx
│  └── webhooks.xlsx
│
└── Documentation
   ├── README.md          ← Full documentation
   ├── API_TESTING.md     ← API testing guide
   └── DEPLOYMENT.md      ← Production deployment
```

### Tailwind CSS Setup (Required)

Update `src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

Update `tailwind.config.js`:
```js
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: { extend: {} },
  plugins: [],
}
```

---

## 🧪 Test the System

### 1. Create a Product
```bash
curl -X POST http://localhost:8000/api/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Product",
    "description": "Test description",
    "price": 29.99,
    "stock": 100
  }'
```

### 2. View Frontend
Go to http://localhost:3000
- Click "Enter Store"
- Fill in login details
- Browse products
- Add to cart
- Checkout

### 3. View Order in Backend
```bash
curl http://localhost:8000/api/orders
```

---

## 🤖 Bot Webhook Integration

### Start Your Bot
```bash
pip install flask requests
python bot_webhook_example.py
```
Bot runs at: **http://localhost:5000**

### Register Webhook
```bash
curl -X POST http://localhost:8000/api/webhooks \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://localhost:5000/webhook",
    "event_type": "order_created",
    "active": true
  }'
```

### Test Webhook
1. Create an order via frontend
2. Check bot logs:
```bash
curl http://localhost:5000/webhook-logs
```

---

## 📤 Deploy to GitHub Pages

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/ecommerce-app.git
git push -u origin main
```

### 2. Deploy Frontend
```bash
# In frontend directory
npm install gh-pages --save-dev

# Update package.json
echo '"homepage": "https://yourusername.github.io/ecommerce-app",' >> package.json
echo '"deploy": "npm run build && gh-pages -d build"' >> package.json

# Deploy
npm run deploy
```

Frontend live at: **https://yourusername.github.io/ecommerce-app**

### 3. Deploy Backend

Choose one option:

#### Option A: Render.com (Recommended)
1. Go to https://render.com
2. Create new Web Service
3. Connect GitHub repository
4. Set:
   - Build: `pip install -r requirements.txt`
   - Run: `uvicorn main:app --host 0.0.0.0 --port 8000`
5. Deploy

#### Option B: Heroku
```bash
heroku create ecommerce-api
git push heroku main
```

#### Option C: DigitalOcean
1. Connect GitHub in DigitalOcean App Platform
2. Auto-deploys on push

### 4. Update Frontend API URL
In `src/App.jsx`, change:
```javascript
const API_URL = 'https://your-backend.onrender.com/api';  // Replace with your backend URL
```

---

## 📊 API Endpoints Summary

### Products
- `GET /api/products` - Get all products
- `POST /api/products` - Create product
- `PUT /api/products/{id}` - Update product
- `DELETE /api/products/{id}` - Delete product

### Orders
- `GET /api/orders` - Get all orders
- `POST /api/orders` - Create order (triggers webhook)
- `PUT /api/orders/{id}` - Update order status
- `DELETE /api/orders/{id}` - Delete order

### Webhooks
- `GET /api/webhooks` - Get all webhooks
- `POST /api/webhooks` - Register webhook
- `PUT /api/webhooks/{id}` - Update webhook
- `DELETE /api/webhooks/{id}` - Delete webhook

### Health
- `GET /api/health` - Health check

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Can't connect to API | Make sure `python main.py` is running |
| CORS errors | CORS is auto-enabled, check backend is running |
| Port 8000 in use | Change port: `python -m uvicorn main:app --port 8001` |
| No products showing | Run `python seed_data.py` |
| Excel file locked | Restart backend server |
| Frontend shows blank | Check browser console for API errors |

---

## 📚 Documentation Files

- **README.md** - Full documentation & features
- **API_TESTING.md** - Testing guide with cURL examples
- **DEPLOYMENT.md** - Production deployment guide

---

## 🎯 Next Steps

1. ✅ Setup backend and frontend
2. ✅ Test with sample data
3. ✅ Connect your bot webhook
4. ✅ Deploy frontend to GitHub Pages
5. ✅ Deploy backend to cloud
6. ✅ Update API URLs
7. ✅ Go live! 🚀

---

## 💡 Pro Tips

**For Development:**
- Use Postman for API testing (import collection)
- Keep backend/frontend logs open
- Test webhooks locally first

**For Production:**
- Migrate Excel to PostgreSQL
- Add authentication/API keys
- Enable HTTPS
- Setup monitoring & logging
- Backup database regularly

**For Bot Integration:**
- Implement exponential backoff for retries
- Log all webhook deliveries
- Add webhook signature verification
- Queue messages if bot is unavailable

---

## ❓ Common Questions

**Q: Can I use this without React?**  
A: Yes! The backend is independent. Build any frontend or consume via API.

**Q: How do I add more products?**  
A: Use API endpoint or edit `seed_data.py` and re-run it.

**Q: Is Excel good for production?**  
A: No, see DEPLOYMENT.md for PostgreSQL migration guide.

**Q: How do I receive webhooks in my bot?**  
A: See `bot_webhook_example.py` for a complete example.

**Q: Can I add authentication?**  
A: Yes, add JWT tokens to main.py - see FastAPI docs.

---

## 📞 Support

- FastAPI Docs: https://fastapi.tiangolo.com
- React Docs: https://react.dev
- Tailwind CSS: https://tailwindcss.com
- Render Docs: https://render.com/docs

---

**Happy coding! 🎉**
