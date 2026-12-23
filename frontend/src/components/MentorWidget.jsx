import React, { useEffect, useState } from "react";
import Lottie from "lottie-react";

export default function MentorWidget({ user, message, compact = false, mood = "idle" }) {
  const [animData, setAnimData] = useState(null);
  const profile = user?.profile || {};
  const lang = profile.preferred_language || "bilingual";
  const streak = profile.current_streak || 0;
  const targetRole = profile.target_role;

  useEffect(() => {
    let active = true;
    fetch("/lottie/mentor_idle.json")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (active && d) setAnimData(d);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  const defaultMsg = !user
    ? "Sign in to unlock your personalized AI placement mentor."
    : !targetRole
      ? lang === "en"
        ? "Set your target role in Profile so I can tailor your roadmap."
        : "வணக்கம்! உங்கள் target role-ஐ Profile-ல் சேர்த்தால் roadmap உருவாக்க உதவுவேன்."
      : streak >= 3
        ? lang === "en"
          ? `Awesome ${streak}-day streak for ${targetRole}! Keep going.`
          : `சூப்பர்! ${targetRole} தயாரிக்க ${streak}-நாள் streak தொடர்கிறது!`
        : `Ready to prep for ${targetRole}? Complete one daily mission today!`;

  const displayMsg = message || defaultMsg;
  const emoji = mood === "celebrate" ? "🎉" : mood === "thinking" ? "🤔" : "🤖";

  if (compact) {
    return (
      <div className="pp-mentor-compact">
        <div className="pp-row" style={{ gap: "0.4rem", marginBottom: "0.25rem" }}>
          <span className="pp-animate-float" style={{ fontSize: "1.1rem" }}>{emoji}</span>
          <strong>AI Mentor</strong>
        </div>
        <div style={{ opacity: 0.92, lineHeight: 1.38 }}>{displayMsg}</div>
      </div>
    );
  }

  return (
    <div className="pp-mentor-card pp-animate-pop">
      <div className={`pp-mentor-avatar ${animData ? "" : "pp-animate-float"}`}>
        {animData ? (
          <Lottie animationData={animData} loop style={{ width: 52, height: 52 }} />
        ) : (
          <span>{emoji}</span>
        )}
      </div>
      <div>
        <div className="pp-row" style={{ gap: "0.5rem", marginBottom: "0.2rem" }}>
          <strong>PrepPilot AI Mentor</strong>
          <span className="pp-pill">{lang.toUpperCase()}</span>
        </div>
        <div style={{ color: "var(--text-secondary)", fontSize: "0.94rem" }}>{displayMsg}</div>
      </div>
    </div>
  );
}
