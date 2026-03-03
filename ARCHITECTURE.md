# ShopHub Architecture & Integration Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────┐         ┌──────────────────────────┐ │
│  │  React Frontend      │         │   Bot Dashboard          │ │
│  │  (GitHub Pages)      │         │   (Admin Panel)          │ │
│  │                      │         │                          │ │
│  │  - Product Catalog   │         │  - Webhook Management    │ │
│  │  - Shopping Cart     │         │  - Order Monitoring      │ │
│  │  - Order Management  │         │  - Bot Configuration     │ │
│  │  - User Authentication          │  - Analytics             │ │
│  └────────────┬─────────┘         └──────────────┬───────────┘ │
│               │                                   │              │
└───────────────┼───────────────────────────────────┼──────────────┘
                │                                   │
                │  HTTP/REST                       │
                │                                   │
┌───────────────┼───────────────────────────────────┼──────────────┐
│   API LAYER   │                                   │              │
├───────────────┼───────────────────────────────────┼──────────────┤
│               ▼                                   ▼              │
│        ┌─────────────────────────────────────┐                 │
│        │      FastAPI Server                 │                 │
│        │      (Port 8000)                    │                 │
│        │                                     │                 │
│        │  ┌─────────────────────────────┐   │                 │
│        │  │   Route Handlers            │   │                 │
│        │  │                             │   │                 │
│        │  │  • /api/products            │   │                 │
│        │  │  • /api/orders              │   │                 │
│        │  │  • /api/webhooks            │   │                 │
│        │  │  • /api/health              │   │                 │
│        │  │                             │   │                 │
│        │  └─────────────────────────────┘   │                 │
│        │                                     │                 │
│        │  ┌─────────────────────────────┐   │                 │
│        │  │  Business Logic             │   │                 │
│        │  │                             │   │                 │
│        │  │  • Product Management       │   │                 │
│        │  │  • Order Processing         │   │                 │
│        │  │  • Webhook Triggering       │   │                 │
│        │  │  • Stock Management         │   │                 │
│        │  │  • Pydantic Validation      │   │                 │
│        │  │                             │   │                 │
│        │  └─────────────────────────────┘   │                 │
│        └────────────┬────────────────────────┘                 │
│                     │                                           │
│                     │ Database Queries                         │
│                     │                                           │
└─────────────────────┼───────────────────────────────────────────┘
                      │
┌─────────────────────┼───────────────────────────────────────────┐
│ DATABASE LAYER      │                                           │
├─────────────────────┼───────────────────────────────────────────┤
│                     ▼                                           │
│        ┌──────────────────────────────────┐                    │
│        │   Excel Files (Development)      │                    │
│        │   OR PostgreSQL (Production)     │                    │
│        │                                  │                    │
│        │  ┌──────────────────────────┐   │                    │
│        │  │  products.xlsx           │   │                    │
│        │  │  - id, name, price, etc  │   │                    │
│        │  └──────────────────────────┘   │                    │
│        │                                  │                    │
│        │  ┌──────────────────────────┐   │                    │
│        │  │  orders.xlsx             │   │                    │
│        │  │  - id, customer_*, items │   │                    │
│        │  └──────────────────────────┘   │                    │
│        │                                  │                    │
│        │  ┌──────────────────────────┐   │                    │
│        │  │  webhooks.xlsx           │   │                    │
│        │  │  - id, url, event_type   │   │                    │
│        │  └──────────────────────────┘   │                    │
│        │                                  │                    │
│        └──────────────────────────────────┘                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                      │
┌─────────────────────┼───────────────────────────────────────────┐
│ EXTERNAL SYSTEMS    │                                           │
├─────────────────────┼───────────────────────────────────────────┤
│                     ▼                                           │
│        ┌──────────────────────────────────┐                    │
│        │   Webhook Receiver (Bot)         │                    │
│        │   (Port 5000)                    │                    │
│        │                                  │                    │
│        │  ┌──────────────────────────┐   │                    │
│        │  │  /webhook Endpoint       │   │                    │
│        │  │  Receives events from    │   │                    │
│        │  │  FastAPI when:           │   │                    │
│        │  │  - order_created         │   │                    │
│        │  │  - order_updated         │   │                    │
│        │  │  - order_completed       │   │                    │
│        │  └──────────────────────────┘   │                    │
│        │                                  │                    │
│        │  ┌──────────────────────────┐   │                    │
│        │  │  Bot Logic Processing    │   │                    │
│        │  │  - Send notifications    │   │                    │
│        │  │  - Update inventory      │   │                    │
│        │  │  - Create shipments      │   │                    │
│        │  │  - Analytics             │   │                    │
│        │  └──────────────────────────┘   │                    │
│        │                                  │                    │
│        └──────────────────────────────────┘                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### Order Creation Flow

```
Customer (Frontend)
    │
    ├─ Login with email/phone/name
    │
    ├─ Browse Products
    │   └─ GET /api/products
    │
    ├─ Add to Cart (Local Storage)
    │
    └─ Checkout
       └─ POST /api/orders
           │
           ├─ FastAPI validates order
           │
           ├─ Decrements product stock
           │   └─ UPDATE products.xlsx
           │
           ├─ Creates order record
           │   └─ INSERT into orders.xlsx
           │
           ├─ Triggers webhooks
           │   └─ HTTP POST to registered webhook URLs
           │       └─ Bot receives event
           │           ├─ Processes order
           │           ├─ Updates inventory
           │           ├─ Creates shipping label
           │           └─ Sends notification
           │
           └─ Returns Order ID to Customer
               └─ Frontend shows confirmation
```

### Webhook Event Flow

```
┌────────────────────────┐
│  Order Created/Updated │
└────────────┬───────────┘
             │
             ├─ Event Logged
             │
             └─ trigger_webhooks()
                 │
                 ├─ Query webhooks.xlsx
                 │
                 ├─ For each registered webhook URL:
                 │
                 ├─ HTTP POST to webhook URL
                 │   │
                 │   └─ Payload:
                 │       {
                 │         "id": "order123",
                 │         "customer_name": "John",
                 │         "items": [...],
                 │         "status": "pending",
                 │         "created_at": "2024-01-15T10:30:00"
                 │       }
                 │
                 └─ Bot Webhook Handler
                     │
                     ├─ Receives POST /webhook
                     │
                     ├─ Validates payload
                     │
                     ├─ Processes based on event_type
                     │
                     └─ Responds with {"status": "processed"}
```

## API Integration Patterns

### Pattern 1: Direct REST Integration

```python
# Your bot code
import requests

# Register webhook
webhook_response = requests.post(
    'http://ecommerce-api.com/api/webhooks',
    json={
        'url': 'https://your-bot.com/webhook',
        'event_type': 'order_created',
        'active': True
    }
)

# Now receive webhook notifications
@app.route('/webhook', methods=['POST'])
def handle_webhook():
    order = request.json
    # Process order
    return {'status': 'received'}, 200
```

### Pattern 2: Polling (Alternative)

```python
import time
import requests

def poll_orders():
    """Poll for new orders every 30 seconds"""
    while True:
        orders = requests.get('http://ecommerce-api.com/api/orders').json()
        new_orders = [o for o in orders if o['status'] == 'pending']
        
        for order in new_orders:
            process_order(order)
            update_status(order['id'], 'processing')
        
        time.sleep(30)
```

### Pattern 3: Message Queue

```python
# Using RabbitMQ or Redis for higher reliability
import pika

# Consumer
def on_order_received(ch, method, properties, body):
    order = json.loads(body)
    process_order(order)
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(
    queue='orders',
    on_message_callback=on_order_received
)
```

## Database Schema

### Excel Sheet: products.xlsx

| id | name | description | price | stock | image_url |
|----|------|-------------|-------|-------|-----------|
| abc123 | Headphones | Premium headphones | 199.99 | 45 | https://... |
| def456 | Cable | USB-C cable | 15.99 | 250 | https://... |

### Excel Sheet: orders.xlsx

| id | customer_name | customer_email | customer_phone | items | total_price | status | created_at |
|----|---------------|----------------|----------------|-------|------------|--------|-----------|
| order_001 | John Doe | john@ex.com | 1234567890 | [...] | 59.98 | pending | 2024-01-15T10:30:00 |

`items` column contains JSON:
```json
[
  {"product_id": "abc123", "quantity": 2, "price": 29.99},
  {"product_id": "def456", "quantity": 1, "price": 15.99}
]
```

### Excel Sheet: webhooks.xlsx

| id | url | event_type | active |
|----|-----|-----------|--------|
| wh1 | https://bot.com/webhook | order_created | true |
| wh2 | https://bot.com/webhook | order_updated | true |

## Authentication & Security

### Current Implementation
- No authentication (development only)

### For Production

#### 1. API Key Authentication
```python
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

@app.get("/api/products")
async def get_products(api_key: str = Depends(api_key_header)):
    if api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=403)
    # ...
```

#### 2. JWT Token Authentication
```python
from fastapi_jwt_auth import AuthJWT

@app.post("/api/token")
def login(email: str, password: str):
    # Validate credentials
    token = create_access_token(data={"sub": email})
    return {"access_token": token}

@app.get("/api/orders")
def get_orders(Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    # ...
```

#### 3. Webhook Signature Verification
```python
import hmac
import hashlib

def verify_webhook_signature(payload: bytes, signature: str, secret: str):
    expected = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, expected)
```

## Scaling Architecture

### Phase 1: Development (Current)
- Single FastAPI instance
- Excel database
- Local bot receiver
- Manual testing

### Phase 2: Production Ready
- FastAPI with gunicorn/uvicorn
- PostgreSQL database
- Docker containerization
- CI/CD pipeline
- Basic monitoring

### Phase 3: Enterprise Scale
```
┌─────────────────┐
│  Load Balancer  │  (Nginx/HAProxy)
│  (HTTPS, CORS)  │
└────────┬────────┘
         │
    ┌────┴────┐
    │          │
┌───▼──┐  ┌───▼──┐
│ API  │  │ API  │  (Multiple instances)
│ Pod1 │  │ Pod2 │
└───┬──┘  └───┬──┘
    │         │
    └────┬────┘
         │
    ┌────▼─────────┐
    │ PostgreSQL   │  (Primary DB)
    │ (Replication)│
    └──────────────┘
         │
    ┌────▼─────────────┐
    │ Redis Cache      │  (Session & Cache)
    └──────────────────┘
         │
    ┌────▼──────────────────┐
    │ Message Queue          │  (Async jobs)
    │ (RabbitMQ/Redis)       │
    └────────────────────────┘
         │
    ┌────▼──────────────┐
    │ Bot Worker Pool   │  (Process webhooks)
    │ (Multiple workers)│
    └────────────────────┘
```

## Performance Optimization

### Database Level
```python
# Add indexes for frequently queried fields
# In PostgreSQL:
CREATE INDEX idx_orders_customer_email ON orders(customer_email);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_products_stock ON products(stock);
```

### API Level
```python
# Implement pagination
@app.get("/api/products")
def get_products(skip: int = 0, limit: int = 10):
    # ...
    return products[skip:skip+limit]

# Use caching
from functools import lru_cache

@lru_cache(maxsize=100)
def get_product_by_id(product_id: str):
    # ...
```

### Frontend Level
```javascript
// Lazy load products
const [page, setPage] = useState(1);
const { data: products } = useSWR(`/api/products?page=${page}`, fetcher);

// Cache product list
useEffect(() => {
    const cached = localStorage.getItem('products_cache');
    // ...
}, []);
```

## Monitoring & Observability

### Logging
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info(f"Order created: {order_id}")
logger.error(f"Webhook delivery failed: {webhook_url}")
```

### Metrics
```python
from prometheus_client import Counter, Histogram

order_counter = Counter('orders_created_total', 'Total orders created')
api_latency = Histogram('api_request_duration_seconds', 'API request latency')

@app.post("/api/orders")
def create_order(order: Order):
    order_counter.inc()
    # ...
```

### Health Checks
```bash
# Kubernetes health check
curl http://localhost:8000/api/health

# Response:
{"status": "healthy"}
```

## Disaster Recovery

### Backup Strategy
```bash
# Daily Excel backup
0 2 * * * tar czf /backups/data-$(date +\%Y\%m\%d).tar.gz ./data/

# Database backup
0 3 * * * pg_dump ecommerce | gzip > /backups/db-$(date +\%Y\%m\%d).sql.gz
```

### Recovery Procedure
```bash
# Restore from backup
tar xzf /backups/data-20240115.tar.gz

# Verify integrity
curl http://localhost:8000/api/health

# Check data consistency
python -c "import pandas as pd; pd.read_excel('data/products.xlsx')"
```

## Compliance & Best Practices

- [ ] GDPR compliance (customer data handling)
- [ ] PCI DSS (if processing payments)
- [ ] Data encryption in transit (HTTPS)
- [ ] Data encryption at rest
- [ ] Regular security audits
- [ ] Rate limiting
- [ ] Input validation
- [ ] SQL injection prevention
- [ ] CSRF protection
- [ ] CORS configuration
- [ ] Audit logging
- [ ] Incident response plan

## Testing Strategy

### Unit Tests
```python
def test_create_product():
    product = {"name": "Test", "price": 99.99, "stock": 10}
    response = client.post("/api/products", json=product)
    assert response.status_code == 200
```

### Integration Tests
```python
def test_order_creation_flow():
    # Create product
    product = create_product({"name": "Test", "price": 99.99, "stock": 10})
    
    # Create order
    order = create_order({
        "customer_name": "John",
        "customer_email": "john@example.com",
        "items": [{"product_id": product.id, "quantity": 1, "price": 99.99}],
        "total_price": 99.99
    })
    
    # Verify stock decreased
    updated = get_product(product.id)
    assert updated.stock == 9
```

### Load Testing
```bash
# Using Apache Bench
ab -n 1000 -c 10 http://localhost:8000/api/products

# Using wrk
wrk -t4 -c100 -d30s http://localhost:8000/api/products
```

---

This architecture is designed to scale from development to enterprise, providing flexibility for bot integration and external systems integration.
