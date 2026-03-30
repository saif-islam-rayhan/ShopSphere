import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { Trash2, Plus, Minus } from 'lucide-react';
import toast from 'react-hot-toast';
import Loading from '../components/Loading';
import ErrorMessage from '../components/ErrorMessage';

const Cart = () => {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      setLoading(true);
      const res = await axios.get('/api/cart');
      setCart(res.data);
    } catch (err) {
      console.error('Error fetching cart:', err);
      setError('Failed to load cart');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateQuantity = async (productId, newQuantity) => {
    try {
      if (newQuantity <= 0) {
        await handleRemoveItem(productId);
        return;
      }

      const res = await axios.put(`/api/cart/${productId}?quantity=${newQuantity}`);
      setCart(res.data);
      toast.success('Cart updated');
    } catch (err) {
      toast.error('Failed to update cart');
    }
  };

  const handleRemoveItem = async (productId) => {
    try {
      await axios.delete(`/api/cart/${productId}`);
      setCart((prev) => ({
        ...prev,
        items: prev.items.filter((item) => item.product_id !== productId),
      }));
      toast.success('Item removed from cart');
    } catch (err) {
      toast.error('Failed to remove item');
    }
  };

  const handleClearCart = async () => {
    if (window.confirm('Are you sure you want to clear your cart?')) {
      try {
        await axios.delete('/api/cart');
        setCart({ ...cart, items: [] });
        toast.success('Cart cleared');
      } catch (err) {
        toast.error('Failed to clear cart');
      }
    }
  };

  if (loading) return <Loading />;
  if (error) return <ErrorMessage message={error} />;

  if (!cart || cart.items.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="container mx-auto max-w-2xl px-4 text-center">
          <h1 className="text-4xl font-bold mb-4">Shopping Cart</h1>
          <div className="bg-white rounded-lg p-12 shadow">
            <p className="text-xl text-gray-600 mb-6">Your cart is empty</p>
            <Link
              to="/products"
              className="inline-block bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition"
            >
              Continue Shopping
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const totalItems = cart.total_items || 0;
  const totalPrice = (cart.total_price || 0).toFixed(2);
  const tax = (totalPrice * 0.1).toFixed(2);
  const shipping = totalPrice > 100 ? 0 : 10;
  const grandTotal = (parseFloat(totalPrice) + parseFloat(tax) + shipping).toFixed(2);

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="container mx-auto max-w-6xl px-4">
        <h1 className="text-4xl font-bold mb-8">Shopping Cart</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Cart Items */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold">
                  Items ({totalItems})
                </h2>
                {cart.items.length > 0 && (
                  <button
                    onClick={handleClearCart}
                    className="text-red-600 hover:text-red-800 text-sm font-semibold"
                  >
                    Clear Cart
                  </button>
                )}
              </div>

              <div className="space-y-4">
                {cart.items.map((item) => (
                  <CartItem
                    key={item.product_id}
                    item={item}
                    onUpdateQuantity={handleUpdateQuantity}
                    onRemove={handleRemoveItem}
                  />
                ))}
              </div>
            </div>
          </div>

          {/* Order Summary */}
          <div>
            <div className="bg-white rounded-lg shadow p-6 sticky top-4">
              <h2 className="text-2xl font-bold mb-6">Order Summary</h2>

              <div className="space-y-4 mb-6 pb-6 border-b">
                <div className="flex justify-between">
                  <span className="text-gray-600">Subtotal</span>
                  <span className="font-semibold">${totalPrice}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Tax (10%)</span>
                  <span className="font-semibold">${tax}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Shipping</span>
                  <span className="font-semibold">
                    {shipping === 0 ? 'FREE' : `$${shipping.toFixed(2)}`}
                  </span>
                </div>
                {shipping === 0 && (
                  <p className="text-xs text-green-600 bg-green-50 p-2 rounded">
                    ✓ Free shipping on orders over $100
                  </p>
                )}
              </div>

              <div className="text-xl font-bold mb-6">
                <div className="flex justify-between">
                  <span>Total:</span>
                  <span className="text-blue-600">${grandTotal}</span>
                </div>
              </div>

              <Link
                to="/checkout"
                className="block w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition text-center font-semibold mb-3"
              >
                Proceed to Checkout
              </Link>

              <Link
                to="/products"
                className="block w-full bg-gray-200 text-gray-800 py-3 rounded-lg hover:bg-gray-300 transition text-center font-semibold"
              >
                Continue Shopping
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Cart Item Component
const CartItem = ({ item, onUpdateQuantity, onRemove }) => {
  const itemTotal = (item.price * item.quantity).toFixed(2);

  return (
    <div className="flex gap-4 pb-4 border-b last:border-b-0">
      {/* Placeholder for product image */}
      <div className="w-24 h-24 bg-gray-200 rounded-lg flex-shrink-0" />

      <div className="flex-1">
        <h3 className="font-semibold text-lg mb-2 line-clamp-2">
          {item.product_id}
        </h3>
        <p className="text-gray-600 text-sm mb-3">
          ${item.price.toFixed(2)} each
        </p>

        <div className="flex items-center justify-between">
          {/* Quantity Controls */}
          <div className="flex items-center border border-gray-300 rounded-lg">
            <button
              onClick={() => onUpdateQuantity(item.product_id, item.quantity - 1)}
              className="p-2 hover:bg-gray-100"
            >
              <Minus size={16} />
            </button>
            <span className="px-4 py-2">{item.quantity}</span>
            <button
              onClick={() => onUpdateQuantity(item.product_id, item.quantity + 1)}
              className="p-2 hover:bg-gray-100"
            >
              <Plus size={16} />
            </button>
          </div>

          {/* Item Total */}
          <div className="font-bold">
            ${itemTotal}
          </div>

          {/* Remove Button */}
          <button
            onClick={() => onRemove(item.product_id)}
            className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition"
            title="Remove from cart"
          >
            <Trash2 size={20} />
          </button>
        </div>
      </div>
    </div>
  );
};

export default Cart;
