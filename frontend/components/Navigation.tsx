'use client'

import Link from 'next/link'

export default function Navigation() {
  return (
    <nav className="bg-white shadow-sm border-b">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          <Link href="/" className="text-xl font-bold text-primary-600">
            CivicAI
          </Link>
          <div className="flex space-x-4">
            <Link href="/" className="text-gray-700 hover:text-primary-600">
              Dashboard
            </Link>
            <Link href="/analysis" className="text-gray-700 hover:text-primary-600">
              Analysis
            </Link>
            <Link href="/governance" className="text-gray-700 hover:text-primary-600">
              Governance
            </Link>
            <Link href="/reports" className="text-gray-700 hover:text-primary-600">
              Reports
            </Link>
            <Link href="/citizen" className="text-gray-700 hover:text-primary-600">
              Citizen Portal
            </Link>
          </div>
        </div>
      </div>
    </nav>
  )
}

