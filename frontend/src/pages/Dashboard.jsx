import React from 'react'
import { useAuthStore } from '../store/authStore'

export default function Dashboard() {
  const { user } = useAuthStore()

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-4xl font-bold text-gray-800 mb-8">Welcome, {user?.first_name}!</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* User Info Card */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Your Profile</h2>
          <div className="space-y-3 text-gray-700">
            <div><span className="font-medium">Email:</span> {user?.email}</div>
            <div><span className="font-medium">Name:</span> {user?.first_name} {user?.last_name}</div>
            <div><span className="font-medium">Phone:</span> {user?.phone || 'Not provided'}</div>
            <div><span className="font-medium">Member since:</span> {new Date(user?.created_at).toLocaleDateString()}</div>
          </div>
        </div>

        {/* Status Card */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Account Status</h2>
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className={`w-3 h-3 rounded-full ${user?.is_verified ? 'bg-green-500' : 'bg-yellow-500'}`}></div>
              <span className="text-gray-700">
                {user?.is_verified ? 'Email Verified' : 'Email Not Verified'}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <div className={`w-3 h-3 rounded-full ${user?.is_admin ? 'bg-purple-500' : 'bg-gray-400'}`}></div>
              <span className="text-gray-700">
                {user?.is_admin ? 'Admin User' : 'Regular User'}
              </span>
            </div>
          </div>
        </div>

        {/* Coming Soon Card */}
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg shadow-md p-6 text-white">
          <h2 className="text-xl font-bold mb-4">Coming Soon</h2>
          <p className="mb-4">More features are coming in the next steps:</p>
          <ul className="space-y-2 text-sm">
            <li>✓ Products & Categories</li>
            <li>✓ Shopping Cart</li>
            <li>✓ Wishlist</li>
            <li>✓ Order Management</li>
            <li>✓ Payments</li>
          </ul>
        </div>
      </div>

      {/* Development Note */}
      <div className="mt-12 bg-yellow-50 border border-yellow-200 rounded-lg p-6">
        <h3 className="text-lg font-bold text-yellow-800 mb-2">Development Phase: Step 1 Complete ✓</h3>
        <p className="text-yellow-700">
          Authentication system is fully implemented with JWT tokens, password hashing, and protected routes.
          You can now register and login. Next steps will include product listing, shopping cart, and checkout.
        </p>
      </div>
    </div>
  )
}
