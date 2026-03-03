# API Testing & Integration Guide

## Quick Start

### 1. Start Backend Server
```bash
python main.py
```
Server runs at: http://localhost:8000

### 2. Start Frontend (in separate terminal)
```bash
cd frontend  # or your React app directory
npm start
```
Frontend runs at: http://localhost:3000

### 3. Seed Sample Data
```bash
python seed_data.py
```

## API Testing with cURL

### Testing Products API

#### Get all products
```bash
curl -X GET http://localhost:8000/api/products
```

#### Get specific product
```bash
curl -X GET http://localhost:8000/api/products/abc123
```

#### Create a new product
```bash
curl -X POST http://localhost:8000/api/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "High performance laptop",
    "price": 999.99,
    "stock": 25,
    "image_url": "https://example.com/laptop.jpg"
  }'
```

#### Update a product
```bash
curl -X PUT http://localhost:8000/api/products/abc123 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop Pro",
    "description": "Professional laptop",
    "price": 1299.99,
    "stock": 15,
    "image_url": "https://example.com/laptop-pro.jpg"
  }'
```

#### Delete a product
```bash
curl -X DELETE http://localhost:8000/api/products/abc123
```

### Testing Orders API

#### Get all orders
```bash
curl -X GET http://localhost:8000/api/orders
```

#### Get specific order
```bash
curl -X GET http://localhost:8000/api/orders/order123
```

#### Create an order
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_phone": "+1234567890",
    "items": [
      {
        "product_id": "abc123",
        "quantity": 2,
        "price": 29.99
      },
      {
        "product_id": "def456",
        "quantity": 1,
        "price": 49.99
      }
    ],
    "total_price": 109.97
  }'
```

#### Update order status
```bash
curl -X PUT http://localhost:8000/api/orders/order123 \
  -H "Content-Type: application/json" \
  -d '{"status": "processing"}'
```

Valid statuses:
- `pending` - Order received
- `processing` - Order being prepared
- `shipped` - Order shipped
- `completed` - Order delivered
- `cancelled` - Order cancelled

#### Delete an order
```bash
curl -X DELETE http://localhost:8000/api/orders/order123
```

### Testing Webhooks API

#### Register a webhook
```bash
curl -X POST http://localhost:8000/api/webhooks \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-bot.example.com/webhook",
    "event_type": "order_created",
    "active": true
  }'
```

#### Get all webhooks
```bash
curl -X GET http://localhost:8000/api/webhooks
```

#### Update webhook
```bash
curl -X PUT http://localhost:8000/api/webhooks/webhook123 \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-bot.example.com/webhook",
    "event_type": "order_updated",
    "active": true
  }'
```

#### Delete webhook
```bash
curl -X DELETE http://localhost:8000/api/webhooks/webhook123
```

### Health Check
```bash
curl -X GET http://localhost:8000/api/health
```

## Webhook Integration Setup

### Step 1: Start Your Bot Webhook Receiver

```bash
pip install flask requests
python bot_webhook_example.py
```

This runs on http://localhost:5000

### Step 2: Register Webhook with E-Commerce API

```bash
curl -X POST http://localhost:8000/api/webhooks \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://localhost:5000/webhook",
    "event_type": "order_created",
    "active": true
  }'
```

### Step 3: Test Order Creation (triggers webhook)

The webhook receiver will automatically receive the payload when you create an order.

Check webhook logs:
```bash
curl http://localhost:5000/webhook-logs
```

## Complete Workflow Test

### 1. Create Products
```bash
curl -X POST http://localhost:8000/api/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Product",
    "description": "Test description",
    "price": 99.99,
    "stock": 50
  }'
```
Note the returned `product_id`.

### 2. Create Customer and Order
Use the frontend at http://localhost:3000 or:

```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Test Customer",
    "customer_email": "test@example.com",
    "customer_phone": "1234567890",
    "items": [
      {
        "product_id": "YOUR_PRODUCT_ID",
        "quantity": 2,
        "price": 99.99
      }
    ],
    "total_price": 199.98
  }'
```

### 3. Check Webhook Was Triggered
```bash
curl http://localhost:5000/webhook-logs
```

You should see the order creation event logged.

### 4. Update Order Status
```bash
curl -X PUT http://localhost:8000/api/orders/YOUR_ORDER_ID \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

Check webhook logs again to see the update event.

## Postman Collection

Import this collection into Postman:

```json
{
  "info": {
    "name": "ShopHub E-Commerce API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Products",
      "item": [
        {
          "name": "Get All Products",
          "request": {
            "method": "GET",
            "url": "{{base_url}}/api/products"
          }
        },
        {
          "name": "Create Product",
          "request": {
            "method": "POST",
            "url": "{{base_url}}/api/products",
            "body": {
              "mode": "raw",
              "raw": "{\"name\": \"Product\", \"description\": \"Desc\", \"price\": 99.99, \"stock\": 50}"
            }
          }
        }
      ]
    },
    {
      "name": "Orders",
      "item": [
        {
          "name": "Get All Orders",
          "request": {
            "method": "GET",
            "url": "{{base_url}}/api/orders"
          }
        },
        {
          "name": "Create Order",
          "request": {
            "method": "POST",
            "url": "{{base_url}}/api/orders",
            "body": {
              "mode": "raw",
              "raw": "{\"customer_name\": \"John\", \"customer_email\": \"john@example.com\", \"customer_phone\": \"123\", \"items\": [{\"product_id\": \"abc\", \"quantity\": 1, \"price\": 99.99}], \"total_price\": 99.99}"
            }
          }
        }
      ]
    },
    {
      "name": "Webhooks",
      "item": [
        {
          "name": "Get Webhooks",
          "request": {
            "method": "GET",
            "url": "{{base_url}}/api/webhooks"
          }
        },
        {
          "name": "Register Webhook",
          "request": {
            "method": "POST",
            "url": "{{base_url}}/api/webhooks",
            "body": {
              "mode": "raw",
              "raw": "{\"url\": \"http://localhost:5000/webhook\", \"event_type\": \"order_created\", \"active\": true}"
            }
          }
        }
      ]
    }
  ],
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000"
    }
  ]
}
```

## Common Testing Scenarios

### Scenario 1: Complete Purchase Flow
1. Get products: `GET /api/products`
2. Create order: `POST /api/orders`
3. Update order status: `PUT /api/orders/{id}`
4. Check webhook notifications

### Scenario 2: Inventory Management
1. Create product with stock: `POST /api/products`
2. Create order (stock decreases automatically)
3. Create another order to verify stock update
4. Get product to check updated stock

### Scenario 3: Bot Integration
1. Register webhook: `POST /api/webhooks`
2. Start bot: `python bot_webhook_example.py`
3. Create order to trigger webhook
4. Check bot logs for webhook receipt

## Troubleshooting

### Orders not decrementing stock
- Check that product_id in order matches existing product
- Verify product has stock available

### Webhook not triggering
- Ensure bot endpoint is running
- Verify webhook URL is correct and accessible
- Check webhook active status with `GET /api/webhooks`

### CORS errors in frontend
- Ensure FastAPI server is running with CORS enabled
- Check API_URL in App.jsx points to correct server

### Excel file errors
- Ensure `data/` directory exists
- Delete corrupted .xlsx files to regenerate
- Check file permissions

## Performance Tips

1. **Database Optimization**
   - Excel is fine for development/testing
   - For production, migrate to PostgreSQL or MongoDB

2. **API Rate Limiting**
   - Consider adding rate limiting for production
   - Use API keys for webhook authentication

3. **Webhook Reliability**
   - Implement exponential backoff for retries
   - Store webhook payloads for audit trail

4. **Frontend Caching**
   - Implement product caching on client
   - Use React Query or SWR for data fetching

## Next Steps

1. ✅ Test all APIs with cURL
2. ✅ Register webhook endpoints
3. ✅ Process sample orders
4. ✅ Monitor webhook deliveries
5. ✅ Deploy to production
