import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Link, useSearchParams } from 'react-router-dom';
import { Heart, ShoppingCart, Star, Filter, X } from 'lucide-react';
import toast from 'react-hot-toast';
import Loading from '../components/Loading';
import ErrorMessage from '../components/ErrorMessage';

const Products = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showFilters, setShowFilters] = useState(true);
  const [total, setTotal] = useState(0);

  // Filter states
  const [filters, setFilters] = useState({
    query: searchParams.get('query') || '',
    category_id: searchParams.get('category_id') || '',
    min_price: searchParams.get('min_price') || '',
    max_price: searchParams.get('max_price') || '',
    rating_min: searchParams.get('rating_min') || '',
    in_stock_only: searchParams.get('in_stock_only') === 'true',
    sort_by: searchParams.get('sort_by') || 'created_at',
    sort_order: searchParams.get('sort_order') || 'desc',
    skip: 0,
    limit: 20,
  });

  useEffect(() => {
    fetchProducts();
    fetchCategories();
  }, [filters]);

  const fetchProducts = async () => {
    try {
      setLoading(true);
      setError(null);

      const res = await axios.get('/api/products', {
        params: filters,
      });

      setProducts(res.data.data || []);
      setTotal(res.data.total || 0);
    } catch (err) {
      console.error('Error fetching products:', err);
      setError('Failed to load products');
    } finally {
      setLoading(false);
    }
  };

  const fetchCategories = async () => {
    try {
      const res = await axios.get('/api/categories');
      setCategories(res.data || []);
    } catch (err) {
      console.error('Error fetching categories:', err);
    }
  };

  const handleFilterChange = (key, value) => {
    const newFilters = { ...filters, [key]: value, skip: 0 };
    setFilters(newFilters);
    updateSearchParams(newFilters);
  };

  const updateSearchParams = (newFilters) => {
    const params = new URLSearchParams();
    if (newFilters.query) params.set('query', newFilters.query);
    if (newFilters.category_id) params.set('category_id', newFilters.category_id);
    if (newFilters.min_price) params.set('min_price', newFilters.min_price);
    if (newFilters.max_price) params.set('max_price', newFilters.max_price);
    if (newFilters.rating_min) params.set('rating_min', newFilters.rating_min);
    if (newFilters.in_stock_only) params.set('in_stock_only', 'true');
    if (newFilters.sort_by !== 'created_at') params.set('sort_by', newFilters.sort_by);
    if (newFilters.sort_order !== 'desc') params.set('sort_order', newFilters.sort_order);
    setSearchParams(params);
  };

  const clearFilters = () => {
    const defaultFilters = {
      query: '',
      category_id: '',
      min_price: '',
      max_price: '',
      rating_min: '',
      in_stock_only: false,
      sort_by: 'created_at',
      sort_order: 'desc',
      skip: 0,
      limit: 20,
    };
    setFilters(defaultFilters);
    setSearchParams(new URLSearchParams());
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

  const handleLoadMore = () => {
    setFilters({ ...filters, skip: filters.skip + filters.limit });
  };

  if (error && loading) return <ErrorMessage message={error} />;

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto max-w-7xl px-4">
        <h1 className="text-4xl font-bold mb-8">Products</h1>

        <div className="flex gap-8">
          {/* Filters Sidebar */}
          <div
            className={`${
              showFilters ? 'block' : 'hidden'
            } md:block w-64 flex-shrink-0`}
          >
            <div className="relative">
              <div className="sticky top-4 bg-white p-6 rounded-lg shadow">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-lg font-bold flex items-center gap-2">
                    <Filter size={20} />
                    Filters
                  </h2>
                  {hasActiveFilters(filters) && (
                    <button
                      onClick={clearFilters}
                      className="text-sm text-blue-600 hover:text-blue-800"
                    >
                      Clear All
                    </button>
                  )}
                </div>

                {/* Search */}
                <div className="mb-6">
                  <label className="block text-sm font-semibold mb-2">Search</label>
                  <input
                    type="text"
                    placeholder="Search products..."
                    value={filters.query}
                    onChange={(e) => handleFilterChange('query', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                  />
                </div>

                {/* Category Filter */}
                <div className="mb-6">
                  <label className="block text-sm font-semibold mb-2">Category</label>
                  <select
                    value={filters.category_id}
                    onChange={(e) => handleFilterChange('category_id', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                  >
                    <option value="">All Categories</option>
                    {categories.map((cat) => (
                      <option key={cat._id} value={cat._id}>
                        {cat.name}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Price Range */}
                <div className="mb-6">
                  <label className="block text-sm font-semibold mb-2">Price Range</label>
                  <div className="flex gap-2">
                    <input
                      type="number"
                      placeholder="Min"
                      value={filters.min_price}
                      onChange={(e) => handleFilterChange('min_price', e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                    />
                    <input
                      type="number"
                      placeholder="Max"
                      value={filters.max_price}
                      onChange={(e) => handleFilterChange('max_price', e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                    />
                  </div>
                </div>

                {/* Rating Filter */}
                <div className="mb-6">
                  <label className="block text-sm font-semibold mb-2">Min Rating</label>
                  <select
                    value={filters.rating_min}
                    onChange={(e) => handleFilterChange('rating_min', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                  >
                    <option value="">Any Rating</option>
                    <option value="4">4 Stars & Up</option>
                    <option value="3">3 Stars & Up</option>
                    <option value="2">2 Stars & Up</option>
                    <option value="1">1 Star & Up</option>
                  </select>
                </div>

                {/* Stock Filter */}
                <div className="mb-6">
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={filters.in_stock_only}
                      onChange={(e) => handleFilterChange('in_stock_only', e.target.checked)}
                      className="w-4 h-4 text-blue-600"
                    />
                    <span className="text-sm">In Stock Only</span>
                  </label>
                </div>

                {/* Sort Options */}
                <div className="mb-6">
                  <label className="block text-sm font-semibold mb-2">Sort By</label>
                  <select
                    value={filters.sort_by}
                    onChange={(e) => handleFilterChange('sort_by', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                  >
                    <option value="created_at">Newest</option>
                    <option value="price">Price</option>
                    <option value="rating">Rating</option>
                    <option value="popularity">Popularity</option>
                  </select>
                </div>

                {filters.sort_by === 'price' && (
                  <div>
                    <label className="block text-sm font-semibold mb-2">Order</label>
                    <select
                      value={filters.sort_order}
                      onChange={(e) => handleFilterChange('sort_order', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
                    >
                      <option value="asc">Low to High</option>
                      <option value="desc">High to Low</option>
                    </select>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Products Grid */}
          <div className="flex-1">
            {/* Mobile Filter Toggle */}
            <button
              onClick={() => setShowFilters(!showFilters)}
              className="md:hidden mb-4 flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
            >
              <Filter size={20} />
              {showFilters ? 'Hide Filters' : 'Show Filters'}
            </button>

            {loading && filters.skip === 0 ? (
              <Loading />
            ) : products.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-xl text-gray-600">No products found</p>
                <button
                  onClick={clearFilters}
                  className="mt-4 text-blue-600 hover:text-blue-800 font-semibold"
                >
                  Clear filters and try again
                </button>
              </div>
            ) : (
              <>
                <div className="mb-4 text-gray-600">
                  Showing {products.length} of {total} products
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {products.map((product) => (
                    <ProductCard
                      key={product._id}
                      product={product}
                      onAddToCart={handleAddToCart}
                      onAddToWishlist={handleAddToWishlist}
                    />
                  ))}
                </div>

                {products.length < total && (
                  <div className="flex justify-center mt-8">
                    <button
                      onClick={handleLoadMore}
                      disabled={loading}
                      className="bg-blue-600 text-white px-8 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50"
                    >
                      {loading ? 'Loading...' : 'Load More'}
                    </button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

// Product Card Component (reusable)
const ProductCard = ({ product, onAddToCart, onAddToWishlist }) => {
  const discount = product.discount_percent || 0;

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-xl transition overflow-hidden group">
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

      <div className="p-4">
        <Link to={`/product/${product._id}`}>
          <h3 className="font-semibold text-gray-800 hover:text-blue-600 line-clamp-2 mb-2">
            {product.name}
          </h3>
        </Link>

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
          <span className="text-sm text-gray-600 ml-2">({product.reviews_count || 0})</span>
        </div>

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

        <p className={`text-sm font-semibold ${product.is_in_stock ? 'text-green-600' : 'text-red-600'}`}>
          {product.is_in_stock ? `${product.stock} in stock` : 'Out of stock'}
        </p>
      </div>
    </div>
  );
};

const hasActiveFilters = (filters) => {
  return (
    filters.query ||
    filters.category_id ||
    filters.min_price ||
    filters.max_price ||
    filters.rating_min ||
    filters.in_stock_only
  );
};

export default Products;
