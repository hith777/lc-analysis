import React, { useState, useEffect } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  LineChart,
  Line,
} from 'recharts'
import { analysisAPI } from '../services/api'
import LoadingSpinner from '../components/LoadingSpinner/LoadingSpinner'
import './Analytics.css'

function Analytics() {
  const [conceptGaps, setConceptGaps] = useState([])
  const [patterns, setPatterns] = useState([])
  const [performance, setPerformance] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchAnalytics()
  }, [])

  const fetchAnalytics = async () => {
    try {
      setLoading(true)
      setError(null)

      const [gapsData, patternsData, performanceData] = await Promise.all([
        analysisAPI.getConceptGaps(),
        analysisAPI.getPatterns(),
        analysisAPI.getPerformance(),
      ])

      setConceptGaps(gapsData)
      setPatterns(patternsData)
      setPerformance(performanceData)
    } catch (err) {
      setError('Failed to fetch analytics data')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const prepareConceptGapsData = () => {
    return conceptGaps
      .map((gap) => ({
        concept: gap.concept_type?.replace(/_/g, ' ') || '',
        gapScore: (gap.gap_score * 100).toFixed(1),
      }))
      .sort((a, b) => parseFloat(b.gapScore) - parseFloat(a.gapScore))
      .slice(0, 10)
  }

  const preparePatternsData = () => {
    return patterns
      .map((pattern) => ({
        pattern: pattern.pattern_type?.replace(/_/g, ' ') || '',
        frequency: pattern.frequency || 0,
      }))
      .sort((a, b) => b.frequency - a.frequency)
      .slice(0, 8)
  }

  const preparePerformanceData = () => {
    return Object.entries(performance).map(([concept, data]) => ({
      concept: concept.replace(/_/g, ' '),
      successRate: ((data.success_rate || 0) * 100).toFixed(1),
      avgTime: Math.round(data.avg_time_seconds || 0),
      problemsSolved: data.solved || 0,
    }))
  }

  const prepareRadarData = () => {
    return conceptGaps.map((gap) => ({
      concept: gap.concept_type?.replace(/_/g, ' ').substring(0, 10) || '',
      strength: ((1 - gap.gap_score) * 100).toFixed(0),
    }))
  }

  if (loading) {
    return <LoadingSpinner message="Loading analytics..." />
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  const conceptGapsData = prepareConceptGapsData()
  const patternsData = preparePatternsData()
  const performanceData = preparePerformanceData()
  const radarData = prepareRadarData()

  return (
    <div className="analytics">
      <h1>Analytics Dashboard</h1>

      <div className="analytics-grid">
        <div className="chart-card">
          <h2>Concept Gaps (Top 10)</h2>
          <p className="chart-description">
            Higher scores indicate areas needing more practice
          </p>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={conceptGapsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="concept"
                angle={-45}
                textAnchor="end"
                height={100}
              />
              <YAxis />
              <Tooltip />
              <Bar dataKey="gapScore" fill="#e74c3c" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card">
          <h2>Mistake Patterns</h2>
          <p className="chart-description">
            Most common mistake patterns detected
          </p>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={patternsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="pattern"
                angle={-45}
                textAnchor="end"
                height={100}
              />
              <YAxis />
              <Tooltip />
              <Bar dataKey="frequency" fill="#3498db" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card full-width">
          <h2>Performance by Concept</h2>
          <p className="chart-description">
            Success rate and average solving time per concept
          </p>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={performanceData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="concept"
                angle={-45}
                textAnchor="end"
                height={100}
              />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Legend />
              <Line
                yAxisId="left"
                type="monotone"
                dataKey="successRate"
                stroke="#2ecc71"
                name="Success Rate %"
              />
              <Line
                yAxisId="right"
                type="monotone"
                dataKey="avgTime"
                stroke="#e67e22"
                name="Avg Time (seconds)"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {radarData.length > 0 && (
          <div className="chart-card full-width">
            <h2>Concept Strength Radar</h2>
            <p className="chart-description">
              Higher values indicate stronger performance (inverse of gap score)
            </p>
            <ResponsiveContainer width="100%" height={400}>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="concept" />
                <PolarRadiusAxis angle={90} domain={[0, 100]} />
                <Radar
                  name="Strength"
                  dataKey="strength"
                  stroke="#9b59b6"
                  fill="#9b59b6"
                  fillOpacity={0.6}
                />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        )}

        <div className="stats-card">
          <h2>Quick Stats</h2>
          <div className="stats-grid">
            <div className="stat-item">
              <div className="stat-value">{conceptGaps.length}</div>
              <div className="stat-label">Concepts Tracked</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{patterns.length}</div>
              <div className="stat-label">Patterns Detected</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">
                {Object.keys(performance).length}
              </div>
              <div className="stat-label">Concepts with Data</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Analytics
