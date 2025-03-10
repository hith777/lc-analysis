import React, { useState, useEffect } from 'react'
import './TimeTracker.css'

// Simple in-memory time tracker for frontend
const timers = {}
const callbacks = {} // Store callbacks for time updates

function TimeTracker({ problemId, onTimeUpdate }) {
  const [elapsed, setElapsed] = useState(0)
  const [isRunning, setIsRunning] = useState(false)

  useEffect(() => {
    // Start tracking when component mounts
    if (problemId) {
      TimeTracker.start(problemId)
      setIsRunning(true)
      
      // Register callback for time updates
      if (onTimeUpdate) {
        callbacks[problemId] = onTimeUpdate
      }
    }

    // Update elapsed time every second
    const interval = setInterval(() => {
      if (problemId && TimeTracker.isRunning(problemId)) {
        const time = TimeTracker.getElapsed(problemId)
        setElapsed(time)
        
        // Call registered callback
        if (callbacks[problemId]) {
          callbacks[problemId](time)
        }
      }
    }, 1000)

    return () => {
      clearInterval(interval)
      // Clean up callback on unmount
      if (problemId && callbacks[problemId]) {
        delete callbacks[problemId]
      }
    }
  }, [problemId, onTimeUpdate])

  const formatTime = (seconds) => {
    const hrs = Math.floor(seconds / 3600)
    const mins = Math.floor((seconds % 3600) / 60)
    const secs = Math.floor(seconds % 60)

    if (hrs > 0) {
      return `${hrs}h ${mins}m ${secs}s`
    } else if (mins > 0) {
      return `${mins}m ${secs}s`
    } else {
      return `${secs}s`
    }
  }

  return (
    <div className="time-tracker">
      <span className="time-label">Time:</span>
      <span className="time-value">{formatTime(elapsed)}</span>
    </div>
  )
}

// Static methods for time tracking
TimeTracker.start = (problemId) => {
  if (!timers[problemId]) {
    timers[problemId] = Date.now()
  }
}

TimeTracker.stop = (problemId) => {
  if (timers[problemId]) {
    const elapsed = (Date.now() - timers[problemId]) / 1000
    delete timers[problemId]
    return elapsed
  }
  return 0
}

TimeTracker.getElapsed = (problemId) => {
  if (timers[problemId]) {
    return Math.floor((Date.now() - timers[problemId]) / 1000)
  }
  return 0
}

TimeTracker.isRunning = (problemId) => {
  return !!timers[problemId]
}

export default TimeTracker

