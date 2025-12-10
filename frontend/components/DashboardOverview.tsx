'use client'

interface OverviewData {
  total_entities?: number
  total_anomalies?: number
  total_patterns?: number
  total_incidents?: number
  high_risk_entities?: number
}

export default function DashboardOverview({ data }: { data: OverviewData | null }) {
  const stats = [
    {
      label: 'Total Entities',
      value: data?.total_entities || 0,
      color: 'bg-blue-500',
    },
    {
      label: 'Anomalies Detected',
      value: data?.total_anomalies || 0,
      color: 'bg-yellow-500',
    },
    {
      label: 'Patterns Found',
      value: data?.total_patterns || 0,
      color: 'bg-green-500',
    },
    {
      label: 'Flagged Incidents',
      value: data?.total_incidents || 0,
      color: 'bg-red-500',
    },
    {
      label: 'High Risk Entities',
      value: data?.high_risk_entities || 0,
      color: 'bg-orange-500',
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
      {stats.map((stat, index) => (
        <div
          key={index}
          className="bg-white rounded-lg shadow p-6 border-l-4"
          style={{ borderLeftColor: stat.color.replace('bg-', '') }}
        >
          <div className="text-sm font-medium text-gray-600 mb-1">
            {stat.label}
          </div>
          <div className="text-3xl font-bold text-gray-900">
            {stat.value.toLocaleString()}
          </div>
        </div>
      ))}
    </div>
  )
}

