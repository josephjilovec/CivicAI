'use client'

import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function TrendsChart() {
  const [data, setData] = useState([])

  useEffect(() => {
    fetchTrends()
  }, [])

  const fetchTrends = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/dashboard/trends?metric=anomalies&days=30')
      const result = await response.json()
      
      // Transform data for chart
      if (result.trends && result.trends.dates) {
        const chartData = result.trends.dates.map((date: string, index: number) => ({
          date: new Date(date).toLocaleDateString(),
          anomalies: result.trends.counts[index] || 0,
        }))
        setData(chartData)
      }
    } catch (error) {
      console.error('Error fetching trends:', error)
      // Use sample data if API fails
      setData([
        { date: '2024-01-01', anomalies: 12 },
        { date: '2024-01-02', anomalies: 15 },
        { date: '2024-01-03', anomalies: 8 },
        { date: '2024-01-04', anomalies: 20 },
        { date: '2024-01-05', anomalies: 18 },
      ])
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">Anomaly Trends</h2>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="anomalies" stroke="#0ea5e9" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

