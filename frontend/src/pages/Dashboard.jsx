import React, { useState } from 'react'
import ProblemBrowser from '../components/ProblemBrowser/ProblemBrowser'
import SolutionsHistory from '../components/SolutionsHistory/SolutionsHistory'
import './Dashboard.css'

function Dashboard() {
  const [activeTab, setActiveTab] = useState('problems')

  return (
    <div className="dashboard">
      <h1>Dashboard</h1>
      <div className="dashboard-tabs">
        <button
          className={activeTab === 'problems' ? 'active' : ''}
          onClick={() => setActiveTab('problems')}
        >
          Problems
        </button>
        <button
          className={activeTab === 'solutions' ? 'active' : ''}
          onClick={() => setActiveTab('solutions')}
        >
          My Solutions
        </button>
      </div>
      <div className="dashboard-content">
        {activeTab === 'problems' ? (
          <ProblemBrowser />
        ) : (
          <SolutionsHistory />
        )}
      </div>
    </div>
  )
}

export default Dashboard

