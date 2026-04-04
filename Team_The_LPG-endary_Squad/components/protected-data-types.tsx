"use client"

import { Wifi, Mail, Hash, CreditCard, MapPin, Fingerprint } from "lucide-react"

const dataTypes = [
  { icon: Wifi, label: "IP Addresses" },
  { icon: Mail, label: "Emails" },
  { icon: Hash, label: "Phone Numbers" },
  { icon: CreditCard, label: "Social Security Number" },
  { icon: MapPin, label: "GPS Coords" },
  { icon: Fingerprint, label: "User IDs" },
]

export function ProtectedDataTypes() {
  return (
    <div className="flex items-center gap-6 flex-wrap">
      <div className="flex items-center gap-3">
        <div className="w-1 h-5 bg-[var(--cyber-cyan)] rounded-full" />
        <span className="text-xs font-medium tracking-widest text-muted-foreground uppercase">
          Protected Data Types
        </span>
      </div>
      
      <div className="flex flex-wrap gap-3">
        {dataTypes.map((type) => (
          <div
            key={type.label}
            className="flex items-center gap-2 px-4 py-2 rounded-full border border-[var(--cyber-cyan)]/40 bg-secondary/30 text-[var(--cyber-cyan)] hover:bg-secondary/50 hover:border-[var(--cyber-cyan)]/60 transition-all duration-300"
          >
            <type.icon className="w-4 h-4" />
            <span className="text-sm font-medium">{type.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
