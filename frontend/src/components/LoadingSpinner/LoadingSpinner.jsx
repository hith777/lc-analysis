import React from 'react'
import './LoadingSpinner.css'

function LoadingSpinner({ size = 'medium', message = null }) {
  const sizeClass = `spinner-${size}`

  return (
    <div className="loading-spinner-container">
      <div className={`spinner ${sizeClass}`}>
        <div className="spinner-circle"></div>
        <div className="spinner-circle"></div>
        <div className="spinner-circle"></div>
      </div>
      {message && <div className="spinner-message">{message}</div>}
    </div>
  )
}

export default LoadingSpinner

