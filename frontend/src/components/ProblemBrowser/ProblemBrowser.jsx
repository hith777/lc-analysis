import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { problemsAPI } from '../../services/api'
import LoadingSpinner from '../LoadingSpinner/LoadingSpinner'
import { DIFFICULTY_COLORS, CONCEPT_TYPES } from '../../constants'
import './ProblemBrowser.css'

function ProblemBrowser() {
  const [problems, setProblems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState({
    difficulty: '',
    concept_type: '',
    search: '',
  })

  useEffect(() => {
    fetchProblems()
  }, [filters])

  const fetchProblems = async () => {
    try {
      setLoading(true)
      setError(null)
      const params = {}
      if (filters.difficulty) params.difficulty = filters.difficulty
      if (filters.concept_type) params.concept_type = filters.concept_type
      if (filters.search) params.search = filters.search

      const response = await problemsAPI.getAll(params)
      setProblems(response.problems || [])
    } catch (err) {
      setError('Failed to fetch problems')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleFilterChange = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }))
  }

  const getDifficultyColor = (difficulty) => {
    return DIFFICULTY_COLORS[difficulty?.toLowerCase()] || '#666'
  }

  if (loading) {
    return <LoadingSpinner message="Loading problems..." />
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  return (
    <div className="problem-browser">
      <div className="browser-header">
        <div className="browser-title-section">
          <h2>Problems</h2>
          <Link to="/problems/new" className="btn-add-problem">
            + Add Problem
          </Link>
        </div>
        <div className="filters">
          <input
            type="text"
            placeholder="Search problems..."
            value={filters.search}
            onChange={(e) => handleFilterChange('search', e.target.value)}
            className="search-input"
          />
          <select
            value={filters.difficulty}
            onChange={(e) => handleFilterChange('difficulty', e.target.value)}
            className="filter-select"
          >
            <option value="">All Difficulties</option>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
          <select
            value={filters.concept_type}
            onChange={(e) => handleFilterChange('concept_type', e.target.value)}
            className="filter-select"
          >
            <option value="">All Concepts</option>
            <option value="array">Array</option>
            <option value="string">String</option>
            <option value="dp">Dynamic Programming</option>
            <option value="graph">Graph</option>
            <option value="greedy">Greedy</option>
            <option value="binary_search">Binary Search</option>
            <option value="two_pointers">Two Pointers</option>
            <option value="sliding_window">Sliding Window</option>
            <option value="hash_table">Hash Table</option>
          </select>
        </div>
      </div>

      <div className="problems-list">
        {problems.length === 0 ? (
          <div className="no-problems">No problems found</div>
        ) : (
          problems.map((problem) => (
            <Link
              key={problem.id}
              to={`/problems/${problem.id}`}
              className="problem-card"
            >
              <div className="problem-header">
                <h3 className="problem-title">{problem.title}</h3>
                <span
                  className="difficulty-badge"
                  style={{ color: getDifficultyColor(problem.difficulty) }}
                >
                  {problem.difficulty}
                </span>
              </div>
              <div className="problem-meta">
                <span className="concept-tag">
                  {CONCEPT_TYPES[problem.concept_type?.toLowerCase()] || problem.concept_type?.replace(/_/g, ' ')}
                </span>
                {problem.tags && problem.tags.length > 0 && (
                  <div className="tags">
                    {problem.tags.slice(0, 3).map((tag, idx) => (
                      <span key={idx} className="tag">
                        {tag}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </Link>
          ))
        )}
      </div>
    </div>
  )
}

export default ProblemBrowser

