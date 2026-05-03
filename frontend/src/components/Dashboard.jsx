import { useState, useEffect } from 'react'
import { getHealthSummary, syncGarmin } from '../services/api'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadSummary()
  }, [])

  const loadSummary = async () => {
    try {
      setLoading(true)
      const response = await getHealthSummary()
      setSummary(response.data)
      setError(null)
    } catch (err) {
      setError('Failed to load health summary')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSync = async () => {
    try {
      setSyncing(true)
      await syncGarmin(7)
      await loadSummary()
      setError(null)
    } catch (err) {
      setError('Failed to sync Garmin data')
      console.error(err)
    } finally {
      setSyncing(false)
    }
  }

  if (loading) return <div className="loading">Loading health data...</div>

  const weekly = summary?.weekly
  const today = summary?.today

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Health Dashboard</h1>
        <button onClick={handleSync} disabled={syncing} className="sync-btn">
          {syncing ? 'Syncing...' : 'Sync Garmin Data'}
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="dashboard-grid">
        {weekly && (
          <>
            <div className="card">
              <h3>Weekly Summary</h3>
              <div className="metric">
                <span className="label">Workouts</span>
                <span className="value">{weekly.total_workouts}</span>
              </div>
              <div className="metric">
                <span className="label">Calories Burned</span>
                <span className="value">{weekly.total_calories.toFixed(0)}</span>
              </div>
            </div>

            <div className="card">
              <h3>Sleep</h3>
              <div className="metric">
                <span className="label">Avg Duration</span>
                <span className="value">{weekly.avg_sleep_hours}h</span>
              </div>
            </div>

            <div className="card">
              <h3>Fatigue & Stress</h3>
              <div className="metric">
                <span className="label">Avg Fatigue</span>
                <span className="value">{weekly.avg_fatigue_score.toFixed(1)}/10</span>
              </div>
              <div className="metric">
                <span className="label">Avg Stress</span>
                <span className="value">{weekly.avg_stress_level.toFixed(0)}/100</span>
              </div>
            </div>
          </>
        )}

        {today && (
          <div className="card">
            <h3>Today</h3>
            <div className="metric">
              <span className="label">Workouts</span>
              <span className="value">{today.workouts?.length || 0}</span>
            </div>
            {today.sleep && (
              <div className="metric">
                <span className="label">Sleep</span>
                <span className="value">{today.sleep.duration_hours}h</span>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="chart-container">
        <h3>Weekly Trends</h3>
        {weekly && (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={[{
              name: 'This Week',
              workouts: weekly.total_workouts,
              calories: weekly.total_calories / 1000
            }]}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="workouts" fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  )
}
