import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { ShoppingCart, Menu, X } from 'lucide-react'

export default function Navbar() {
  const navigate = useNavigate()
  const { isAuthenticated, user, logout } = useAuthStore()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/login')
    setMobileMenuOpen(false)
  }

  return (
    <nav className="bg-white shadow-md sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4">
        {/* Desktop Navigation */}
        <div className="hidden md:flex justify-between items-center py-4">
          {/* Logo */}
          <div 
            className="text-2xl font-bold text-blue-600 cursor-pointer hover:text-blue-700 transition"
            onClick={() => navigate('/')}
          >
            ShopSphere
          </div>

          {/* Navigation Links */}
          <div className="flex items-center gap-8">
            <button
              onClick={() => navigate('/')}
              className="text-gray-700 hover:text-blue-600 transition font-medium"
            >
              Home
            </button>
            <button
              onClick={() => navigate('/products')}
              className="text-gray-700 hover:text-blue-600 transition font-medium"
            >
              Shop
            </button>

            {isAuthenticated && (
              <>
                <button
                  onClick={() => navigate('/orders')}
                  className="text-gray-700 hover:text-blue-600 transition font-medium"
                >
                  Orders
                </button>
                <button
                  onClick={() => navigate('/dashboard')}
                  className="text-gray-700 hover:text-blue-600 transition font-medium"
                >
                  Profile
                </button>
              </>
            )}
          </div>

          {/* Right Section */}
          <div className="flex items-center gap-4">
            {/* Cart Icon */}
            {isAuthenticated && (
              <button
                onClick={() => navigate('/cart')}
                className="relative p-2 text-gray-700 hover:text-blue-600 transition"
                title="Shopping Cart"
              >
                <ShoppingCart size={24} />
              </button>
            )}

            {/* Auth Buttons */}
            {isAuthenticated ? (
              <div className="flex items-center gap-4">
                <div className="text-gray-700">
                  Hi, <span className="font-semibold">{user?.name || user?.email?.split('@')[0]}</span>
                </div>
                <button
                  onClick={handleLogout}
                  className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg transition-colors font-medium"
                >
                  Logout
                </button>
              </div>
            ) : (
              <>
                <button
                  onClick={() => navigate('/login')}
                  className="text-blue-600 hover:text-blue-800 font-semibold"
                >
                  Login
                </button>
                <button
                  onClick={() => navigate('/register')}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors font-medium"
                >
                  Register
                </button>
              </>
            )}
          </div>
        </div>

        {/* Mobile Navigation */}
        <div className="md:hidden flex justify-between items-center py-3">
          <div 
            className="text-xl font-bold text-blue-600 cursor-pointer"
            onClick={() => navigate('/')}
          >
            ShopSphere
          </div>

          <div className="flex items-center gap-3">
            {isAuthenticated && (
              <button
                onClick={() => navigate('/cart')}
                className="p-2 text-gray-700"
              >
                <ShoppingCart size={20} />
              </button>
            )}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2"
            >
              {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
          </div>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="md:hidden bg-gray-50 py-4 border-t">
            <button
              onClick={() => { navigate('/'); setMobileMenuOpen(false); }}
              className="block w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100 transition"
            >
              Home
            </button>
            <button
              onClick={() => { navigate('/products'); setMobileMenuOpen(false); }}
              className="block w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100 transition"
            >
              Shop
            </button>

            {isAuthenticated && (
              <>
                <button
                  onClick={() => { navigate('/orders'); setMobileMenuOpen(false); }}
                  className="block w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100 transition"
                >
                  Orders
                </button>
                <button
                  onClick={() => { navigate('/dashboard'); setMobileMenuOpen(false); }}
                  className="block w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100 transition"
                >
                  Profile
                </button>
              </>
            )}

            <div className="px-4 py-3 border-t mt-3 space-y-2">
              {isAuthenticated ? (
                <>
                  <p className="text-sm text-gray-600 mb-2">
                    Hi, <span className="font-semibold">{user?.name || user?.email?.split('@')[0]}</span>
                  </p>
                  <button
                    onClick={handleLogout}
                    className="w-full bg-red-500 hover:bg-red-600 text-white py-2 rounded-lg transition-colors font-medium"
                  >
                    Logout
                  </button>
                </>
              ) : (
                <>
                  <button
                    onClick={() => { navigate('/login'); setMobileMenuOpen(false); }}
                    className="w-full text-blue-600 hover:text-blue-800 py-2 font-semibold"
                  >
                    Login
                  </button>
                  <button
                    onClick={() => { navigate('/register'); setMobileMenuOpen(false); }}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-lg transition-colors font-medium"
                  >
                    Register
                  </button>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  )
}
