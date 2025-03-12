import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import { problemsAPI, solutionsAPI } from '../services/api'
import TimeTracker from '../components/TimeTracker/TimeTracker'
import SolutionExplanation from '../components/SolutionExplanation/SolutionExplanation'
import LoadingSpinner from '../components/LoadingSpinner/LoadingSpinner'
import './ProblemDetail.css'

function ProblemDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [problem, setProblem] = useState(null)
  const [code, setCode] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)
  const [solutionResult, setSolutionResult] = useState(null)
  const [timeSpent, setTimeSpent] = useState(0)

  useEffect(() => {
    fetchProblem()
    // Initialize code template
    setCode('def solve():\n    pass\n')
  }, [id])

  const fetchProblem = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await problemsAPI.getById(id)
      setProblem(data)
    } catch (err) {
      setError('Failed to fetch problem')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async () => {
    if (!code.trim()) {
      setError('Please write some code before submitting')
      return
    }

    try {
      setSubmitting(true)
      setError(null)
      setSolutionResult(null)

      // Get elapsed time from TimeTracker
      const elapsedTime = TimeTracker.getElapsed(parseInt(id)) || timeSpent || 0
      
      // Stop the timer
      TimeTracker.stop(parseInt(id))

      const result = await solutionsAPI.submit({
        problem_id: parseInt(id),
        code: code,
        language: 'python',
        time_spent_seconds: elapsedTime,
      })

      setSolutionResult(result)
      
      if (result.status === 'solved') {
        // Navigate to analytics or show success message
        setTimeout(() => {
          navigate('/')
        }, 2000)
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit solution')
      console.error(err)
    } finally {
      setSubmitting(false)
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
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

  if (loading) {
    return <LoadingSpinner message="Loading problem..." />
  }

  if (error && !problem) {
    return <div className="error">{error}</div>
  }

  if (!problem) {
    return <div className="error">Problem not found</div>
  }

  return (
    <div className="problem-detail">
      <div className="problem-content">
        <div className="problem-info">
          <div className="problem-header">
            <h1>{problem.title}</h1>
            <span
              className="difficulty-badge"
              style={{
                color:
                  problem.difficulty === 'easy'
                    ? '#4caf50'
                    : problem.difficulty === 'medium'
                    ? '#ff9800'
                    : '#f44336',
              }}
            >
              {problem.difficulty}
            </span>
          </div>

          <div className="problem-description">
            <h2>Description</h2>
            <p>{problem.description}</p>
          </div>

          {problem.examples && (
            <div className="problem-examples">
              <h2>Examples</h2>
              <pre>{problem.examples}</pre>
            </div>
          )}

          {problem.constraints && (
            <div className="problem-constraints">
              <h2>Constraints</h2>
              <pre>{problem.constraints}</pre>
            </div>
          )}
        </div>

        <div className="editor-section">
          <div className="editor-header">
            <h2>Your Solution</h2>
            <TimeTracker 
              problemId={parseInt(id)} 
              onTimeUpdate={setTimeSpent}
            />
          </div>

          <div className="editor-container">
            <Editor
              height="500px"
              defaultLanguage="python"
              value={code}
              onChange={(value) => setCode(value || '')}
              theme="vs-dark"
              options={{
                minimap: { enabled: false },
                fontSize: 14,
                lineNumbers: 'on',
                roundedSelection: false,
                scrollBeyondLastLine: false,
                readOnly: false,
              }}
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          {solutionResult && (
            <>
              <div
                className="solution-result"
                style={{ borderColor: getStatusColor(solutionResult.status) }}
              >
                <div className="result-header">
                  <strong>Status: </strong>
                  <span
                    style={{ color: getStatusColor(solutionResult.status) }}
                  >
                    {solutionResult.status?.toUpperCase()}
                  </span>
                </div>
                {solutionResult.error_message && (
                  <div className="error-details">
                    {solutionResult.error_message}
                  </div>
                )}
              </div>
              {solutionResult.id && (
                <SolutionExplanation solutionId={solutionResult.id} />
              )}
            </>
          )}

          <div className="editor-actions">
            <button
              onClick={handleSubmit}
              disabled={submitting || !code.trim()}
              className="submit-button"
            >
              {submitting ? 'Submitting...' : 'Submit Solution'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ProblemDetail
