"use client"

import { ShieldCheck, Loader2 } from "lucide-react"

interface AnonymizeButtonProps {
  onClick: () => void
  isProcessing: boolean
}

export function AnonymizeButton({ onClick, isProcessing }: AnonymizeButtonProps) {
  return (
    <button
      onClick={onClick}
      disabled={isProcessing}
      className={`
        group relative px-8 py-4 
        bg-gradient-to-r from-[var(--cyber-cyan)] to-[var(--cyber-green)]
        rounded-xl
        font-semibold text-[var(--cyber-dark)]
        transition-all duration-300
        hover:scale-105 hover:shadow-xl hover:shadow-[var(--cyber-cyan)]/30
        active:scale-100
        disabled:opacity-70 disabled:cursor-not-allowed disabled:hover:scale-100
        ${!isProcessing ? "glow-pulse" : ""}
      `}
    >
      {/* Button glow effect */}
      <div className="absolute inset-0 rounded-xl bg-gradient-to-r from-[var(--cyber-cyan)] to-[var(--cyber-green)] blur-lg opacity-50 group-hover:opacity-75 transition-opacity duration-300" />
      
      {/* Button content */}
      <span className="relative flex items-center gap-3">
        {isProcessing ? (
          <>
            <Loader2 className="w-5 h-5 animate-spin" />
            <span>PROCESSING...</span>
          </>
        ) : (
          <>
            <ShieldCheck className="w-5 h-5" />
            <span>ANONYMIZE</span>
          </>
        )}
      </span>
    </button>
  )
}
