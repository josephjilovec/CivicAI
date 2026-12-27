'use client'

import { useEffect, useState } from 'react'

interface RiskIndicator {
  id: string
  entity_type: string
  name: string
  risk_score: number
  integrity_score: number
  jurisdiction: string
}

export default function RiskIndicators() {
  const [indicators, setIndicators] = useState<RiskIndicator[]>([])

  const [failed, setFailed] = useState(false)

  useEffect(() => {
    fetchIndicators()
  }, [])

  const fetchIndicators = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/dashboard/risk-indicators?threshold=0.7&limit=10`)
      if (!response.ok) throw new Error("API unavailable")
      const data = await response.json()
      setIndicators(data || [])
    } catch (error) {
      setFailed(true)
      console.error('Error fetching risk indicators:', error)
    }
  }

  const getRiskColor = (score: number) => {
    if (score >= 0.8) return 'bg-red-500'
    if (score >= 0.6) return 'bg-orange-500'
    return 'bg-yellow-500'
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">High-Risk Entities</h2>
      {failed && <p role="alert">Data unavailable: check the API connection.</p>}
      <div className="space-y-3">
        {indicators.length === 0 ? (
          <p className="text-gray-500 text-center py-4">No high-risk entities found</p>
        ) : (
          indicators.map((indicator) => (
            <div key={indicator.id} className="border rounded-lg p-4">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <h3 className="font-semibold text-gray-900">{indicator.name}</h3>
                  <p className="text-sm text-gray-600">
                    {indicator.entity_type} • {indicator.jurisdiction}
                  </p>
                </div>
                <div className="text-right">
                  <div className={`inline-block px-3 py-1 rounded text-white text-sm font-semibold ${getRiskColor(indicator.risk_score)}`}>
                    {(indicator.risk_score * 100).toFixed(0)}% Risk
                  </div>
                </div>
              </div>
              <div className="mt-2">
                <div className="flex justify-between text-sm mb-1">
                  <span>Integrity Score</span>
                  <span>{(indicator.integrity_score * 100).toFixed(0)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-blue-600 h-2 rounded-full"
                    style={{ width: `${indicator.integrity_score * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

