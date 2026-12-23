import React from "react";

export default function VoiceOrb({ active = false, caption = "AI Voice Ready" }) {
  const delays = [0, 0.12, 0.24, 0.15, 0.05];
  return (
    <div className="pp-voice-stage">
      <div className={`pp-voice-orb-wrap ${active ? "active" : ""}`}>
        <span className="pp-voice-ring" />
        <span className="pp-voice-ring pp-voice-ring-2" />
        <div className="pp-voice-orb-core">
          {delays.map((d, i) => (
            <span
              key={i}
              className="pp-wave-bar"
              style={{ animationDelay: `${d}s`, height: i === 2 ? 32 : i === 1 || i === 3 ? 24 : 16 }}
            />
          ))}
        </div>
      </div>
      <div className="pp-muted" style={{ marginTop: "0.75rem", fontSize: "0.82rem", fontWeight: 600 }}>
        {caption}
      </div>
    </div>
  );
}
