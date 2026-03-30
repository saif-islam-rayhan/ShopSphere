import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { ChevronRight } from 'lucide-react';
import toast from 'react-hot-toast';
import Loading from '../components/Loading';

const Checkout = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [formData, setFormData] = useState({
    shippingAddress: {
      street: '',
      city: '',
      state: '',
      postal_code: '',
      country: '',
      phone: '',
    },
    paymentMethod: 'card',
    notes: '',
  });

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      setLoading(true);
      const res = await axios.get('/api/cart');
      setCart(res.data);

      if (!res.data.items || res.data.items.length === 0) {
        navigate('/cart');
      }
    } catch (err) {
      console.error('Error fetching cart:', err);
      toast.error('Failed to load cart');
      navigate('/cart');
    } finally {
      setLoading(false);
    }
  };

  const handleAddressChange = (field, value) => {
    setFormData((prev) => ({
      ...prev,
      shippingAddress: {
        ...prev.shippingAddress,
        [field]: value,
      },
    }));
  };

  const handlePaymentMethodChange = (value) => {
    setFormData((prev) => ({
      ...prev,
      paymentMethod: value,
    }));
  };

  const handleNotesChange = (value) => {
    setFormData((prev) => ({
      ...prev,
      notes: value,
    }));
  };

  const isAddressValid = () => {
    const { street, city, state, postal_code, country, phone } = formData.shippingAddress;
    return street && city && state && postal_code && country && phone;
  };

  const handlePlaceOrder = async () => {
    if (!isAddressValid()) {
      toast.error('Please fill in all address fields');
      return;
    }

    try {
      setSubmitting(true);

      // Prepare order data
      const orderData = {
        items: cart.items.map((item) => ({
          product_id: item.product_id,
          quantity: item.quantity,
        })),
        total_amount: cart.total_price,
        shipping_address: formData.shippingAddress,
        payment_method: formData.paymentMethod,
        notes: formData.notes,
      };

      // Create order
      const res = await axios.post('/api/orders', orderData);

      toast.success('Order placed successfully!');
      navigate(`/order/${res.data._id}`);
    } catch (err) {
      console.error('Error placing order:', err);
      toast.error(err.response?.data?.detail || 'Failed to place order');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <Loading />;

  if (!cart || cart.items.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="container mx-auto max-w-2xl px-4 text-center">
          <p className="text-xl text-gray-600">Your cart is empty</p>
        </div>
      </div>
    );
  }

  const totalPrice = (cart.total_price || 0).toFixed(2);
  const tax = (totalPrice * 0.1).toFixed(2);
  const shipping = totalPrice > 100 ? 0 : 10;
  const grandTotal = (parseFloat(totalPrice) + parseFloat(tax) + shipping).toFixed(2);

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="container mx-auto max-w-6xl px-4">
        <h1 className="text-4xl font-bold mb-8">Checkout</h1>

        {/* Step Indicator */}
        <div className="mb-12 flex items-center justify-between">
          {[
            { num: 1, label: 'Shipping' },
            { num: 2, label: 'Payment' },
            { num: 3, label: 'Review' },
          ].map((s, idx) => (
            <div key={s.num} className="flex items-center">
              <button
                onClick={() => setStep(s.num)}
                className={`w-10 h-10 rounded-full flex items-center justify-center font-bold transition ${
                  step >= s.num
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-200 text-gray-600'
                }`}
              >
                {s.num}
              </button>
              <span className={`ml-2 font-semibold ${step >= s.num ? 'text-blue-600' : 'text-gray-600'}`}>
                {s.label}
              </span>
              {idx < 2 && (
                <ChevronRight className="ml-4 text-gray-400" />
              )}
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Form Section */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow p-8">
              {/* Step 1: Shipping Address */}
              {step === 1 && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Shipping Address</h2>
                  <div className="space-y-4">
                    <input
                      type="text"
                      placeholder="Street Address"
                      value={formData.shippingAddress.street}
                      onChange={(e) => handleAddressChange('street', e.target.value)}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                    />
                    <div className="grid grid-cols-2 gap-4">
                      <input
                        type="text"
                        placeholder="City"
                        value={formData.shippingAddress.city}
                        onChange={(e) => handleAddressChange('city', e.target.value)}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                      />
                      <input
                        type="text"
                        placeholder="State"
                        value={formData.shippingAddress.state}
                        onChange={(e) => handleAddressChange('state', e.target.value)}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <input
                        type="text"
                        placeholder="Postal Code"
                        value={formData.shippingAddress.postal_code}
                        onChange={(e) => handleAddressChange('postal_code', e.target.value)}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                      />
                      <input
                        type="text"
                        placeholder="Country"
                        value={formData.shippingAddress.country}
                        onChange={(e) => handleAddressChange('country', e.target.value)}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                      />
                    </div>
                    <input
                      type="tel"
                      placeholder="Phone Number"
                      value={formData.shippingAddress.phone}
                      onChange={(e) => handleAddressChange('phone', e.target.value)}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                    />
                  </div>

                  <button
                    onClick={() => setStep(2)}
                    disabled={!isAddressValid()}
                    className="mt-8 w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50 font-semibold"
                  >
                    Continue to Payment
                  </button>
                </div>
              )}

              {/* Step 2: Payment Method */}
              {step === 2 && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Payment Method</h2>
                  <div className="space-y-4 mb-8">
                    {['card', 'paypal', 'bank_transfer'].map((method) => (
                      <label key={method} className="flex items-center p-4 border-2 rounded-lg cursor-pointer transition"
                        style={{
                          borderColor: formData.paymentMethod === method ? '#2563eb' : '#e5e7eb',
                          backgroundColor: formData.paymentMethod === method ? '#f0f9ff' : '#fff'
                        }}
                      >
                        <input
                          type="radio"
                          name="paymentMethod"
                          value={method}
                          checked={formData.paymentMethod === method}
                          onChange={(e) => handlePaymentMethodChange(e.target.value)}
                          className="w-4 h-4"
                        />
                        <span className="ml-3 font-semibold capitalize">
                          {method.replace('_', ' ')}
                        </span>
                      </label>
                    ))}
                  </div>

                  {formData.paymentMethod === 'card' && (
                    <div className="bg-blue-50 p-4 rounded-lg mb-8">
                      <p className="text-sm text-gray-600 mb-3">Card Payment Demo</p>
                      <div className="space-y-3">
                        <input
                          type="text"
                          placeholder="Card Number (16 digits)"
                          maxLength="16"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg"
                        />
                        <div className="grid grid-cols-2 gap-3">
                          <input
                            type="text"
                            placeholder="MM/YY"
                            className="w-full px-4 py-2 border border-gray-300 rounded-lg"
                          />
                          <input
                            type="text"
                            placeholder="CVC"
                            className="w-full px-4 py-2 border border-gray-300 rounded-lg"
                          />
                        </div>
                      </div>
                    </div>
                  )}

                  <div>
                    <label className="block text-sm font-semibold mb-2">Special Requests (Optional)</label>
                    <textarea
                      value={formData.notes}
                      onChange={(e) => handleNotesChange(e.target.value)}
                      placeholder="Any special instructions for delivery..."
                      rows="3"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                    />
                  </div>

                  <div className="flex gap-4 mt-8">
                    <button
                      onClick={() => setStep(1)}
                      className="flex-1 bg-gray-200 text-gray-800 py-3 rounded-lg hover:bg-gray-300 font-semibold"
                    >
                      Back
                    </button>
                    <button
                      onClick={() => setStep(3)}
                      className="flex-1 bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 font-semibold"
                    >
                      Review Order
                    </button>
                  </div>
                </div>
              )}

              {/* Step 3: Review Order */}
              {step === 3 && (
                <div>
                  <h2 className="text-2xl font-bold mb-6">Review Your Order</h2>

                  {/* Shipping Address Summary */}
                  <div className="mb-6 pb-6 border-b">
                    <h3 className="font-bold mb-2">Shipping Address</h3>
                    <p className="text-gray-600 text-sm">
                      {formData.shippingAddress.street}<br />
                      {formData.shippingAddress.city}, {formData.shippingAddress.state} {formData.shippingAddress.postal_code}<br />
                      {formData.shippingAddress.country}<br />
                      Phone: {formData.shippingAddress.phone}
                    </p>
                  </div>

                  {/* Payment Method Summary */}
                  <div className="mb-6 pb-6 border-b">
                    <h3 className="font-bold mb-2">Payment Method</h3>
                    <p className="text-gray-600 text-sm capitalize">
                      {formData.paymentMethod.replace('_', ' ')}
                    </p>
                  </div>

                  {/* Order Items */}
                  <div className="mb-6 pb-6 border-b">
                    <h3 className="font-bold mb-3">Items</h3>
                    <div className="space-y-2 text-sm">
                      {cart.items.map((item) => (
                        <div key={item.product_id} className="flex justify-between text-gray-600">
                          <span>Product ID: {item.product_id} x {item.quantity}</span>
                          <span>${(item.price * item.quantity).toFixed(2)}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="flex gap-4 mt-8">
                    <button
                      onClick={() => setStep(2)}
                      className="flex-1 bg-gray-200 text-gray-800 py-3 rounded-lg hover:bg-gray-300 font-semibold"
                    >
                      Edit Payment
                    </button>
                    <button
                      onClick={handlePlaceOrder}
                      disabled={submitting}
                      className="flex-1 bg-green-600 text-white py-3 rounded-lg hover:bg-green-700 disabled:opacity-50 font-semibold"
                    >
                      {submitting ? 'Processing...' : 'Place Order'}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Order Summary Sidebar */}
          <div>
            <div className="bg-white rounded-lg shadow p-6 sticky top-4">
              <h2 className="text-lg font-bold mb-6">Order Summary</h2>

              <div className="space-y-3 mb-6 pb-6 border-b max-h-64 overflow-y-auto">
                {cart.items.map((item) => (
                  <div key={item.product_id} className="flex justify-between text-sm">
                    <span className="text-gray-600">
                      Qty: {item.quantity}
                    </span>
                    <span className="font-semibold">
                      ${(item.price * item.quantity).toFixed(2)}
                    </span>
                  </div>
                ))}
              </div>

              <div className="space-y-3 text-sm mb-6 pb-6 border-b">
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
              </div>

              <div className="text-lg font-bold flex justify-between mb-4">
                <span>Total:</span>
                <span className="text-blue-600">${grandTotal}</span>
              </div>

              <div className="text-xs text-gray-500 bg-gray-50 p-3 rounded">
                ✓ Secure checkout with SSL encryption
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Checkout;
