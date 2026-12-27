'use client'

import { useEffect, useState } from 'react'
import DashboardOverview from '@/components/DashboardOverview'
import RiskIndicators from '@/components/RiskIndicators'
import TrendsChart from '@/components/TrendsChart'
import IntegrityMap from '@/components/IntegrityMap'
import RecentActivity from '@/components/RecentActivity'
import Navigation from '@/components/Navigation'

export default function Home() {
  const [overview, setOverview] = useState(null)
  const [loading, setLoading] = useState(true)
  const [errorMessage, setErrorMessage] = useState("")

  useEffect(() => {
    fetchOverview()
  }, [])

  const fetchOverview = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/dashboard/overview`)
      if (!response.ok) throw new Error("API failed")
      const data = await response.json()
      setOverview(data)
    } catch (error) {
      console.error('Error fetching overview:', error)
      setErrorMessage('API unavailable. Start the CivicAI backend and refresh.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            CivicAI Dashboard
          </h1>
          <p className="text-gray-600">
            Open-Source AI Transparency System for Public Oversight
          </p>
        </div>

        <p className="mb-4 text-sm text-gray-600">Exploratory indicators only; scores are not validated findings of wrongdoing.</p>
        {errorMessage ? <p role="alert">{errorMessage}</p> : loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <>
            <DashboardOverview data={overview} />
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
              <TrendsChart />
              <RiskIndicators />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
              <IntegrityMap />
              <RecentActivity />
            </div>
          </>
        )}
      </main>
    </div>
  )
}

