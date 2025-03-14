import React, { useState, useEffect } from 'react'
import { analysisAPI } from '../../services/api'
import { formatPatternType, formatConceptType } from '../../utils'
import './SolutionExplanation.css'

function SolutionExplanation({ solutionId }) {
  const [explanation, setExplanation] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (solutionId) {
      fetchExplanation()
    }
  }, [solutionId])

  const fetchExplanation = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await analysisAPI.getExplanation(solutionId)
      setExplanation(data)
    } catch (err) {
      setError('Failed to fetch explanation')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="explanation-loading">Generating explanation...</div>
  }

  if (error) {
    return <div className="explanation-error">{error}</div>
  }

  if (!explanation) {
    return null
  }

  return (
    <div className="solution-explanation">
      <h3>Analysis & Explanation</h3>
      <div className="explanation-text">{explanation.explanation}</div>

      {explanation.identified_patterns &&
        explanation.identified_patterns.length > 0 && (
          <div className="patterns-section">
            <h4>Identified Patterns:</h4>
            <ul className="patterns-list">
              {explanation.identified_patterns.map((pattern, idx) => (
                <li key={idx}>{formatPatternType(pattern)}</li>
              ))}
            </ul>
          </div>
        )}

      {explanation.suggested_concepts &&
        explanation.suggested_concepts.length > 0 && (
          <div className="concepts-section">
            <h4>Suggested Concepts to Review:</h4>
            <div className="concepts-tags">
              {explanation.suggested_concepts.map((concept, idx) => (
                <span key={idx} className="concept-tag">
                  {formatConceptType(concept)}
                </span>
              ))}
            </div>
          </div>
        )}

      {explanation.complexity_analysis && (
        <div className="complexity-section">
          <h4>Complexity Analysis:</h4>
          <div className="complexity-info">
            <div className="complexity-item">
              <span className="complexity-label">Time:</span>
              <span className="complexity-value">
                {explanation.complexity_analysis.time || 'N/A'}
              </span>
            </div>
            <div className="complexity-item">
              <span className="complexity-label">Space:</span>
              <span className="complexity-value">
                {explanation.complexity_analysis.space || 'N/A'}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default SolutionExplanation

