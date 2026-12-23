import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import ProgressBar from "../components/ProgressBar";
import StatCard from "../components/StatCard";

export default function GamificationPage() {
  const [summary, setSummary] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/gamification/summary").then(setSummary).catch((e) => setError(e.message));
    apiFetch("/api/gamification/daily-tasks").then((d) => setTasks(d.tasks || [])).catch(() => {});
  }, []);

  if (error) return <div className="pp-alert pp-alert-error">{error}</div>;
  if (!summary) return <div className="pp-muted">Loading achievements...</div>;

  const span = Math.max(1, summary.next_level_xp - summary.level_floor_xp);
  const earned = summary.badges.filter((b) => b.unlocked).length;

  return (
    <div>
      <h1>🏆 Daily Missions, Streaks & Badges</h1>
      <p className="pp-muted">Stay consistent every day to earn XP, climb levels, and unlock placement badges.</p>

      <div className="pp-grid-4">
        <StatCard label="Total XP" value={summary.xp_total} sub="All activities" accent="cyan" icon="⭐" />
        <StatCard label="Current Level" value={`Lv. ${summary.current_level}`} sub={`Next at ${summary.next_level_xp} XP`} accent="violet" icon="🚀" />
        <StatCard label="Current Streak" value={`${summary.current_streak}d`} sub={`Longest: ${summary.longest_streak}d`} accent="amber" icon="🔥" />
        <StatCard label="Badges Unlocked" value={`${earned}/${summary.badges.length}`} sub="Keep unlocking!" accent="emerald" icon="🏅" />
      </div>

      <div className="pp-card pp-spacer">
        <ProgressBar
          label={`Level ${summary.current_level} → Level ${summary.current_level + 1}`}
          value={summary.xp_total - summary.level_floor_xp}
          max={span}
          rightText={`${summary.xp_total - summary.level_floor_xp} / ${span} XP`}
        />
      </div>

      <h3 className="pp-section-title">Today's Daily Missions</h3>
      <div className="pp-grid-3">
        {tasks.map((t) => (
          <div key={t.id} className="pp-card">
            <div className="pp-between">
              <span style={{ fontSize: "1.3rem" }}>{t.is_completed ? "✅" : "🎯"}</span>
              <span className={`pp-pill ${t.is_completed ? "pp-pill-success" : ""}`}>+{t.xp_reward} XP</span>
            </div>
            <strong style={{ display: "block", marginTop: "0.55rem" }}>{t.title}</strong>
            <div className="pp-muted" style={{ marginTop: "0.3rem" }}>
              Progress: {t.completed_count} / {t.target_count}
            </div>
          </div>
        ))}
      </div>

      <h3 className="pp-section-title">Badge Gallery</h3>
      <div className="pp-grid-3">
        {summary.badges.map((b) => (
          <div key={b.badge_code} className={`pp-badge-card ${b.unlocked ? "pp-animate-pop" : "locked"}`}>
            <div className="pp-badge-icon">{b.badge_icon}</div>
            <div>
              <strong>{b.badge_name}</strong>
              <div className="pp-muted" style={{ fontSize: "0.82rem" }}>{b.badge_description}</div>
              <div style={{ marginTop: "0.25rem" }}>
                <span className={`pp-pill ${b.unlocked ? "pp-pill-success" : "pp-pill-muted"}`}>
                  {b.unlocked ? "Unlocked" : "Locked"}
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {(summary.recent_xp || []).length > 0 && (
        <div className="pp-card pp-spacer">
          <h3 className="pp-card-title">Recent XP History</h3>
          <div className="pp-table-wrap">
            <table className="pp-table">
              <thead><tr><th>Activity</th><th>Description</th><th>XP</th></tr></thead>
              <tbody>
                {summary.recent_xp.map((x) => (
                  <tr key={x.id}>
                    <td><span className="pp-pill">{x.activity_type}</span></td>
                    <td>{x.description}</td>
                    <td><strong style={{ color: "var(--success)" }}>+{x.xp_amount}</strong></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
