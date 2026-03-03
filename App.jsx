import React, { useState, useEffect } from 'react';
import { ShoppingCart, Plus, Minus, Trash2, CheckCircle, Clock, AlertCircle, LogOut } from 'lucide-react';

export default function EcommerceApp() {
  const [currentPage, setCurrentPage] = useState('shop');
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [cart, setCart] = useState([]);
  const [customer, setCustomer] = useState(null);
  const [loading, setLoading] = useState(false);
  const API_URL = 'http://localhost:8000/api';

  // Initialize
  useEffect(() => {
    fetchProducts();
    const savedCart = localStorage.getItem('cart');
    if (savedCart) setCart(JSON.parse(savedCart));
  }, []);

  const fetchProducts = async () => {
    try {
      const res = await fetch(`${API_URL}/products`);
      setProducts(await res.json());
    } catch (error) {
      console.error('Failed to fetch products:', error);
    }
  };

  const fetchOrders = async (email) => {
    try {
      const res = await fetch(`${API_URL}/orders`);
      const allOrders = await res.json();
      setOrders(allOrders.filter(o => o.customer_email === email));
    } catch (error) {
      console.error('Failed to fetch orders:', error);
    }
  };

  const addToCart = (product) => {
    const existing = cart.find(item => item.id === product.id);
    let newCart;
    if (existing && existing.quantity < product.stock) {
      newCart = cart.map(item =>
        item.id === product.id ? { ...item, quantity: item.quantity + 1 } : item
      );
    } else if (!existing) {
      newCart = [...cart, { ...product, quantity: 1 }];
    } else {
      return;
    }
    setCart(newCart);
    localStorage.setItem('cart', JSON.stringify(newCart));
  };

  const removeFromCart = (productId) => {
    const newCart = cart.filter(item => item.id !== productId);
    setCart(newCart);
    localStorage.setItem('cart', JSON.stringify(newCart));
  };

  const updateQuantity = (productId, quantity) => {
    if (quantity <= 0) {
      removeFromCart(productId);
    } else {
      const newCart = cart.map(item =>
        item.id === productId ? { ...item, quantity } : item
      );
      setCart(newCart);
      localStorage.setItem('cart', JSON.stringify(newCart));
    }
  };

  const checkout = async (e) => {
    e.preventDefault();
    if (!customer || cart.length === 0) return;

    setLoading(true);
    try {
      const total = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
      const res = await fetch(`${API_URL}/orders`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customer_name: customer.name,
          customer_email: customer.email,
          customer_phone: customer.phone,
          items: cart.map(item => ({
            product_id: item.id,
            quantity: item.quantity,
            price: item.price
          })),
          total_price: total
        })
      });

      if (res.ok) {
        const order = await res.json();
        alert(`Order created! ID: ${order.id}`);
        setCart([]);
        localStorage.removeItem('cart');
        await fetchOrders(customer.email);
        setCurrentPage('orders');
      }
    } catch (error) {
      alert('Checkout failed: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const loginCustomer = (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const customerData = {
      name: formData.get('name'),
      email: formData.get('email'),
      phone: formData.get('phone')
    };
    setCustomer(customerData);
    fetchOrders(customerData.email);
    setCurrentPage('shop');
  };

  const cartTotal = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Navigation */}
      <nav className="bg-slate-950/80 backdrop-blur border-b border-slate-700 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShoppingCart className="text-emerald-400" size={32} />
            <span className="text-2xl font-bold bg-gradient-to-r from-emerald-400 to-cyan-400 bg-clip-text text-transparent">ShopHub</span>
          </div>
          
          <div className="flex gap-4">
            {customer ? (
              <>
                <button
                  onClick={() => setCurrentPage('shop')}
                  className={`px-4 py-2 rounded-lg transition ${currentPage === 'shop' ? 'bg-emerald-500 text-white' : 'text-slate-300 hover:bg-slate-700'}`}
                >
                  Shop
                </button>
                <button
                  onClick={() => setCurrentPage('cart')}
                  className={`px-4 py-2 rounded-lg transition flex items-center gap-2 ${currentPage === 'cart' ? 'bg-emerald-500 text-white' : 'text-slate-300 hover:bg-slate-700'}`}
                >
                  <ShoppingCart size={18} />
                  Cart ({cart.length})
                </button>
                <button
                  onClick={() => setCurrentPage('orders')}
                  className={`px-4 py-2 rounded-lg transition ${currentPage === 'orders' ? 'bg-emerald-500 text-white' : 'text-slate-300 hover:bg-slate-700'}`}
                >
                  Orders
                </button>
                <button
                  onClick={() => setCustomer(null)}
                  className="px-4 py-2 rounded-lg bg-slate-700 text-slate-300 hover:bg-slate-600 transition flex items-center gap-2"
                >
                  <LogOut size={18} />
                  Logout
                </button>
              </>
            ) : (
              <span className="text-slate-400 text-sm">Login to shop</span>
            )}
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Login Page */}
        {!customer ? (
          <div className="flex items-center justify-center min-h-[60vh]">
            <div className="w-full max-w-md bg-slate-800 rounded-xl border border-slate-700 p-8">
              <h2 className="text-3xl font-bold text-white mb-6">Welcome to ShopHub</h2>
              <form onSubmit={loginCustomer} className="space-y-4">
                <input
                  type="text"
                  name="name"
                  placeholder="Full Name"
                  required
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-3 text-white placeholder-slate-400 focus:outline-none focus:border-emerald-400"
                />
                <input
                  type="email"
                  name="email"
                  placeholder="Email"
                  required
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-3 text-white placeholder-slate-400 focus:outline-none focus:border-emerald-400"
                />
                <input
                  type="tel"
                  name="phone"
                  placeholder="Phone"
                  required
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-3 text-white placeholder-slate-400 focus:outline-none focus:border-emerald-400"
                />
                <button
                  type="submit"
                  className="w-full bg-gradient-to-r from-emerald-500 to-cyan-500 hover:from-emerald-600 hover:to-cyan-600 text-white font-bold py-3 rounded-lg transition transform hover:scale-105"
                >
                  Enter Store
                </button>
              </form>
            </div>
          </div>
        ) : currentPage === 'shop' ? (
          /* Shop Page */
          <div>
            <h1 className="text-4xl font-bold text-white mb-8">Featured Products</h1>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {products.map(product => (
                <div key={product.id} className="bg-slate-800 rounded-xl overflow-hidden border border-slate-700 hover:border-emerald-400 transition transform hover:scale-105 group">
                  <div className="h-48 bg-gradient-to-br from-slate-700 to-slate-900 flex items-center justify-center relative overflow-hidden">
                    {product.image_url ? (
                      <img src={product.image_url} alt={product.name} className="w-full h-full object-cover" />
                    ) : (
                      <ShoppingCart size={64} className="text-slate-600" />
                    )}
                    <div className="absolute top-3 right-3 bg-emerald-500 text-white px-3 py-1 rounded-full text-sm font-bold">
                      {product.stock} left
                    </div>
                  </div>
                  <div className="p-6">
                    <h3 className="text-xl font-bold text-white mb-2">{product.name}</h3>
                    <p className="text-slate-400 mb-4 text-sm">{product.description}</p>
                    <div className="flex items-center justify-between">
                      <span className="text-2xl font-bold text-emerald-400">${product.price}</span>
                      <button
                        onClick={() => addToCart(product)}
                        disabled={product.stock === 0}
                        className={`px-4 py-2 rounded-lg font-bold transition flex items-center gap-2 ${
                          product.stock === 0
                            ? 'bg-slate-700 text-slate-500 cursor-not-allowed'
                            : 'bg-emerald-500 text-white hover:bg-emerald-600'
                        }`}
                      >
                        <Plus size={18} />
                        Add
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : currentPage === 'cart' ? (
          /* Cart Page */
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <h1 className="text-4xl font-bold text-white mb-8">Shopping Cart</h1>
              {cart.length === 0 ? (
                <div className="bg-slate-800 rounded-xl p-8 text-center border border-slate-700">
                  <ShoppingCart size={48} className="mx-auto text-slate-500 mb-4" />
                  <p className="text-slate-400">Your cart is empty</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {cart.map(item => (
                    <div key={item.id} className="bg-slate-800 rounded-xl p-6 border border-slate-700 flex items-center justify-between">
                      <div className="flex-1">
                        <h3 className="text-lg font-bold text-white">{item.name}</h3>
                        <p className="text-emerald-400">${item.price}</p>
                      </div>
                      <div className="flex items-center gap-3">
                        <button
                          onClick={() => updateQuantity(item.id, item.quantity - 1)}
                          className="bg-slate-700 text-white p-2 rounded hover:bg-slate-600"
                        >
                          <Minus size={18} />
                        </button>
                        <span className="text-white font-bold w-8 text-center">{item.quantity}</span>
                        <button
                          onClick={() => updateQuantity(item.id, item.quantity + 1)}
                          className="bg-slate-700 text-white p-2 rounded hover:bg-slate-600"
                        >
                          <Plus size={18} />
                        </button>
                        <button
                          onClick={() => removeFromCart(item.id)}
                          className="bg-red-500 text-white p-2 rounded hover:bg-red-600 ml-4"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Checkout Sidebar */}
            {cart.length > 0 && (
              <div className="bg-slate-800 rounded-xl p-6 border border-emerald-400 h-fit sticky top-24">
                <h2 className="text-2xl font-bold text-white mb-6">Order Summary</h2>
                <div className="space-y-3 mb-6 pb-6 border-b border-slate-700">
                  {cart.map(item => (
                    <div key={item.id} className="flex justify-between text-slate-300">
                      <span>{item.name} x {item.quantity}</span>
                      <span>${(item.price * item.quantity).toFixed(2)}</span>
                    </div>
                  ))}
                </div>
                <div className="text-2xl font-bold text-emerald-400 mb-6">
                  Total: ${cartTotal.toFixed(2)}
                </div>
                <button
                  onClick={checkout}
                  disabled={loading}
                  className="w-full bg-gradient-to-r from-emerald-500 to-cyan-500 hover:from-emerald-600 hover:to-cyan-600 text-white font-bold py-3 rounded-lg transition transform hover:scale-105 disabled:opacity-50"
                >
                  {loading ? 'Processing...' : 'Checkout'}
                </button>
              </div>
            )}
          </div>
        ) : (
          /* Orders Page */
          <div>
            <h1 className="text-4xl font-bold text-white mb-8">Your Orders</h1>
            {orders.length === 0 ? (
              <div className="bg-slate-800 rounded-xl p-8 text-center border border-slate-700">
                <AlertCircle size={48} className="mx-auto text-slate-500 mb-4" />
                <p className="text-slate-400">No orders yet</p>
              </div>
            ) : (
              <div className="space-y-6">
                {orders.map(order => (
                  <div key={order.id} className="bg-slate-800 rounded-xl p-6 border border-slate-700">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <h3 className="text-xl font-bold text-white">Order #{order.id}</h3>
                        <p className="text-slate-400 text-sm">{order.created_at}</p>
                      </div>
                      <div className={`flex items-center gap-2 px-4 py-2 rounded-full font-bold ${
                        order.status === 'completed' ? 'bg-emerald-900 text-emerald-200' :
                        order.status === 'pending' ? 'bg-yellow-900 text-yellow-200' :
                        'bg-slate-700 text-slate-300'
                      }`}>
                        {order.status === 'completed' ? <CheckCircle size={18} /> : <Clock size={18} />}
                        {order.status.toUpperCase()}
                      </div>
                    </div>
                    <div className="space-y-2 mb-4">
                      {Array.isArray(order.items) && order.items.map((item, idx) => (
                        <div key={idx} className="flex justify-between text-slate-300">
                          <span>Product {item.product_id} x {item.quantity}</span>
                          <span>${(item.price * item.quantity).toFixed(2)}</span>
                        </div>
                      ))}
                    </div>
                    <div className="border-t border-slate-700 pt-4">
                      <div className="flex justify-between items-center">
                        <span className="text-slate-400">Total:</span>
                        <span className="text-2xl font-bold text-emerald-400">${order.total_price.toFixed(2)}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
