import React from "react";

export default function StatCard({ label, value, sub, icon, accent = "cyan", visual = null }) {
  return (
    <div className={`pp-stat-card accent-${accent}`}>
      <div className="pp-between" style={{ alignItems: "center" }}>
        <div>
          <span className="pp-stat-label">{label}</span>
          <div className="pp-stat-value">{value}</div>
          {sub && <div className="pp-stat-sub">{sub}</div>}
        </div>
        {visual ? (
          visual
        ) : (
          icon && <span style={{ fontSize: "1.65rem", filter: "drop-shadow(0 0 8px rgba(0,245,255,0.35))" }}>{icon}</span>
        )}
      </div>
    </div>
  );
}
