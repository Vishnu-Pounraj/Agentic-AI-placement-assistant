import React from "react";

export default function ProgressBar({ label, value = 0, max = 100, rightText }) {
  const pct = max > 0 ? Math.min(100, Math.max(0, Math.round((value / max) * 100))) : 0;
  return (
    <div className="pp-progress-wrap">
      <div className="pp-progress-header">
        <span>{label}</span>
        <span>{rightText ?? `${pct}%`}</span>
      </div>
      <div className="pp-progress-track">
        <div className="pp-progress-fill" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
