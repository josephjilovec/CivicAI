'use client'

import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function TrendsChart() {
  const [data, setData] = useState<{date: string; anomalies: number}[]>([])
  const [errorMessage, setErrorMessage] = useState("")

  useEffect(() => {
    fetchTrends()
  }, [])

  const fetchTrends = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/dashboard/trends?metric=anomalies&days=30`)
      const result = await response.json()
      
      if (!response.ok) throw new Error("API failed");
      const chartData = Object.entries(result.trends || {}).sort(([a], [b]) => a.localeCompare(b)).map(([date, count]) => ({date, anomalies: Number(count)}));
      setData(chartData);
    } catch (error) {
      console.error('Error fetching trends:', error)
      setData([])
      setErrorMessage("Trend data is unavailable. Check the API connection.")
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">Anomaly Trends</h2>
      {errorMessage ? <p role="alert">{errorMessage}</p> : data.length === 0 ? <p>No recorded anomalies in this period.</p> : <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="anomalies" stroke="#0ea5e9" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>}
    </div>
  )
}

