interface BrandMarkProps {
  size?: 20 | 24;
  className?: string;
}

/** Canonical PraXis OS geometric inline SVG mark (zero external <img> URLs). */
export function BrandMark({ size = 24, className = '' }: BrandMarkProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      aria-label="PraXis OS"
      className={className}
    >
      <rect x="2" y="2" width="20" height="20" rx="4" stroke="currentColor" strokeWidth="1.75" />
      <path
        d="M7 16V8H12.5C14.433 8 16 9.343 16 11C16 12.657 14.433 14 12.5 14H7"
        stroke="var(--primary)"
        strokeWidth="2"
        strokeLinecap="square"
      />
      <circle cx="16.5" cy="16.5" r="1.75" fill="var(--success)" />
    </svg>
  );
}
