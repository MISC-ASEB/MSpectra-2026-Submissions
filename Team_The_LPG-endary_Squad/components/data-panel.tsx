"use client"

interface DataPanelProps {
  title: string
  status: "unsecured" | "secured"
  value: string
  onChange: (value: string) => void
  readOnly?: boolean
  isSecured?: boolean
}

export function DataPanel({ 
  title, 
  status, 
  value, 
  onChange, 
  readOnly = false,
  isSecured = false 
}: DataPanelProps) {
  const isUnsecured = status === "unsecured"
  
  return (
    <div className="relative">
      {/* Panel header */}
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm font-semibold tracking-wider text-muted-foreground">
          {title}
        </h2>
        <div className="flex items-center gap-2">
          <span 
            className={`w-2 h-2 rounded-full status-pulse ${
              isUnsecured 
                ? "bg-[var(--cyber-orange)]" 
                : isSecured 
                  ? "bg-[var(--cyber-green)]" 
                  : "bg-muted-foreground"
            }`} 
          />
          <span 
            className={`text-xs font-medium uppercase tracking-wider ${
              isUnsecured 
                ? "text-[var(--cyber-orange)]" 
                : isSecured 
                  ? "text-[var(--cyber-green)]" 
                  : "text-muted-foreground"
            }`}
          >
            {isUnsecured ? "UNSECURED" : isSecured ? "SECURED" : "AWAITING"}
          </span>
        </div>
      </div>
      
      {/* Textarea container */}
      <div 
        className={`relative rounded-xl overflow-hidden transition-all duration-500 ${
          !isUnsecured && isSecured 
            ? "shadow-lg shadow-[var(--cyber-green)]/20" 
            : ""
        }`}
      >
        {/* Border glow effect */}
        <div 
          className={`absolute inset-0 rounded-xl pointer-events-none transition-opacity duration-500 ${
            !isUnsecured && isSecured 
              ? "bg-gradient-to-br from-[var(--cyber-green)]/10 to-transparent opacity-100" 
              : "opacity-0"
          }`} 
        />
        
        {/* Inner glow for unsecured */}
        {isUnsecured && (
          <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-[var(--cyber-orange)]/5 to-transparent pointer-events-none" />
        )}
        
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          readOnly={readOnly}
          placeholder={readOnly ? "Anonymized data will appear here..." : "Paste raw sensor data here..."}
          className={`
            w-full h-64 md:h-80 p-4 
            bg-[var(--cyber-navy)] 
            border border-border/50 
            rounded-xl 
            font-mono text-sm leading-relaxed
            text-foreground 
            placeholder:text-muted-foreground/50
            focus:outline-none focus:border-[var(--cyber-cyan)]/50 focus:ring-1 focus:ring-[var(--cyber-cyan)]/25
            resize-none
            transition-all duration-300
            ${readOnly ? "cursor-default" : ""}
            ${!isUnsecured && isSecured ? "border-[var(--cyber-green)]/30" : ""}
          `}
        />
      </div>
    </div>
  )
}
