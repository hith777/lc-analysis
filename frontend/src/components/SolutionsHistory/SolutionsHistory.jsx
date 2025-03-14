import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { solutionsAPI } from '../../services/api'
import { format } from 'date-fns'
import LoadingSpinner from '../LoadingSpinner/LoadingSpinner'
import { STATUS_COLORS, TIME_FORMATS, ROUTES } from '../../constants'
import { formatTime, getStatusColor, truncateText } from '../../utils'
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

  const getStatusColorForSolution = (status) => {
    return getStatusColor(status, STATUS_COLORS, STATUS_COLORS.default)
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
                    to={ROUTES.PROBLEM_DETAIL(solution.problem_id)}
                    className="solution-link"
                  >
                    Problem #{solution.problem_id}
                  </Link>
                )}
                <span className="solution-date">
                  {format(
                    new Date(solution.submitted_at),
                    TIME_FORMATS.LONG
                  )}
                </span>
              </div>
              <span
                className="solution-status"
                style={{ color: getStatusColorForSolution(solution.status) }}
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
                {truncateText(solution.error_message, 200)}
              </div>
            )}
            <div className="solution-code-preview">
              <pre>
                {truncateText(solution.code, 150)}
              </pre>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default SolutionsHistory

