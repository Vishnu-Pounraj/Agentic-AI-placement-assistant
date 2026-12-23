import React, { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { apiFetch } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import AuroraBackdrop from "./AuroraBackdrop";
import MentorWidget from "./MentorWidget";

const NAV_GROUPS = [
  {
    label: "Core",
    items: [
      { to: "/", icon: "🏠", text: "Dashboard" },
      { to: "/profile", icon: "👤", text: "Profile" },
      { to: "/resumes", icon: "📄", text: "Resume Lab & RAG" },
      { to: "/jobs", icon: "🎯", text: "Job Matcher" },
      { to: "/roadmap", icon: "🗺️", text: "Roadmap" },
    ],
  },
  {
    label: "Practice & AI",
    items: [
      { to: "/mcq", icon: "⚡", text: "MCQ Arena" },
      { to: "/aptitude", icon: "🧠", text: "Aptitude Test" },
      { to: "/company", icon: "🏢", text: "Company Prep" },
      { to: "/interview", icon: "🎤", text: "Mock Interview" },
      { to: "/chat", icon: "💬", text: "Tamil + EN Chat" },
    ],
  },
  {
    label: "Growth & Track",
    items: [
      { to: "/gamification", icon: "🏆", text: "Missions & Badges" },
      { to: "/leaderboard", icon: "📊", text: "Leaderboard" },
      { to: "/tracker", icon: "📋", text: "Job Tracker" },
      { to: "/analytics", icon: "📈", text: "Analytics" },
    ],
  },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();
  const [health, setHealth] = useState(null);
  const profile = user?.profile || {};

  useEffect(() => {
    apiFetch("/api/health")
      .then((d) => setHealth(d))
      .catch(() => setHealth({ status: "offline" }));
  }, []);

  const dbOk = health?.database?.connected;
  const groqOk = health?.groq?.configured;

  return (
    <>
      <AuroraBackdrop />
      <div className="pp-shell">
        <aside className="pp-sidebar">
          <div className="pp-brand">
            <div className="pp-brand-logo">🚀</div>
            <div>
              <div className="pp-brand-title">PrepPilot</div>
              <div className="pp-brand-sub">Glass Aurora · Groq AI</div>
            </div>
          </div>
          <div style={{ padding: "0 0.45rem 0.78rem", borderBottom: "1px solid var(--border-subtle-outline)", marginBottom: "0.65rem" }}>
            <button type="button" className="pp-theme-toggle pp-btn-full" onClick={toggleTheme}>
              {theme === "light" ? "🌙 Switch to Neon Dark" : "☀️ Switch to Light Glass"}
            </button>
          </div>

          <nav className="pp-nav">
            {NAV_GROUPS.map((group) => (
              <React.Fragment key={group.label}>
                <div className="pp-nav-group-label">{group.label}</div>
                {group.items.map((item) => (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === "/"}
                    className={({ isActive }) => `pp-nav-link ${isActive ? "active" : ""}`}
                  >
                    <span>{item.icon}</span>
                    <span>{item.text}</span>
                  </NavLink>
                ))}
              </React.Fragment>
            ))}
          </nav>

          <div className="pp-sidebar-footer">
            <MentorWidget user={user} compact />
            <div style={{ fontSize: "0.82rem", color: "var(--sidebar-text)" }}>
              <strong>{user?.full_name}</strong>
              <div style={{ color: "var(--sidebar-muted)", fontSize: "0.75rem" }}>
                Lv.{profile.current_level || 1} · {profile.xp_total || 0} XP · 🔥 {profile.current_streak || 0}d
              </div>
            </div>
            <div className="pp-status-bar">
              <span className={`pp-dot ${dbOk ? "pp-dot-ok" : health?.status === "offline" ? "pp-dot-err" : "pp-dot-warn"}`} />
              <span>
                {dbOk
                  ? `DB OK · Groq ${groqOk ? "Ready" : "Key Missing"}`
                  : health?.status === "offline"
                    ? "Backend offline (:8000)"
                    : "DB disconnected"}
              </span>
            </div>
            <button type="button" className="pp-btn pp-btn-secondary pp-btn-sm pp-btn-full" onClick={logout}>
              Logout
            </button>
          </div>
        </aside>

        <main className="pp-main">
          <div key={location.pathname} className="pp-page-enter">
            <Outlet />
          </div>
        </main>
      </div>
    </>
  );
}
