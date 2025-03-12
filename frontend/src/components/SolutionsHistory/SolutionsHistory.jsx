import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { solutionsAPI } from '../../services/api'
import { format } from 'date-fns'
import LoadingSpinner from '../LoadingSpinner/LoadingSpinner'
import './SolutionsHistory.css'

function SolutionsHistory({ problemId = null }) {
  const [solutions, setSolutions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchSolutions()
  }, [problemId])

  const fetchSolutions = async () => {
    try {
      setLoading(true)
      setError(null)
      const params = problemId ? { problem_id: problemId } : {}
      const response = await solutionsAPI.getAll(params)
      setSolutions(response.solutions || [])
    } catch (err) {
      setError('Failed to fetch solutions')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'solved':
        return '#4caf50'
      case 'failed':
        return '#f44336'
      case 'partial':
        return '#ff9800'
      default:
        return '#666'
    }
  }

  const formatTime = (seconds) => {
    if (!seconds) return 'N/A'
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

  if (loading) {
    return <LoadingSpinner message="Loading solutions..." />
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  if (solutions.length === 0) {
    return <div className="no-solutions">No solutions found</div>
  }

  return (
    <div className="solutions-history">
      <h2>{problemId ? 'Your Solutions' : 'Solution History'}</h2>
      <div className="solutions-list">
        {solutions.map((solution) => (
          <div key={solution.id} className="solution-item">
            <div className="solution-header">
              <div className="solution-meta">
                {!problemId && (
                  <Link
                    to={`/problems/${solution.problem_id}`}
                    className="solution-link"
                  >
                    Problem #{solution.problem_id}
                  </Link>
                )}
                <span className="solution-date">
                  {format(
                    new Date(solution.submitted_at),
                    'MMM dd, yyyy HH:mm'
                  )}
                </span>
              </div>
              <span
                className="solution-status"
                style={{ color: getStatusColor(solution.status) }}
              >
                {solution.status?.toUpperCase()}
              </span>
            </div>
            <div className="solution-details">
              <div className="detail-item">
                <span className="detail-label">Time Spent:</span>
                <span className="detail-value">
                  {formatTime(solution.time_spent_seconds)}
                </span>
              </div>
              <div className="detail-item">
                <span className="detail-label">Language:</span>
                <span className="detail-value">{solution.language || 'Python'}</span>
              </div>
            </div>
            {solution.error_message && (
              <div className="solution-error">
                <strong>Error: </strong>
                {solution.error_message.substring(0, 200)}
                {solution.error_message.length > 200 && '...'}
              </div>
            )}
            <div className="solution-code-preview">
              <pre>
                {solution.code.substring(0, 150)}
                {solution.code.length > 150 && '...'}
              </pre>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default SolutionsHistory

