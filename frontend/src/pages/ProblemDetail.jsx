import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import { problemsAPI, solutionsAPI } from '../services/api'
import TimeTracker from '../components/TimeTracker/TimeTracker'
import SolutionExplanation from '../components/SolutionExplanation/SolutionExplanation'
import LoadingSpinner from '../components/LoadingSpinner/LoadingSpinner'
import { DIFFICULTY_COLORS, STATUS_COLORS, EDITOR_DEFAULTS } from '../constants'
import { getStatusColor } from '../utils'
import './ProblemDetail.css'

// Component to display test case results
function TestCaseResults({ executionResult }) {
  let testResults = []
  
  try {
    // execution_result is stored as JSON string in the database
    const parsed = typeof executionResult === 'string' 
      ? JSON.parse(executionResult) 
      : executionResult
    
    // Check if we have results array
    if (parsed.results && Array.isArray(parsed.results)) {
      testResults = parsed.results
    } else if (parsed.passed !== undefined) {
      // If we just have pass/fail counts, show summary
      return (
        <div className="test-summary">
          <p>
            <strong>Test Results:</strong> {parsed.passed || 0} / {parsed.total || 0} test cases passed
          </p>
        </div>
      )
    }
  } catch (err) {
    console.error('Error parsing execution result:', err)
    return null
  }
  
  if (testResults.length === 0) {
    return null
  }
  
  return (
    <div className="test-cases-results">
      <h4>Test Case Results:</h4>
      <div className="test-cases-list">
        {testResults.map((result, idx) => (
          <div 
            key={idx} 
            className={`test-case-item ${result.passed ? 'passed' : 'failed'}`}
          >
            <div className="test-case-header">
              <strong>Test Case {result.test_case || idx + 1}:</strong>
              <span className={`test-status ${result.passed ? 'passed' : 'failed'}`}>
                {result.passed ? '✓ PASSED' : '✗ FAILED'}
              </span>
            </div>
            
            <div className="test-case-details">
              <div className="test-detail-row">
                <span className="test-label">Input:</span>
                <pre className="test-value">{JSON.stringify(result.input, null, 2)}</pre>
              </div>
              
              <div className="test-detail-row">
                <span className="test-label">Expected:</span>
                <pre className="test-value expected">{JSON.stringify(result.expected, null, 2)}</pre>
              </div>
              
              <div className="test-detail-row">
                <span className="test-label">Your Output:</span>
                <pre className={`test-value ${result.passed ? 'passed' : 'failed'}`}>
                  {JSON.stringify(result.actual, null, 2)}
                </pre>
              </div>
              
              {result.error && (
                <div className="test-detail-row">
                  <span className="test-label">Error:</span>
                  <pre className="test-value error">{result.error}</pre>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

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
  }, [id])

  useEffect(() => {
    // Generate code template when problem is loaded
    if (problem) {
      const template = generateCodeTemplate(problem)
      setCode(template)
    }
  }, [problem])

  const generateCodeTemplate = (problem) => {
    let params = []
    
    try {
      // Try to parse test_cases or examples to extract parameter names
      let testCasesData = null
      
      // Try test_cases first (more structured)
      if (problem.test_cases) {
        try {
          testCasesData = JSON.parse(problem.test_cases)
        } catch {
          // Try to extract JSON array from text
          const jsonMatch = problem.test_cases.match(/\[[\s\S]*\]/)
          if (jsonMatch) {
            testCasesData = JSON.parse(jsonMatch[0])
          }
        }
      }
      
      // Fallback to examples if test_cases not available
      if (!testCasesData && problem.examples) {
        try {
          testCasesData = JSON.parse(problem.examples)
        } catch {
          // Try to extract JSON array from text
          const jsonMatch = problem.examples.match(/\[[\s\S]*\]/)
          if (jsonMatch) {
            testCasesData = JSON.parse(jsonMatch[0])
          }
        }
      }
      
      // Extract parameters from parsed data
      if (testCasesData) {
        // Handle array of test cases
        if (Array.isArray(testCasesData) && testCasesData.length > 0) {
          const firstCase = testCasesData[0]
          
          // Format: { "input": { "param1": value, "param2": value }, "output": ... }
          if (firstCase.input && typeof firstCase.input === 'object' && !Array.isArray(firstCase.input)) {
            params = Object.keys(firstCase.input)
          }
          // Format: { "input": [value1, value2], "output": ... }
          else if (firstCase.input && Array.isArray(firstCase.input)) {
            // Can't determine param names from array, need to use generic
            params = []
          }
          // Direct format: { "param1": value, "param2": value, "output": ... }
          else {
            // Check if it's a direct object with keys (excluding output/expected)
            const excludeKeys = ['output', 'expected', 'result']
            const keys = Object.keys(firstCase).filter(k => !excludeKeys.includes(k.toLowerCase()))
            if (keys.length > 0) {
              params = keys
            }
          }
        }
        // Handle single test case object (not in array)
        else if (typeof testCasesData === 'object' && !Array.isArray(testCasesData)) {
          if (testCasesData.input && typeof testCasesData.input === 'object' && !Array.isArray(testCasesData.input)) {
            params = Object.keys(testCasesData.input)
          }
        }
      }
      
      // If still no params, try to infer from description text
      if (params.length === 0 && problem.description) {
        const desc = problem.description.toLowerCase()
        
        // Look for common parameter patterns in the description
        if (desc.match(/\b(array|list|nums)\b/)) {
          if (desc.match(/\btarget\b/)) {
            params = ['nums', 'target']
          } else {
            params = ['nums']
          }
        } else if (desc.match(/\bstring\b/)) {
          params = ['s']
        } else if (desc.match(/\b(head|linked list)\b/)) {
          params = ['head']
        } else if (desc.match(/\b(root|tree|node)\b/)) {
          params = ['root']
        } else if (desc.match(/\b(matrix|grid)\b/)) {
          params = ['grid']
        }
      }
      
      // Last resort: if we couldn't extract parameters, check the input format
      // and use appropriate generic parameters
      if (params.length === 0) {
        // Check if we have any test case data to determine input format
        if (testCasesData) {
          const firstCase = Array.isArray(testCasesData) ? testCasesData[0] : testCasesData
          if (firstCase?.input) {
            // If input exists but is an array, we can't determine param names
            // Use *args for positional arguments
            params = ['*args']
          } else {
            // If no input structure found, use **kwargs to accept any keyword arguments
            params = ['**kwargs']
          }
        } else {
          // No test case data at all - use **kwargs as it's most flexible
          params = ['**kwargs']
        }
      }
    } catch (err) {
      console.warn('Error generating code template:', err)
      // On any error, use generic parameters
      params = ['*args', '**kwargs']
    }
    
    // Generate function signature with clear template
    const paramString = params.join(', ')
    return `def solve(${paramString}):\n    # Write your solution here\n    # Make sure all code is indented with 4 spaces (same level as this comment)\n    pass\n`
  }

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
        time_spent_seconds: parseFloat(elapsedTime) || 0.0,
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
                color: DIFFICULTY_COLORS[problem.difficulty?.toLowerCase()] || '#666',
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
              defaultLanguage={EDITOR_DEFAULTS.language}
              value={code}
              onChange={(value) => setCode(value || '')}
              theme={EDITOR_DEFAULTS.theme}
              options={{
                minimap: { enabled: EDITOR_DEFAULTS.minimap },
                fontSize: EDITOR_DEFAULTS.fontSize,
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
                style={{ borderColor: getStatusColor(solutionResult.status, STATUS_COLORS) }}
              >
                <div className="result-header">
                  <strong>Status: </strong>
                  <span
                    style={{ color: getStatusColor(solutionResult.status, STATUS_COLORS) }}
                  >
                    {solutionResult.status?.toUpperCase()}
                  </span>
                </div>
                {solutionResult.error_message && (
                  <div className="error-details">
                    {solutionResult.error_message}
                  </div>
                )}
                
                {/* Display test case results if available */}
                {solutionResult.execution_result && (
                  <TestCaseResults executionResult={solutionResult.execution_result} />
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
