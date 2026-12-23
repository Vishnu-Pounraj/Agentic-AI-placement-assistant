import React from "react";

export default function NeonRing({
  value = 0,
  max = 100,
  size = 64,
  strokeWidth = 6,
  color = "var(--brand-primary)",
  label,
  sublabel,
}) {
  const r = (size - strokeWidth) / 2;
  const circ = 2 * Math.PI * r;
  const pct = max > 0 ? Math.min(1, Math.max(0, value / max)) : 0;
  const offset = circ * (1 - pct);

  return (
    <div className="pp-ring-box" style={{ width: size, height: size }}>
      <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke="rgba(148,163,184,0.2)"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          style={{
            transition: "stroke-dashoffset 0.7s cubic-bezier(0.22,1,0.36,1)",
            filter: `drop-shadow(0 0 6px ${color})`,
          }}
        />
      </svg>
      <div className="pp-ring-center">
        <strong style={{ fontSize: size >= 70 ? "1.05rem" : "0.78rem", lineHeight: 1.05 }}>
          {label ?? `${Math.round(pct * 100)}%`}
        </strong>
        {sublabel && <span style={{ fontSize: "0.62rem", color: "var(--text-muted)" }}>{sublabel}</span>}
      </div>
    </div>
  );
}
