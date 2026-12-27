'use client'

import { useState } from 'react'
import Navigation from '@/components/Navigation'

export default function CitizenPortal() {
  const [formData, setFormData] = useState({
    report_type: '',
    description: '',
    entity_type: '',
    entity_id: '',
    anonymous: true,
  })
  const [submitted, setSubmitted] = useState(false)
  const [failed, setFailed] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setFailed(false)
    setSubmitted(false)
    
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/governance/citizen-report`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      })
      
      if (!response.ok) throw new Error("Unable to save")
      if (response.ok) {
        setSubmitted(true)
        setFormData({
          report_type: '',
          description: '',
          entity_type: '',
          entity_id: '',
          anonymous: true,
        })
      }
    } catch (error) {
      console.error('Error submitting report:', error)
      setFailed(true)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-2xl mx-auto">
          <h1 className="text-3xl font-bold mb-6">Citizen Reporting Portal</h1>
          
          <p className="mb-4 text-sm text-gray-600">Local research record only. Do not enter private or sensitive information. The anonymous checkbox is not an anonymity guarantee.</p>
          {failed && <p role="alert">Could not save report. Check the API connection.</p>}
          {submitted ? (
            <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded mb-4">
              Report saved in the local database. It has not been sent to an agency or verified.
            </div>
          ) : null}

          <div className="bg-white rounded-lg shadow p-6">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Report Type
                </label>
                <select
                  value={formData.report_type}
                  onChange={(e) => setFormData({ ...formData, report_type: e.target.value })}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  required
                >
                  <option value="">Select type...</option>
                  <option value="misconduct">Misconduct</option>
                  <option value="anomaly">Anomaly</option>
                  <option value="abuse">Abuse</option>
                  <option value="violation">Violation</option>
                  <option value="other">Other</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Description
                </label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  rows={6}
                  required
                  placeholder="Describe the issue in detail..."
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Entity Type (optional)
                  </label>
                  <select
                    value={formData.entity_type}
                    onChange={(e) => setFormData({ ...formData, entity_type: e.target.value })}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  >
                    <option value="">Select...</option>
                    <option value="officer">Police Officer</option>
                    <option value="judge">Judge</option>
                    <option value="prosecutor">Prosecutor</option>
                    <option value="fbi_agent">FBI Agent</option>
                    <option value="agency">Agency</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Entity ID (optional)
                  </label>
                  <input
                    type="text"
                    value={formData.entity_id}
                    onChange={(e) => setFormData({ ...formData, entity_id: e.target.value })}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="Badge number, ID, etc."
                  />
                </div>
              </div>

              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="anonymous"
                  checked={formData.anonymous}
                  onChange={(e) => setFormData({ ...formData, anonymous: e.target.checked })}
                  className="mr-2"
                />
                <label htmlFor="anonymous" className="text-sm text-gray-700">
                  Submit anonymously
                </label>
              </div>

              <button
                type="submit"
                className="w-full bg-primary-600 text-white py-2 px-4 rounded-md hover:bg-primary-700 transition"
              >
                Submit Report
              </button>
            </form>
          </div>

          <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h3 className="font-semibold text-blue-900 mb-2">About Citizen Reports</h3>
            <p className="text-sm text-blue-800">
              All reports are logged in our immutable audit system and reviewed by the oversight council.
              Anonymous reports are protected and cannot be traced back to you.
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}

