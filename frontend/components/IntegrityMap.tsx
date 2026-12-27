'use client'

import { useEffect, useState } from 'react'

interface JurisdictionData {
  average_integrity: number
  average_risk: number
  count: number
}

export default function IntegrityMap() {
  const [mapData, setMapData] = useState<Record<string, JurisdictionData>>({})

  const [failed, setFailed] = useState(false)

  useEffect(() => {
    fetchIntegrityMap()
  }, [])

  const fetchIntegrityMap = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/dashboard/integrity-map`)
      if (!response.ok) throw new Error("API unavailable")
      const data = await response.json()
      setMapData(data.jurisdictions || {})
    } catch (error) {
      setFailed(true)
      console.error('Error fetching integrity map:', error)
    }
  }

  const getIntegrityColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600 bg-green-100'
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-100'
    return 'text-red-600 bg-red-100'
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">Integrity by Jurisdiction</h2>
      {failed && <p role="alert">Data unavailable: check the API connection.</p>}
      <div className="space-y-3">
        {Object.keys(mapData).length === 0 ? (
          <p className="text-gray-500 text-center py-4">No jurisdiction data available</p>
        ) : (
          Object.entries(mapData).map(([jurisdiction, data]) => (
            <div key={jurisdiction} className="border rounded-lg p-4">
              <div className="flex justify-between items-center mb-2">
                <h3 className="font-semibold text-gray-900">{jurisdiction}</h3>
                <span className="text-sm text-gray-600">{data.count} entities</span>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <div className="text-sm text-gray-600 mb-1">Average Integrity</div>
                  <div className={`px-3 py-2 rounded font-semibold ${getIntegrityColor(data.average_integrity)}`}>
                    {(data.average_integrity * 100).toFixed(1)}%
                  </div>
                </div>
                <div>
                  <div className="text-sm text-gray-600 mb-1">Average Risk</div>
                  <div className={`px-3 py-2 rounded font-semibold ${getIntegrityColor(1 - data.average_risk)}`}>
                    {(data.average_risk * 100).toFixed(1)}%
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

