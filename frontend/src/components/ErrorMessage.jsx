import React from 'react'

export default function ErrorMessage({ title = "Error", message }) {
  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-4 my-4">
      <div className="flex items-start">
        <div className="text-red-600 font-bold text-lg mr-3">!</div>
        <div>
          <h3 className="text-red-800 font-semibold">{title}</h3>
          <p className="text-red-700 text-sm mt-1">{message}</p>
        </div>
      </div>
    </div>
  )
}
