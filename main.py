from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
import json
import os
from datetime import datetime
import uuid

app = FastAPI(title="E-Commerce API", version="1.0.0")

# Enable CORS for GitHub Pages and localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database file path
PRODUCTS_DB = "data/products.xlsx"
ORDERS_DB = "data/orders.xlsx"
WEBHOOKS_DB = "data/webhooks.xlsx"

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

# Pydantic Models
class Product(BaseModel):
    id: Optional[str] = None
    name: str
    description: str
    price: float
    stock: int
    image_url: Optional[str] = None

class OrderItem(BaseModel):
    product_id: str
    quantity: int
    price: float

class Order(BaseModel):
    id: Optional[str] = None
    customer_name: str
    customer_email: str
    customer_phone: str
    items: List[OrderItem]
    total_price: float
    status: str = "pending"
    created_at: Optional[str] = None

class Webhook(BaseModel):
    id: Optional[str] = None
    url: str
    event_type: str  # "order_created", "order_updated", "order_completed"
    active: bool = True

# Initialize Excel databases
def init_databases():
    # Products
    if not os.path.exists(PRODUCTS_DB):
        df = pd.DataFrame(columns=["id", "name", "description", "price", "stock", "image_url"])
        df.to_excel(PRODUCTS_DB, index=False)
    
    # Orders
    if not os.path.exists(ORDERS_DB):
        df = pd.DataFrame(columns=["id", "customer_name", "customer_email", "customer_phone", "items", "total_price", "status", "created_at"])
        df.to_excel(ORDERS_DB, index=False)
    
    # Webhooks
    if not os.path.exists(WEBHOOKS_DB):
        df = pd.DataFrame(columns=["id", "url", "event_type", "active"])
        df.to_excel(WEBHOOKS_DB, index=False)

# Helper functions
def trigger_webhooks(event_type: str, data: dict):
    """Trigger all webhooks for a specific event type"""
    try:
        df = pd.read_excel(WEBHOOKS_DB)
        webhooks = df[(df['event_type'] == event_type) & (df['active'] == True)]
        
        for _, webhook in webhooks.iterrows():
            # In production, use requests.post to send webhook
            print(f"Webhook triggered: {webhook['url']} with event {event_type}")
    except:
        pass

# ===================== PRODUCTS ENDPOINTS =====================

@app.get("/api/products", tags=["Products"])
def get_products():
    """Get all products"""
    try:
        df = pd.read_excel(PRODUCTS_DB)
        return df.fillna("").to_dict(orient='records')
    except:
        return []

@app.get("/api/products/{product_id}", tags=["Products"])
def get_product(product_id: str):
    """Get a specific product"""
    df = pd.read_excel(PRODUCTS_DB)
    product = df[df['id'] == product_id]
    if product.empty:
        raise HTTPException(status_code=404, detail="Product not found")
    return product.iloc[0].to_dict()

@app.post("/api/products", tags=["Products"])
def create_product(product: Product):
    """Create a new product (Admin only)"""
    df = pd.read_excel(PRODUCTS_DB)
    
    product_id = str(uuid.uuid4())[:8]
    new_product = {
        "id": product_id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "stock": product.stock,
        "image_url": product.image_url or ""
    }
    
    df = pd.concat([df, pd.DataFrame([new_product])], ignore_index=True)
    df.to_excel(PRODUCTS_DB, index=False)
    
    return {"id": product_id, **new_product}

@app.put("/api/products/{product_id}", tags=["Products"])
def update_product(product_id: str, product: Product):
    """Update a product"""
    df = pd.read_excel(PRODUCTS_DB)
    
    if product_id not in df['id'].values:
        raise HTTPException(status_code=404, detail="Product not found")
    
    df.loc[df['id'] == product_id, 'name'] = product.name
    df.loc[df['id'] == product_id, 'description'] = product.description
    df.loc[df['id'] == product_id, 'price'] = product.price
    df.loc[df['id'] == product_id, 'stock'] = product.stock
    if product.image_url:
        df.loc[df['id'] == product_id, 'image_url'] = product.image_url
    
    df.to_excel(PRODUCTS_DB, index=False)
    return {"message": "Product updated"}

@app.delete("/api/products/{product_id}", tags=["Products"])
def delete_product(product_id: str):
    """Delete a product"""
    df = pd.read_excel(PRODUCTS_DB)
    
    if product_id not in df['id'].values:
        raise HTTPException(status_code=404, detail="Product not found")
    
    df = df[df['id'] != product_id]
    df.to_excel(PRODUCTS_DB, index=False)
    return {"message": "Product deleted"}

# ===================== ORDERS ENDPOINTS =====================

@app.get("/api/orders", tags=["Orders"])
def get_orders():
    """Get all orders"""
    try:
        df = pd.read_excel(ORDERS_DB)
        orders = []
        for _, row in df.iterrows():
            order = row.to_dict()
            # Parse items JSON string back to list
            try:
                order['items'] = json.loads(order['items']) if isinstance(order['items'], str) else order['items']
            except:
                order['items'] = []
            orders.append(order)
        return orders
    except:
        return []

@app.get("/api/orders/{order_id}", tags=["Orders"])
def get_order(order_id: str):
    """Get a specific order"""
    df = pd.read_excel(ORDERS_DB)
    order = df[df['id'] == order_id]
    if order.empty:
        raise HTTPException(status_code=404, detail="Order not found")
    
    result = order.iloc[0].to_dict()
    try:
        result['items'] = json.loads(result['items']) if isinstance(result['items'], str) else result['items']
    except:
        result['items'] = []
    return result

@app.post("/api/orders", tags=["Orders"])
def create_order(order: Order):
    """Create a new order and trigger webhooks"""
    df = pd.read_excel(ORDERS_DB)
    
    order_id = str(uuid.uuid4())[:12]
    created_at = datetime.now().isoformat()
    
    # Update product stock
    products_df = pd.read_excel(PRODUCTS_DB)
    for item in order.items:
        products_df.loc[products_df['id'] == item.product_id, 'stock'] -= item.quantity
    products_df.to_excel(PRODUCTS_DB, index=False)
    
    new_order = {
        "id": order_id,
        "customer_name": order.customer_name,
        "customer_email": order.customer_email,
        "customer_phone": order.customer_phone,
        "items": json.dumps([item.dict() for item in order.items]),
        "total_price": order.total_price,
        "status": "pending",
        "created_at": created_at
    }
    
    df = pd.concat([df, pd.DataFrame([new_order])], ignore_index=True)
    df.to_excel(ORDERS_DB, index=False)
    
    # Trigger webhook
    trigger_webhooks("order_created", new_order)
    
    return {"id": order_id, **{k: v for k, v in new_order.items() if k != 'items'}, "items": json.loads(new_order['items'])}

@app.put("/api/orders/{order_id}", tags=["Orders"])
def update_order_status(order_id: str, status: str = Body(..., embed=True)):
    """Update order status and trigger webhooks"""
    df = pd.read_excel(ORDERS_DB)
    
    if order_id not in df['id'].values:
        raise HTTPException(status_code=404, detail="Order not found")
    
    df.loc[df['id'] == order_id, 'status'] = status
    df.to_excel(ORDERS_DB, index=False)
    
    # Trigger webhook
    trigger_webhooks("order_updated", {"order_id": order_id, "status": status})
    
    return {"message": "Order status updated"}

@app.delete("/api/orders/{order_id}", tags=["Orders"])
def delete_order(order_id: str):
    """Delete an order"""
    df = pd.read_excel(ORDERS_DB)
    
    if order_id not in df['id'].values:
        raise HTTPException(status_code=404, detail="Order not found")
    
    df = df[df['id'] != order_id]
    df.to_excel(ORDERS_DB, index=False)
    return {"message": "Order deleted"}

# ===================== WEBHOOKS ENDPOINTS =====================

@app.get("/api/webhooks", tags=["Webhooks"])
def get_webhooks():
    """Get all webhooks"""
    try:
        df = pd.read_excel(WEBHOOKS_DB)
        return df.fillna("").to_dict(orient='records')
    except:
        return []

@app.post("/api/webhooks", tags=["Webhooks"])
def register_webhook(webhook: Webhook):
    """Register a new webhook"""
    df = pd.read_excel(WEBHOOKS_DB)
    
    webhook_id = str(uuid.uuid4())[:8]
    new_webhook = {
        "id": webhook_id,
        "url": webhook.url,
        "event_type": webhook.event_type,
        "active": webhook.active
    }
    
    df = pd.concat([df, pd.DataFrame([new_webhook])], ignore_index=True)
    df.to_excel(WEBHOOKS_DB, index=False)
    
    return {"id": webhook_id, **new_webhook}

@app.put("/api/webhooks/{webhook_id}", tags=["Webhooks"])
def update_webhook(webhook_id: str, webhook: Webhook):
    """Update a webhook"""
    df = pd.read_excel(WEBHOOKS_DB)
    
    if webhook_id not in df['id'].values:
        raise HTTPException(status_code=404, detail="Webhook not found")
    
    df.loc[df['id'] == webhook_id, 'url'] = webhook.url
    df.loc[df['id'] == webhook_id, 'event_type'] = webhook.event_type
    df.loc[df['id'] == webhook_id, 'active'] = webhook.active
    
    df.to_excel(WEBHOOKS_DB, index=False)
    return {"message": "Webhook updated"}

@app.delete("/api/webhooks/{webhook_id}", tags=["Webhooks"])
def delete_webhook(webhook_id: str):
    """Delete a webhook"""
    df = pd.read_excel(WEBHOOKS_DB)
    
    if webhook_id not in df['id'].values:
        raise HTTPException(status_code=404, detail="Webhook not found")
    
    df = df[df['id'] != webhook_id]
    df.to_excel(WEBHOOKS_DB, index=False)
    return {"message": "Webhook deleted"}

# ===================== HEALTH CHECK =====================

@app.get("/api/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.on_event("startup")
def startup():
    """Initialize databases on startup"""
    init_databases()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
