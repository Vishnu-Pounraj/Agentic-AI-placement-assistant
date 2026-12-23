import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiFetch } from "../api/client";
import MentorWidget from "../components/MentorWidget";
import NeonRing from "../components/NeonRing";
import ProgressBar from "../components/ProgressBar";
import StatCard from "../components/StatCard";
import { useAuth } from "../context/AuthContext";

export default function DashboardPage() {
  const { user, refreshUser } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [tip, setTip] = useState(null);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    refreshUser();
    apiFetch("/api/gamification/daily-tasks").then((d) => setTasks(d.tasks || [])).catch(() => {});
    apiFetch("/api/chat/mentor-tip").then((d) => setTip(d)).catch(() => {});
    apiFetch("/api/analytics/overview").then((d) => setStats(d.summary)).catch(() => {});
  }, [refreshUser]);

  const profile = user?.profile || {};
  const xp = profile.xp_total || 0;
  const level = profile.current_level || 1;
  const floorXp = (level - 1) ** 2 * 100;
  const nextXp = level ** 2 * 100;
  const ats = stats?.best_ats_score ?? 0;

  return (
    <div>
      <div className="pp-hero">
        <div>
          <div className="pp-row" style={{ marginBottom: "0.4rem" }}>
            <h1 style={{ margin: 0 }}>Welcome back, {user?.full_name}!</h1>
            <span className="pp-pill">Target: {profile.target_role || "Set Role"}</span>
          </div>
          <p>
            Your AI placement command center is active — keep building your streak to unlock Level {level + 1}.
          </p>
        </div>
        <div className="pp-row">
          <Link to="/resumes" className="pp-btn pp-btn-primary">📤 Upload Resume</Link>
          <Link to="/interview" className="pp-btn pp-btn-ghost">🎤 Start Mock Interview</Link>
        </div>
      </div>

      <div className="pp-grid-4">
        <StatCard
          label="Level & XP"
          value={`${xp} XP`}
          sub={`Next level in ${Math.max(0, nextXp - xp)} XP`}
          accent="cyan"
          visual={<NeonRing value={xp - floorXp} max={Math.max(1, nextXp - floorXp)} size={62} color="var(--brand-primary)" label={`Lv.${level}`} />}
        />
        <StatCard
          label="Daily Streak"
          value={`${profile.current_streak || 0} Days`}
          sub={`Best: ${profile.longest_streak || 0} days`}
          accent="amber"
          icon="🔥"
        />
        <StatCard
          label="Best ATS Score"
          value={`${ats}%`}
          sub="From Resume Lab"
          accent="emerald"
          visual={<NeonRing value={ats} max={100} size={62} color="var(--success)" label={`${Math.round(ats)}%`} />}
        />
        <StatCard
          label="Applications"
          value={stats?.applications_total ?? 0}
          sub={`${stats?.roadmap_completed ?? 0}/${stats?.roadmap_total ?? 0} roadmap done`}
          accent="violet"
          icon="📋"
        />
      </div>

      <div className="pp-card pp-spacer pp-card-glow-cyan">
        <ProgressBar
          label={`XP Level Progress · Level ${level} → ${level + 1}`}
          value={xp - floorXp}
          max={Math.max(1, nextXp - floorXp)}
          rightText={`${xp - floorXp} / ${nextXp - floorXp} XP`}
        />
      </div>

      <div className="pp-spacer">
        <MentorWidget user={user} message={tip?.tip} mood={tip?.mood || "idle"} />
      </div>

      <div className="pp-grid-2 pp-spacer">
        <div className="pp-card pp-card-glow-cyan">
          <div className="pp-between" style={{ marginBottom: "0.8rem" }}>
            <h3 className="pp-card-title" style={{ margin: 0 }}>Today's Daily Missions</h3>
            <Link to="/gamification" className="pp-pill">View All</Link>
          </div>
          {tasks.length === 0 ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "0.55rem" }}>
              <div className="pp-skeleton" />
              <div className="pp-skeleton" style={{ width: "80%" }} />
            </div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "0.58rem" }}>
              {tasks.map((t) => (
                <div key={t.id} className={`pp-mission-row ${t.is_completed ? "done" : ""}`}>
                  <span>{t.is_completed ? "✅" : "○"} {t.title}</span>
                  <span className={`pp-pill ${t.is_completed ? "pp-pill-success" : ""}`}>+{t.xp_reward} XP</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="pp-card pp-card-glow-violet">
          <h3 className="pp-card-title">Quick Launch</h3>
          <div className="pp-grid-2" style={{ gap: "0.68rem" }}>
            <Link to="/resumes" className="pp-launch-tile">📄 ATS Scanner & RAG</Link>
            <Link to="/jobs" className="pp-launch-tile">🎯 Match Job JD</Link>
            <Link to="/mcq" className="pp-launch-tile">⚡ Resume MCQ Arena</Link>
            <Link to="/aptitude" className="pp-launch-tile">🧠 Adaptive Aptitude</Link>
            <Link to="/chat" className="pp-launch-tile">💬 தமிழ் + EN Chat</Link>
            <Link to="/tracker" className="pp-launch-tile">📋 Job Tracker</Link>
          </div>
        </div>
      </div>
    </div>
  );
}
