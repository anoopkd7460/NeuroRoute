interface BrandLogoProps {
  compact?: boolean
  className?: string
}

export default function BrandLogo({
  compact = false,
  className = '',
}: BrandLogoProps) {
  return (
    <div className={`nr-brand ${className}`}>
      <svg
        viewBox="0 0 48 48"
        width="36"
        height="36"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="M7 24L24 7L41 24L24 41Z"
          stroke="#6556EA"
          strokeWidth="2"
          strokeLinejoin="round"
        />

        <path
          d="M7 24H41M24 7V41"
          stroke="#6556EA"
          strokeWidth="2"
        />

        <circle cx="7" cy="24" r="3.5" fill="#6556EA" />
        <circle cx="24" cy="7" r="3.5" fill="#6556EA" />
        <circle cx="41" cy="24" r="3.5" fill="#6556EA" />
        <circle cx="24" cy="41" r="3.5" fill="#6556EA" />

        <circle
          cx="24"
          cy="24"
          r="5"
          fill="#171A2C"
          stroke="white"
          strokeWidth="1.5"
        />
      </svg>

      {!compact && (
        <span className="nr-brand-wordmark">
          neuroroute<span>.</span>
        </span>
      )}
    </div>
  )
}