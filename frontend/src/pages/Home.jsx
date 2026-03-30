import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { Heart, ShoppingCart, Star } from 'lucide-react';
import toast from 'react-hot-toast';
import Loading from '../components/Loading';
import ErrorMessage from '../components/ErrorMessage';

const Home = () => {
  const [featured, setFeatured] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const [featuredRes, categoriesRes] = await Promise.all([
        axios.get('/api/products/featured'),
        axios.get('/api/categories'),
      ]);
      
      setFeatured(featuredRes.data.data || []);
      setCategories(categoriesRes.data || []);
    } catch (err) {
      console.error('Error fetching home data:', err);
      setError('Failed to load home page');
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async (productId) => {
    try {
      await axios.post('/api/cart/add', {
        product_id: productId,
        quantity: 1,
      });
      toast.success('Added to cart!');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to add to cart');
    }
  };

  const handleAddToWishlist = async (productId) => {
    try {
      await axios.post('/api/wishlist/add', {
        product_id: productId,
      });
      toast.success('Added to wishlist!');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to add to wishlist');
    }
  };

  if (loading) return <Loading />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div className="min-h-screen bg-gradient-to-b from-blue-50 to-white">
      {/* Hero Section */}
      <section className="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-20 px-4">
        <div className="container mx-auto max-w-6xl text-center">
          <h1 className="text-5xl font-bold mb-4">Welcome to ShopSphere</h1>
          <p className="text-xl mb-8 text-blue-100">
            Discover amazing products at incredible prices
          </p>
          <Link
            to="/products"
            className="inline-block bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 transition"
          >
            Start Shopping
          </Link>
        </div>
      </section>

      {/* Categories Section */}
      {categories.length > 0 && (
        <section className="py-16 px-4 bg-white">
          <div className="container mx-auto max-w-6xl">
            <h2 className="text-3xl font-bold mb-8 text-center">Shop by Category</h2>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {categories.map((category) => (
                <Link
                  key={category._id}
                  to={`/products?category_id=${category._id}`}
                  className="bg-gradient-to-br from-blue-100 to-purple-100 p-6 rounded-lg hover:shadow-lg transition text-center"
                >
                  {category.image_url && (
                    <img
                      src={category.image_url}
                      alt={category.name}
                      className="w-16 h-16 mx-auto mb-3 object-cover rounded"
                    />
                  )}
                  <h3 className="font-semibold text-gray-800">{category.name}</h3>
                  {category.description && (
                    <p className="text-sm text-gray-600 mt-1">{category.description}</p>
                  )}
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Featured Products Section */}
      {featured.length > 0 && (
        <section className="py-16 px-4">
          <div className="container mx-auto max-w-6xl">
            <h2 className="text-3xl font-bold mb-8 text-center">Featured Products</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {featured.map((product) => (
                <ProductCard
                  key={product._id}
                  product={product}
                  onAddToCart={handleAddToCart}
                  onAddToWishlist={handleAddToWishlist}
                />
              ))}
            </div>
            <div className="text-center mt-12">
              <Link
                to="/products"
                className="inline-block bg-blue-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-700 transition"
              >
                View All Products
              </Link>
            </div>
          </div>
        </section>
      )}

      {/* Features Section */}
      <section className="bg-gray-50 py-16 px-4">
        <div className="container mx-auto max-w-6xl">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="text-4xl mb-4">🚚</div>
              <h3 className="text-xl font-semibold mb-2">Fast Delivery</h3>
              <p className="text-gray-600">
                Get your orders delivered to your doorstep quickly
              </p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-4">🔒</div>
              <h3 className="text-xl font-semibold mb-2">Secure Checkout</h3>
              <p className="text-gray-600">
                Your payment and personal data is safe with us
              </p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-4">💬</div>
              <h3 className="text-xl font-semibold mb-2">24/7 Support</h3>
              <p className="text-gray-600">
                We're here to help you anytime, anywhere
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

// Product Card Component
const ProductCard = ({ product, onAddToCart, onAddToWishlist }) => {
  const discount = product.discount_percent || 0;

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-xl transition overflow-hidden group">
      {/* Image Container */}
      <div className="relative bg-gray-200 h-48 overflow-hidden">
        {product.image_urls && product.image_urls[0] ? (
          <img
            src={product.image_urls[0]}
            alt={product.name}
            className="w-full h-full object-cover group-hover:scale-110 transition"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-400">
            No Image
          </div>
        )}

        {discount > 0 && (
          <div className="absolute top-2 right-2 bg-red-500 text-white px-3 py-1 rounded-full text-sm font-semibold">
            -{discount}%
          </div>
        )}

        {product.is_featured && (
          <div className="absolute top-2 left-2 bg-yellow-400 text-gray-800 px-3 py-1 rounded-full text-sm font-semibold">
            Featured
          </div>
        )}

        {/* Hover Buttons */}
        <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-25 flex items-center justify-center gap-3 opacity-0 group-hover:opacity-100 transition">
          <button
            onClick={() => onAddToCart(product._id)}
            className="bg-blue-600 text-white p-2 rounded-full hover:bg-blue-700 transition"
            title="Add to cart"
          >
            <ShoppingCart size={20} />
          </button>
          <button
            onClick={() => onAddToWishlist(product._id)}
            className="bg-red-600 text-white p-2 rounded-full hover:bg-red-700 transition"
            title="Add to wishlist"
          >
            <Heart size={20} />
          </button>
        </div>
      </div>

      {/* Product Info */}
      <div className="p-4">
        <Link to={`/product/${product._id}`}>
          <h3 className="font-semibold text-gray-800 hover:text-blue-600 line-clamp-2 mb-2">
            {product.name}
          </h3>
        </Link>

        {/* Rating */}
        <div className="flex items-center mb-2">
          <div className="flex text-yellow-400">
            {[...Array(5)].map((_, i) => (
              <Star
                key={i}
                size={16}
                fill={i < Math.floor(product.rating || 0) ? 'currentColor' : 'none'}
              />
            ))}
          </div>
          <span className="text-sm text-gray-600 ml-2">
            ({product.reviews_count || 0})
          </span>
        </div>

        {/* Price */}
        <div className="flex items-center gap-2 mb-3">
          <span className="text-lg font-bold text-blue-600">
            ${product.discounted_price?.toFixed(2) || product.price?.toFixed(2)}
          </span>
          {discount > 0 && (
            <span className="text-sm text-gray-400 line-through">
              ${product.price?.toFixed(2)}
            </span>
          )}
        </div>

        {/* Stock Status */}
        <p className={`text-sm font-semibold ${product.is_in_stock ? 'text-green-600' : 'text-red-600'}`}>
          {product.is_in_stock ? `${product.stock} in stock` : 'Out of stock'}
        </p>
      </div>
    </div>
  );
};

export default Home;
