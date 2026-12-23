import React from "react";

const COLORS = ["#06b6d4", "#4f46e5", "#9333ea", "#10b981", "#f59e0b", "#ec4899"];

export default function ConfettiBurst({ show }) {
  if (!show) return null;
  return (
    <div aria-hidden="true" style={{ position: "fixed", inset: 0, pointerEvents: "none", zIndex: 99 }}>
      {Array.from({ length: 24 }).map((_, i) => (
        <span
          key={i}
          className="pp-confetti-piece"
          style={{
            left: `${(i * 4.2) % 100}%`,
            background: COLORS[i % COLORS.length],
            animationDelay: `${(i % 6) * 0.08}s`,
          }}
        />
      ))}
    </div>
  );
}
