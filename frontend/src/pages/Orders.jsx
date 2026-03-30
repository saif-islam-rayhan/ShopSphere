import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useParams, Link } from 'react-router-dom';
import { ChevronLeft, Download, MessageSquare } from 'lucide-react';
import toast from 'react-hot-toast';
import Loading from '../components/Loading';
import ErrorMessage from '../components/ErrorMessage';

const Orders = () => {
  const { orderId } = useParams();
  const [orders, setOrders] = useState([]);
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await axios.get('/api/orders');
      setOrders(res.data.data || []);

      if (orderId) {
        const order = res.data.data.find((o) => o._id === orderId);
        setSelectedOrder(order);
      }
    } catch (err) {
      console.error('Error fetching orders:', err);
      setError('Failed to load orders');
    } finally {
      setLoading(false);
    }
  };

  const handleCancelOrder = async (order) => {
    if (window.confirm('Are you sure you want to cancel this order?')) {
      try {
        await axios.delete(`/api/orders/${order._id}`);
        toast.success('Order cancelled successfully');
        fetchOrders();
      } catch (err) {
        toast.error(err.response?.data?.detail || 'Failed to cancel order');
      }
    }
  };

  if (loading) return <Loading />;
  if (error && !selectedOrder) return <ErrorMessage message={error} />;

  if (orders.length === 0 && !selectedOrder) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="container mx-auto max-w-3xl px-4 text-center">
          <h1 className="text-4xl font-bold mb-4">Your Orders</h1>
          <div className="bg-white rounded-lg p-12 shadow">
            <p className="text-xl text-gray-600 mb-6">You haven't placed any orders yet</p>
            <Link
              to="/products"
              className="inline-block bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition"
            >
              Start Shopping
            </Link>
          </div>
        </div>
      </div>
    );
  }

  if (selectedOrder) {
    return <OrderDetail order={selectedOrder} onBack={() => setSelectedOrder(null)} onCancel={handleCancelOrder} />;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="container mx-auto max-w-4xl px-4">
        <h1 className="text-4xl font-bold mb-8">Your Orders</h1>

        <div className="space-y-4">
          {orders.map((order) => (
            <div
              key={order._id}
              className="bg-white rounded-lg shadow p-6 hover:shadow-lg transition cursor-pointer"
              onClick={() => setSelectedOrder(order)}
            >
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Order ID</p>
                  <p className="font-mono font-semibold text-sm">{order._id.slice(0, 8)}...</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Date</p>
                  <p className="font-semibold">{new Date(order.created_at).toLocaleDateString()}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Amount</p>
                  <p className="font-bold text-lg text-blue-600">${order.total_amount.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Status</p>
                  <OrderStatus status={order.status} />
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

// Order Detail Component
const OrderDetail = ({ order, onBack, onCancel }) => {
  const canCancelOrder = ['pending', 'processing'].includes(order.status);

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="container mx-auto max-w-4xl px-4">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-blue-600 hover:text-blue-800 mb-6"
        >
          <ChevronLeft size={20} />
          Back to Orders
        </button>

        <div className="bg-white rounded-lg shadow p-8">
          {/* Order Header */}
          <div className="border-b pb-6 mb-6">
            <h1 className="text-3xl font-bold mb-4">Order Details</h1>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div>
                <p className="text-sm text-gray-600">Order ID</p>
                <p className="font-mono font-bold text-lg">{order._id}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Date</p>
                <p className="font-semibold text-lg">
                  {new Date(order.created_at).toLocaleDateString()} at{' '}
                  {new Date(order.created_at).toLocaleTimeString()}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Status</p>
                <OrderStatus status={order.status} />
              </div>
              <div>
                <p className="text-sm text-gray-600">Total Amount</p>
                <p className="font-bold text-2xl text-blue-600">${order.total_amount.toFixed(2)}</p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Order Items */}
            <div className="lg:col-span-2">
              <h2 className="text-xl font-bold mb-4">Items</h2>
              <div className="space-y-3 mb-6 pb-6 border-b">
                {order.items.map((item, idx) => (
                  <div key={idx} className="flex justify-between">
                    <div>
                      <p className="font-semibold">Product ID: {item.product_id}</p>
                      <p className="text-sm text-gray-600">Quantity: {item.quantity}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold">${item.price.toFixed(2)}</p>
                      <p className="text-sm text-gray-600">
                        ${(item.price * item.quantity).toFixed(2)} total
                      </p>
                    </div>
                  </div>
                ))}
              </div>

              {/* Shipping Address */}
              <h2 className="text-xl font-bold mb-4">Shipping Address</h2>
              <div className="bg-gray-50 p-4 rounded-lg mb-6 pb-6 border-b">
                <p>{order.shipping_address.street}</p>
                <p>
                  {order.shipping_address.city}, {order.shipping_address.state}{' '}
                  {order.shipping_address.postal_code}
                </p>
                <p>{order.shipping_address.country}</p>
                <p className="mt-2 font-semibold">Phone: {order.shipping_address.phone}</p>
              </div>

              {/* Notes */}
              {order.notes && (
                <div className="mb-6">
                  <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
                    <MessageSquare size={20} />
                    Special Requests
                  </h2>
                  <p className="text-gray-600 bg-gray-50 p-4 rounded-lg">{order.notes}</p>
                </div>
              )}
            </div>

            {/* Sidebar */}
            <div>
              <div className="bg-gray-50 p-6 rounded-lg">
                <h3 className="text-lg font-bold mb-4">Payment & Delivery</h3>

                <div className="space-y-3 mb-6 pb-6 border-b">
                  <div>
                    <p className="text-sm text-gray-600">Payment Method</p>
                    <p className="font-semibold capitalize">
                      {order.payment_method.replace('_', ' ')}
                    </p>
                  </div>

                  {order.transaction_id && (
                    <div>
                      <p className="text-sm text-gray-600">Transaction ID</p>
                      <p className="font-mono text-sm">{order.transaction_id}</p>
                    </div>
                  )}
                </div>

                {/* Order Timeline */}
                <h3 className="text-lg font-bold mb-4">Order Status Timeline</h3>
                <OrderTimeline status={order.status} />

                {/* Actions */}
                {canCancelOrder && (
                  <button
                    onClick={() => onCancel(order)}
                    className="w-full mt-6 bg-red-600 text-white py-2 rounded-lg hover:bg-red-700 font-semibold"
                  >
                    Cancel Order
                  </button>
                )}

                <button className="w-full mt-3 flex items-center justify-center gap-2 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 font-semibold">
                  <Download size={18} />
                  Download Invoice
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Order Status Component
const OrderStatus = ({ status }) => {
  const statusConfig = {
    pending: { color: 'bg-yellow-100 text-yellow-800', label: 'Pending' },
    paid: { color: 'bg-blue-100 text-blue-800', label: 'Paid' },
    processing: { color: 'bg-blue-100 text-blue-800', label: 'Processing' },
    shipped: { color: 'bg-purple-100 text-purple-800', label: 'Shipped' },
    delivered: { color: 'bg-green-100 text-green-800', label: 'Delivered' },
    cancelled: { color: 'bg-red-100 text-red-800', label: 'Cancelled' },
  };

  const config = statusConfig[status] || statusConfig.pending;

  return (
    <span className={`inline-block px-3 py-1 rounded-full text-sm font-semibold ${config.color}`}>
      {config.label}
    </span>
  );
};

// Order Timeline Component
const OrderTimeline = ({ status }) => {
  const statusOrder = ['pending', 'paid', 'processing', 'shipped', 'delivered'];
  const currentIndex = statusOrder.indexOf(status);

  const stages = [
    { name: 'Pending', key: 'pending' },
    { name: 'Paid', key: 'paid' },
    { name: 'Processing', key: 'processing' },
    { name: 'Shipped', key: 'shipped' },
    { name: 'Delivered', key: 'delivered' },
  ];

  return (
    <div className="space-y-3">
      {stages.map((stage, idx) => (
        <div key={stage.key} className="flex items-center gap-3">
          <div
            className={`w-3 h-3 rounded-full ${
              currentIndex >= idx ? 'bg-green-600' : 'bg-gray-300'
            }`}
          />
          <span
            className={`text-sm ${
              currentIndex >= idx ? 'text-green-600 font-semibold' : 'text-gray-500'
            }`}
          >
            {stage.name}
          </span>
        </div>
      ))}
    </div>
  );
};

export default Orders;
