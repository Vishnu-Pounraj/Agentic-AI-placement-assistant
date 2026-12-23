import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";

export default function LeaderboardPage() {
  const [rows, setRows] = useState([]);
  const [meId, setMeId] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/gamification/leaderboard")
      .then((d) => {
        setRows(d.leaderboard || []);
        setMeId(d.current_user_id);
      })
      .catch((e) => setError(e.message));
  }, []);

  const top3 = rows.slice(0, 3);
  const medals = ["🥇", "🥈", "🥉"];

  return (
    <div>
      <h1>📊 Student Leaderboard</h1>
      <p className="pp-muted">Ranked by total XP, with daily streak as tie-breaker.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      {top3.length > 0 && (
        <div className="pp-podium">
          {top3.map((r, i) => (
            <div key={r.user_id} className={`pp-podium-card pp-podium-${i + 1}`}>
              <div style={{ fontSize: "2rem" }}>{medals[i]}</div>
              <strong style={{ display: "block", fontSize: "1.08rem", marginTop: "0.3rem" }}>{r.full_name}</strong>
              <div className="pp-muted">{r.target_role}</div>
              <div style={{ fontSize: "1.35rem", fontWeight: 800, color: "var(--brand-primary)", marginTop: "0.5rem" }}>
                {r.xp_total} XP
              </div>
              <div className="pp-muted">Lv.{r.current_level} · 🔥 {r.current_streak}d · 🏅 {r.badges_count}</div>
            </div>
          ))}
        </div>
      )}

      <div className="pp-card pp-card-glow-cyan">
        <div className="pp-table-wrap">
          <table className="pp-table">
            <thead>
              <tr><th>Rank</th><th>Student</th><th>Target Role</th><th>Level</th><th>XP</th><th>Streak</th><th>Badges</th></tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.user_id} className={r.user_id === meId ? "pp-row-me" : ""}>
                  <td>#{r.rank}</td>
                  <td>{r.full_name} {r.user_id === meId && <span className="pp-pill">You</span>}</td>
                  <td>{r.target_role}</td>
                  <td>Lv.{r.current_level}</td>
                  <td><strong>{r.xp_total}</strong></td>
                  <td>🔥 {r.current_streak}d</td>
                  <td>🏅 {r.badges_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
