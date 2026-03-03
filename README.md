# ShopHub E-Commerce Platform

A full-stack e-commerce solution with FastAPI backend, React frontend, Excel database, and webhook support for bot integration.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    React Frontend (localhost:3000)           │
│                   - Product Browsing                         │
│                   - Shopping Cart                            │
│                   - Order Management                         │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│              FastAPI Backend (localhost:8000)                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ REST API Endpoints                                     │  │
│  │ - /api/products (CRUD)                                 │  │
│  │ - /api/orders (CRUD)                                   │  │
│  │ - /api/webhooks (Register & Manage)                    │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│           Excel Databases (data/ folder)                    │
│  - products.xlsx                                             │
│  - orders.xlsx                                               │
│  - webhooks.xlsx                                             │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│        External Bot/Systems (Webhook Integration)            │
│  - Order Created Events                                      │
│  - Order Status Updates                                      │
│  - Custom Processing                                         │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
ecommerce-app/
├── main.py                    # FastAPI backend
├── App.jsx                    # React frontend component
├── requirements.txt           # Python dependencies
├── package.json              # Node.js dependencies
├── public/
│   └── index.html            # HTML entry point
├── src/
│   ├── index.js              # React entry point
│   └── App.jsx               # (or copy App.jsx here)
├── data/                      # Excel databases (auto-created)
│   ├── products.xlsx
│   ├── orders.xlsx
│   └── webhooks.xlsx
├── venv/                      # Python virtual environment
└── README.md                  # This file
```

## Installation & Setup

### Option 1: Local Development

#### Backend Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run FastAPI server:
```bash
python main.py
```
Server will be available at: http://localhost:8000

#### Frontend Setup

1. Create React app:
```bash
npx create-react-app ecommerce-frontend
cd ecommerce-frontend
```

2. Install dependencies:
```bash
npm install lucide-react
```

3. Replace `src/App.jsx` with the provided `App.jsx` file

4. Add Tailwind CSS:
```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

5. Update `tailwind.config.js`:
```js
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: { extend: {} },
  plugins: [],
}
```

6. Update `src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

7. Start development server:
```bash
npm start
```
Frontend will be available at: http://localhost:3000

### Option 2: Docker Deployment

#### Backend Docker (Dockerfile)
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t ecommerce-backend .
docker run -p 8000:8000 -v $(pwd)/data:/app/data ecommerce-backend
```

### Option 3: GitHub Pages + External Backend

1. Deploy backend to cloud service (Heroku, Render, AWS, etc.)
2. Update `API_URL` in `App.jsx` to point to your backend
3. Deploy frontend to GitHub Pages using:
```bash
npm install gh-pages --save-dev
```

Update `package.json`:
```json
{
  "homepage": "https://yourusername.github.io/ecommerce-app",
  "scripts": {
    "deploy": "npm run build && gh-pages -d build"
  }
}
```

Deploy:
```bash
npm run deploy
```

## API Documentation

### Products Endpoints

#### Get All Products
```
GET /api/products
```
Response:
```json
[
  {
    "id": "abc123",
    "name": "Product Name",
    "description": "Product description",
    "price": 29.99,
    "stock": 50,
    "image_url": "https://example.com/image.jpg"
  }
]
```

#### Get Single Product
```
GET /api/products/{product_id}
```

#### Create Product
```
POST /api/products
Content-Type: application/json

{
  "name": "New Product",
  "description": "Description here",
  "price": 19.99,
  "stock": 100,
  "image_url": "https://example.com/image.jpg"
}
```

#### Update Product
```
PUT /api/products/{product_id}
Content-Type: application/json

{
  "name": "Updated Product",
  "description": "Updated description",
  "price": 24.99,
  "stock": 75,
  "image_url": "https://example.com/image.jpg"
}
```

#### Delete Product
```
DELETE /api/products/{product_id}
```

### Orders Endpoints

#### Get All Orders
```
GET /api/orders
```

#### Get Single Order
```
GET /api/orders/{order_id}
```

#### Create Order
```
POST /api/orders
Content-Type: application/json

{
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_phone": "+1234567890",
  "items": [
    {
      "product_id": "abc123",
      "quantity": 2,
      "price": 29.99
    }
  ],
  "total_price": 59.98
}
```

**Webhook Triggered**: `order_created` event sent to all registered webhooks

#### Update Order Status
```
PUT /api/orders/{order_id}
Content-Type: application/json

{
  "status": "completed"
}
```

Valid statuses: `pending`, `processing`, `shipped`, `completed`, `cancelled`

**Webhook Triggered**: `order_updated` event sent

#### Delete Order
```
DELETE /api/orders/{order_id}
```

### Webhooks Endpoints

#### Get All Webhooks
```
GET /api/webhooks
```

#### Register Webhook
```
POST /api/webhooks
Content-Type: application/json

{
  "url": "https://your-bot.example.com/webhook",
  "event_type": "order_created",
  "active": true
}
```

Supported event types:
- `order_created`: Triggered when new order is placed
- `order_updated`: Triggered when order status changes
- `order_completed`: Triggered when order is completed

#### Update Webhook
```
PUT /api/webhooks/{webhook_id}
Content-Type: application/json

{
  "url": "https://your-bot.example.com/webhook",
  "event_type": "order_updated",
  "active": true
}
```

#### Delete Webhook
```
DELETE /api/webhooks/{webhook_id}
```

### Health Check
```
GET /api/health
```

## Webhook Integration for Bots

### Registering Your Bot Webhook

1. Your bot must expose an HTTP endpoint (e.g., `/webhook`)
2. Register with the API:
```bash
curl -X POST http://localhost:8000/api/webhooks \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-bot.example.com/webhook",
    "event_type": "order_created",
    "active": true
  }'
```

### Webhook Payload Format

When an event is triggered, your endpoint receives:

**Order Created Event:**
```json
{
  "id": "abc123def456",
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_phone": "+1234567890",
  "items": [
    {
      "product_id": "prod123",
      "quantity": 2,
      "price": 29.99
    }
  ],
  "total_price": 59.98,
  "status": "pending",
  "created_at": "2024-01-15T10:30:00"
}
```

**Order Updated Event:**
```json
{
  "order_id": "abc123def456",
  "status": "completed"
}
```

### Bot Implementation Example (Python)

```python
from flask import Flask, request

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    data = request.json
    event_type = request.headers.get('X-Event-Type')
    
    if event_type == 'order_created':
        # Process new order
        order_id = data['id']
        customer_email = data['customer_email']
        total_price = data['total_price']
        
        print(f"New order: {order_id} from {customer_email} for ${total_price}")
        # Your bot logic here
        
    elif event_type == 'order_updated':
        order_id = data['order_id']
        status = data['status']
        print(f"Order {order_id} status: {status}")
        # Your bot logic here
    
    return {'status': 'received'}, 200

if __name__ == '__main__':
    app.run(port=5000)
```

## Environment Variables (Optional)

Create `.env` file:
```
API_URL=http://localhost:8000/api
DATABASE_PATH=data/
```

## Sample Data Import

To populate initial products, create a `seed_data.py` script:

```python
import requests
import json

API_URL = "http://localhost:8000/api"

products = [
    {
        "name": "Wireless Headphones",
        "description": "Premium sound quality with noise cancellation",
        "price": 199.99,
        "stock": 50,
        "image_url": "https://via.placeholder.com/300"
    },
    {
        "name": "USB-C Cable",
        "description": "Fast charging cable, 2-year warranty",
        "price": 15.99,
        "stock": 200,
        "image_url": "https://via.placeholder.com/300"
    },
    {
        "name": "Phone Case",
        "description": "Durable protection with style",
        "price": 24.99,
        "stock": 150,
        "image_url": "https://via.placeholder.com/300"
    }
]

for product in products:
    response = requests.post(f"{API_URL}/products", json=product)
    print(f"Created: {response.json()}")
```

Run with:
```bash
python seed_data.py
```

## Troubleshooting

### CORS Issues
If frontend can't reach backend, ensure CORS is enabled in `main.py` (already configured)

### Excel File Locked
Stop the backend and try again. Excel files auto-create on first run.

### Port Already in Use
```bash
# Change port in main.py or use:
python -m uvicorn main:app --port 8001
```

### Database Not Found
Databases auto-create on first server startup. Check `data/` folder exists.

## Features

✅ Product Catalog with CRUD operations  
✅ Shopping Cart Management  
✅ Order Processing  
✅ Order Status Tracking  
✅ Webhook Integration  
✅ Customer Authentication  
✅ Excel-based Database  
✅ CORS Enabled for Frontend  
✅ RESTful API Design  
✅ Stock Management  

## Future Enhancements

- [ ] Payment Gateway Integration (Stripe, PayPal)
- [ ] User Authentication (JWT)
- [ ] Product Reviews & Ratings
- [ ] Inventory Alerts
- [ ] Email Notifications
- [ ] Admin Dashboard
- [ ] Advanced Reporting
- [ ] Multi-currency Support
- [ ] Search & Filtering
- [ ] Wishlist Feature

## Support

For webhook integration with your bot:
1. All webhook URLs are triggered asynchronously
2. Implement exponential backoff for retries
3. Store webhook responses for debugging
4. Use event_type header to identify event

## License

MIT License - Feel free to use for commercial projects

## Contact

For API documentation: Visit http://localhost:8000/docs (Swagger UI)
