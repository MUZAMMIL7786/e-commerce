"""
Bot Webhook Integration Example
This script shows how to receive and process webhooks from the e-commerce API
"""

from flask import Flask, request, jsonify
import requests
import json
from datetime import datetime

app = Flask(__name__)

# Store webhook signatures for debugging
webhook_log = []

# Configuration
ECOMMERCE_API_URL = "http://localhost:8000/api"

class OrderProcessor:
    """Process orders received from webhooks"""
    
    @staticmethod
    def process_order_created(order_data):
        """Handle new order creation"""
        print(f"\n{'='*60}")
        print(f"🛍️  NEW ORDER RECEIVED")
        print(f"{'='*60}")
        print(f"Order ID: {order_data.get('id')}")
        print(f"Customer: {order_data.get('customer_name')}")
        print(f"Email: {order_data.get('customer_email')}")
        print(f"Phone: {order_data.get('customer_phone')}")
        print(f"Total: ${order_data.get('total_price'):.2f}")
        print(f"Items: {len(order_data.get('items', []))}")
        
        # Example: Send confirmation email
        send_order_confirmation(order_data)
        
        # Example: Update inventory in external system
        update_external_inventory(order_data)
        
        # Example: Create shipping label
        create_shipping_label(order_data)
        
        return {
            "status": "processed",
            "order_id": order_data.get('id'),
            "timestamp": datetime.now().isoformat()
        }
    
    @staticmethod
    def process_order_updated(event_data):
        """Handle order status updates"""
        print(f"\n{'='*60}")
        print(f"📦 ORDER STATUS UPDATE")
        print(f"{'='*60}")
        print(f"Order ID: {event_data.get('order_id')}")
        print(f"New Status: {event_data.get('status')}")
        
        # Example: Notify customer of status change
        notify_customer_status(event_data)
        
        return {
            "status": "processed",
            "order_id": event_data.get('order_id'),
            "timestamp": datetime.now().isoformat()
        }

# Webhook handler
@app.route('/webhook', methods=['POST'])
def handle_webhook():
    """Main webhook endpoint"""
    try:
        data = request.get_json()
        event_type = request.headers.get('X-Event-Type', 'unknown')
        
        # Log webhook
        webhook_log.append({
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": data
        })
        
        if event_type == 'order_created':
            result = OrderProcessor.process_order_created(data)
        elif event_type == 'order_updated':
            result = OrderProcessor.process_order_updated(data)
        else:
            result = {"status": "unknown_event"}
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"❌ Error processing webhook: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Helper functions
def send_order_confirmation(order_data):
    """Send confirmation email to customer"""
    print(f"📧 Sending confirmation email to {order_data.get('customer_email')}")
    # Integrate with email service (SendGrid, AWS SES, etc.)

def update_external_inventory(order_data):
    """Update inventory in external system"""
    print(f"🔄 Updating external inventory")
    # Sync with your inventory management system
    
    items = order_data.get('items', [])
    for item in items:
        print(f"   - Product {item.get('product_id')}: -{item.get('quantity')} units")

def create_shipping_label(order_data):
    """Create shipping label for order"""
    print(f"📮 Creating shipping label for order {order_data.get('id')}")
    # Integrate with shipping provider (ShipStation, EasyPost, etc.)

def notify_customer_status(event_data):
    """Notify customer of status change"""
    order_id = event_data.get('order_id')
    status = event_data.get('status')
    print(f"📬 Notifying customer about {status} status")
    # Send SMS or email notification

# Management endpoints
@app.route('/webhook-logs', methods=['GET'])
def get_webhook_logs():
    """Retrieve webhook history"""
    limit = request.args.get('limit', 10, type=int)
    return jsonify(webhook_log[-limit:])

@app.route('/webhook-logs/clear', methods=['DELETE'])
def clear_webhook_logs():
    """Clear webhook logs"""
    global webhook_log
    webhook_log = []
    return jsonify({"message": "Logs cleared"})

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "bot-webhook-receiver",
        "webhooks_processed": len(webhook_log),
        "timestamp": datetime.now().isoformat()
    })

# Admin endpoints for managing webhooks
@app.route('/admin/register-webhook', methods=['POST'])
def register_webhook():
    """Register this bot as a webhook receiver"""
    try:
        webhook_url = request.json.get('webhook_url')
        event_type = request.json.get('event_type', 'order_created')
        
        response = requests.post(
            f"{ECOMMERCE_API_URL}/webhooks",
            json={
                "url": webhook_url,
                "event_type": event_type,
                "active": True
            }
        )
        
        if response.status_code == 200:
            webhook_id = response.json().get('id')
            print(f"✅ Webhook registered with ID: {webhook_id}")
            return jsonify({
                "status": "registered",
                "webhook_id": webhook_id
            }), 200
        else:
            return jsonify({"error": "Failed to register webhook"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/admin/webhooks', methods=['GET'])
def list_webhooks():
    """List all registered webhooks"""
    try:
        response = requests.get(f"{ECOMMERCE_API_URL}/webhooks")
        return jsonify(response.json()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/admin/orders', methods=['GET'])
def list_orders():
    """List all orders from the e-commerce API"""
    try:
        response = requests.get(f"{ECOMMERCE_API_URL}/orders")
        orders = response.json()
        return jsonify({
            "total_orders": len(orders),
            "orders": orders
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║     ShopHub Bot Webhook Receiver & Processor           ║
    ║                                                        ║
    ║  📍 Webhook Endpoint: http://localhost:5000/webhook    ║
    ║  📊 Logs: http://localhost:5000/webhook-logs           ║
    ║  ⚙️  Health: http://localhost:5000/health              ║
    ║  📋 Orders: http://localhost:5000/admin/orders         ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    app.run(debug=True, port=5000)
