'use client'

import { useEffect, useState } from 'react'
import Navigation from '@/components/Navigation'

interface AuditLog {
  id: string
  ai_system: string
  action_type: string
  action_description: string
  timestamp: string
}

interface AISystem {
  id: string
  system_name: string
  system_type: string
  status: string
}

export default function GovernancePage() {
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([])
  const [aiSystems, setAiSystems] = useState<AISystem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const [logsRes, systemsRes] = await Promise.all([
        fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/governance/audit-logs?limit=50`),
        fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/governance/ai-systems`),
      ])

      const logs = await logsRes.json()
      const systems = await systemsRes.json()

      setAuditLogs(logs || [])
      setAiSystems(systems || [])
    } catch (error) {
      console.error('Error fetching governance data:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-6">AI Governance & Oversight</h1>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">Monitored AI Systems</h2>
            {loading ? (
              <p>Loading...</p>
            ) : (
              <div className="space-y-3">
                {aiSystems.map((system) => (
                  <div key={system.id} className="border rounded-lg p-4">
                    <div className="flex justify-between items-start">
                      <div>
                        <h3 className="font-semibold">{system.system_name}</h3>
                        <p className="text-sm text-gray-600">{system.system_type}</p>
                      </div>
                      <span className={`px-3 py-1 rounded text-sm ${
                        system.status === 'active' ? 'bg-green-100 text-green-800' :
                        system.status === 'suspended' ? 'bg-red-100 text-red-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {system.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">Recent Audit Logs</h2>
            {loading ? (
              <p>Loading...</p>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {auditLogs.length === 0 ? (
                  <p className="text-gray-500">No audit logs available</p>
                ) : (
                  auditLogs.map((log) => (
                    <div key={log.id} className="border-l-4 border-primary-500 pl-4 py-2">
                      <div className="flex justify-between items-start">
                        <div>
                          <p className="font-medium text-gray-900">{log.action_description}</p>
                          <p className="text-sm text-gray-600">{log.ai_system} • {log.action_type}</p>
                        </div>
                        <span className="text-xs text-gray-500">
                          {new Date(log.timestamp).toLocaleString()}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}

