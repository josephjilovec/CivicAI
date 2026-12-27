'use client'

import { useEffect, useState } from 'react'

interface Activity {
  type: string
  description: string
  timestamp: string
  severity?: number
}

export default function RecentActivity() {
  const [activities, setActivities] = useState<Activity[]>([])

  const [failed, setFailed] = useState(false)

  useEffect(() => {
    fetchRecentActivity()
  }, [])

  const fetchRecentActivity = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/dashboard/recent-activity?limit=10`)
      if (!response.ok) throw new Error("API unavailable")
      const data = await response.json()
      setActivities(data || [])
    } catch (error) {
      setFailed(true)
      console.error('Error fetching recent activity:', error)
    }
  }

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'audit_log':
        return '📋'
      case 'incident':
        return '⚠️'
      default:
        return '📝'
    }
  }

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp)
    return date.toLocaleString()
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">Recent Activity</h2>
      {failed && <p role="alert">Data unavailable: check the API connection.</p>}
      <div className="space-y-3">
        {activities.length === 0 ? (
          <p className="text-gray-500 text-center py-4">No recent activity</p>
        ) : (
          activities.map((activity, index) => (
            <div key={index} className="border-l-4 border-primary-500 pl-4 py-2">
              <div className="flex items-start">
                <span className="text-2xl mr-3">{getActivityIcon(activity.type)}</span>
                <div className="flex-1">
                  <p className="text-gray-900">{activity.description}</p>
                  <div className="flex justify-between items-center mt-1">
                    <span className="text-xs text-gray-500">
                      {formatTimestamp(activity.timestamp)}
                    </span>
                    {activity.severity && (
                      <span className="text-xs px-2 py-1 bg-red-100 text-red-800 rounded">
                        Severity: {(activity.severity * 100).toFixed(0)}%
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

