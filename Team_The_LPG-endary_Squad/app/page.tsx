"use client"

import { useState } from "react"
import { Header } from "@/components/header"
import { DataPanel } from "@/components/data-panel"
import { AnonymizeButton } from "@/components/anonymize-button"
import { ProtectedDataTypes } from "@/components/protected-data-types"

export default function PrivacyGuardDashboard() {
  const [securityLevel, setSecurityLevel] = useState<"balanced" | "strict">("balanced")

  const [rawData, setRawData] = useState(
    `{
  "user": {
    "name": "John Smith",
    "email": "john.smith@company.com",
    "phone": "+1-555-123-4567",
    "ssn": "123-45-6789",
    "address": "123 Main St, New York, NY 10001",
    "credit_card": "4532-1234-5678-9012",
    "dob": "1985-03-15"
  },
  "transaction": {
    "amount": 2500.00,
    "merchant": "TechCorp Inc",
    "timestamp": "2024-01-15T14:30:00Z"
  }
}`
  )

  const [anonymizedData, setAnonymizedData] = useState("")
  const [isProcessing, setIsProcessing] = useState(false)
  const [privacyScore, setPrivacyScore] = useState(0)

  const handleAnonymize = async () => {
    setIsProcessing(true)

    try {
      const res = await fetch("/api/anonymize", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ text: rawData }),
      })

      const data = await res.json()
      const output = data.result

      setAnonymizedData(output)

      // 🔥 PRIVACY SCORE CALCULATION
      const sensitivePatterns = [
        /\b[A-Z][a-z]+ [A-Z][a-z]+\b/, // name
        /\S+@\S+\.\S+/, // email
        /\+?\d[\d-\s]{7,}/, // phone
        /\b\d{3}-\d{2}-\d{4}\b/, // ssn
        /\d{1,5} [A-Za-z ]+/ // address
      ]

      let total = sensitivePatterns.length
      let removed = 0

      sensitivePatterns.forEach((pattern) => {
        if (!pattern.test(output)) {
          removed++
        }
      })

      const score = Math.round((removed / total) * 100)
      setPrivacyScore(score)

    } catch (error) {
      console.error(error)
      setAnonymizedData("Error processing data")
      setPrivacyScore(0)
    }

    setIsProcessing(false)
  }

  return (
    <div className="min-h-screen cyber-grid relative overflow-hidden flex flex-col">
      
      {/* Scanline overlay */}
      <div className="absolute inset-0 scanline-effect pointer-events-none z-50" />

      {/* Glow effects */}
      <div className="absolute top-0 left-1/4 w-96 h-96 bg-[var(--cyber-cyan)] rounded-full blur-[150px] opacity-10" />
      <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-[var(--cyber-green)] rounded-full blur-[150px] opacity-10" />

      {/* Main */}
      <div className="relative z-10 container mx-auto px-4 py-8 flex-1 flex items-center justify-center">

        <div className="w-full max-w-6xl backdrop-blur-xl bg-card/40 border border-[var(--cyber-cyan)]/30 rounded-2xl shadow-2xl shadow-[var(--cyber-cyan)]/10 overflow-hidden">

          <div className="absolute inset-0 rounded-2xl bg-gradient-to-r from-[var(--cyber-cyan)]/20 via-transparent to-[var(--cyber-green)]/20 pointer-events-none" />

          <div className="relative p-6 md:p-8">

            <Header 
              securityLevel={securityLevel} 
              onSecurityLevelChange={setSecurityLevel} 
            />

            {/* Panels */}
            <div className="grid md:grid-cols-2 gap-6 mt-8">

              <DataPanel
                title="RAW DATA STREAM"
                status="unsecured"
                value={rawData}
                onChange={setRawData}
                readOnly={false}
              />

              <DataPanel
                title="ANONYMIZED OUTPUT"
                status="secured"
                value={anonymizedData}
                onChange={() => {}}
                readOnly={true}
                isSecured={!!anonymizedData}
              />

            </div>

            {/* Button */}
            <div className="flex justify-center mt-8">
              <AnonymizeButton 
                onClick={handleAnonymize} 
                isProcessing={isProcessing}
              />
            </div>

            {/* 🔥 PRIVACY SCORE DISPLAY */}
            {privacyScore > 0 && (
              <div className="text-center mt-6 text-green-400 font-bold text-xl">
                🔒 Privacy Score: {privacyScore}%
              </div>
            )}

          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="relative z-10 w-full py-4 border-t border-[var(--cyber-cyan)]/20 bg-card/30 backdrop-blur-sm">
        <div className="container mx-auto px-4">
          <ProtectedDataTypes />
        </div>
      </footer>

    </div>
  )
}