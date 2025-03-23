import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { problemsAPI } from '../services/api'
import { CONCEPT_TYPES, DIFFICULTY_LEVELS } from '../constants'
import LoadingSpinner from '../components/LoadingSpinner/LoadingSpinner'
import './AddProblem.css'

function AddProblem() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    difficulty: 'easy',
    concept_type: 'array',
    tags: '',
    test_cases: '',
    constraints: '',
    examples: '',
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    try {
      // Convert tags string to array (comma-separated)
      const tagsArray = formData.tags
        .split(',')
        .map((tag) => tag.trim())
        .filter((tag) => tag.length > 0)

      // Validate and parse test_cases if provided
      let testCasesValue = formData.test_cases.trim() || null
      if (testCasesValue) {
        try {
          // Try to parse as JSON to validate format
          JSON.parse(testCasesValue)
          // If parsing succeeds, keep it as is
        } catch (jsonError) {
          setError(`Invalid JSON format in test cases: ${jsonError.message}`)
          setLoading(false)
          return
        }
      }

      const problemData = {
        title: formData.title.trim(),
        description: formData.description.trim(),
        difficulty: formData.difficulty,
        concept_type: formData.concept_type,
        tags: tagsArray,
        test_cases: testCasesValue,
        constraints: formData.constraints.trim() || null,
        examples: formData.examples.trim() || null,
      }

      const response = await problemsAPI.create(problemData)
      // Redirect to the newly created problem
      navigate(`/problems/${response.id}`)
    } catch (err) {
      setError(
        err.response?.data?.detail || err.message || 'Failed to create problem'
      )
      console.error('Error creating problem:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <LoadingSpinner message="Creating problem..." />
  }

  return (
    <div className="add-problem">
      <div className="add-problem-header">
        <h1>Add New Problem</h1>
        <button
          className="btn-secondary"
          onClick={() => navigate('/')}
        >
          Cancel
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      <form onSubmit={handleSubmit} className="problem-form">
        <div className="form-group">
          <label htmlFor="title">
            Title <span className="required">*</span>
          </label>
          <input
            type="text"
            id="title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            required
            placeholder="e.g., Two Sum"
          />
        </div>

        <div className="form-group">
          <label htmlFor="description">
            Description <span className="required">*</span>
          </label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            required
            rows="10"
            placeholder="Problem description..."
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="difficulty">
              Difficulty <span className="required">*</span>
            </label>
            <select
              id="difficulty"
              name="difficulty"
              value={formData.difficulty}
              onChange={handleChange}
              required
            >
              {DIFFICULTY_LEVELS.map((level) => (
                <option key={level} value={level}>
                  {level.charAt(0).toUpperCase() + level.slice(1)}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="concept_type">
              Concept Type <span className="required">*</span>
            </label>
            <select
              id="concept_type"
              name="concept_type"
              value={formData.concept_type}
              onChange={handleChange}
              required
            >
              {Object.entries(CONCEPT_TYPES).map(([key, value]) => (
                <option key={key} value={key}>
                  {value}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="tags">Tags (comma-separated)</label>
          <input
            type="text"
            id="tags"
            name="tags"
            value={formData.tags}
            onChange={handleChange}
            placeholder="e.g., array, hash table, two pointers"
          />
        </div>

        <div className="form-group">
          <label htmlFor="constraints">Constraints</label>
          <textarea
            id="constraints"
            name="constraints"
            value={formData.constraints}
            onChange={handleChange}
            rows="4"
            placeholder="e.g., 2 ≤ nums.length ≤ 10^4"
          />
        </div>

        <div className="form-group">
          <label htmlFor="examples">Examples</label>
          <textarea
            id="examples"
            name="examples"
            value={formData.examples}
            onChange={handleChange}
            rows="6"
            placeholder="Example input/output..."
          />
        </div>

        <div className="form-group">
          <label htmlFor="test_cases">Test Cases (JSON format)</label>
          <textarea
            id="test_cases"
            name="test_cases"
            value={formData.test_cases}
            onChange={handleChange}
            rows="12"
            placeholder={`Example format:
[
  {
    "input": {"nums": [2, 7, 11, 15], "target": 9},
    "output": [0, 1]
  },
  {
    "input": {"nums": [3, 2, 4], "target": 6},
    "output": [1, 2]
  }
]

Note: Use "output" or "expected" field for the expected result`}
          />
          <small className="form-help-text">
            Test cases should be a JSON array. Each test case should have an "input" object and an "output" (or "expected") value.
          </small>
        </div>

        <div className="form-actions">
          <button type="submit" className="btn-primary">
            Create Problem
          </button>
          <button
            type="button"
            className="btn-secondary"
            onClick={() => navigate('/')}
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}

export default AddProblem

