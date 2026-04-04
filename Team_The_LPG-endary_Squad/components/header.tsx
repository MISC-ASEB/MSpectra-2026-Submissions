"use client"

import { Shield } from "lucide-react"

interface HeaderProps {
  securityLevel: "balanced" | "strict" | "advanced"
  onSecurityLevelChange: (level: "balanced" | "strict" | "advanced") => void
}

export function Header({ securityLevel, onSecurityLevelChange }: HeaderProps) {
  return (
    <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      {/* Left side - Logo and title */}
      <div className="flex items-center gap-4">
        <div className="relative">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-[var(--cyber-cyan)] to-[var(--cyber-green)] flex items-center justify-center glow-pulse">
            <Shield className="w-6 h-6 text-[var(--cyber-dark)]" />
          </div>
        </div>
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            ISAC Privacy Guard
          </h1>
          <p className="text-sm text-muted-foreground flex items-center gap-2">
            <span>AI-powered data anonymization</span>
            <span className="text-[var(--cyber-cyan)]">•</span>
            <span className="flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-[var(--cyber-green)] status-pulse" />
              <span className="text-[var(--cyber-green)]">System Active</span>
            </span>
          </p>
        </div>
      </div>

      {/* Right side - Security level toggle */}
      <div className="flex items-center gap-3">
        <span className="text-sm text-muted-foreground uppercase tracking-wider">
          Security Level
        </span>
        <div className="flex rounded-lg bg-secondary/50 p-1 border border-border/50">
          <button
            onClick={() => onSecurityLevelChange("balanced")}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-300 ${
              securityLevel === "balanced"
                ? "bg-gradient-to-r from-[var(--cyber-cyan)] to-[var(--cyber-green)] text-[var(--cyber-dark)] shadow-lg shadow-[var(--cyber-cyan)]/25"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            Balanced
          </button>
          <button
            onClick={() => onSecurityLevelChange("strict")}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-300 ${
              securityLevel === "strict"
                ? "bg-gradient-to-r from-orange-500 to-red-500 text-white shadow-lg shadow-orange-500/30"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            Strict
          </button>
          <button
            onClick={() => onSecurityLevelChange("advanced")}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-300 ${
              securityLevel === "advanced"
                ? "bg-gradient-to-r from-purple-500 to-indigo-500 text-white shadow-lg shadow-purple-500/30"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            Advanced
          </button>
        </div>
      </div>
    </header>
  )
}
