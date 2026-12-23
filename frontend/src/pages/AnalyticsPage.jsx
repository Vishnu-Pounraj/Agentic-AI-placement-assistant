import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiFetch } from "../api/client";
import StatCard from "../components/StatCard";
import { useTheme } from "../context/ThemeContext";

export default function AnalyticsPage() {
  const { chartPalette } = useTheme();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/analytics/overview").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <div className="pp-alert pp-alert-error">{error}</div>;
  if (!data) return <div className="pp-muted">Loading analytics...</div>;

  const s = data.summary || {};
  const rubricAvg = [
    { metric: "Communication", score: data.interview_rubric_avg?.communication || 0 },
    { metric: "Technical", score: data.interview_rubric_avg?.technical || 0 },
    { metric: "Confidence", score: data.interview_rubric_avg?.confidence || 0 },
  ];

  return (
    <div>
      <h1>📈 Performance Analytics</h1>
      <p className="pp-muted">Live aggregations across quizzes, adaptive aptitude, mock interviews, XP velocity, and applications.</p>

      <div className="pp-grid-4">
        <StatCard label="Avg Quiz Score" value={`${s.avg_quiz_score}%`} sub={`${s.total_quizzes} attempts`} accent="cyan" icon="⚡" />
        <StatCard label="Avg Mock Interview" value={`${s.avg_interview_score}%`} sub={`${s.total_interviews} sessions`} accent="violet" icon="🎤" />
        <StatCard label="Best ATS Score" value={`${s.best_ats_score}%`} sub="Resume Lab" accent="emerald" icon="📄" />
        <StatCard label="Roadmap Progress" value={`${s.roadmap_completed}/${s.roadmap_total}`} sub="Modules finished" accent="amber" icon="🗺️" />
      </div>

      <div className="pp-grid-2 pp-spacer">
        <div className="pp-card pp-card-glow-cyan">
          <h3 className="pp-card-title">Quiz & Aptitude Score Trend</h3>
          <div style={{ width: "100%", height: 250 }}>
            <ResponsiveContainer>
              <LineChart data={data.quiz_trend || []}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartPalette.grid} />
                <XAxis dataKey="label" stroke={chartPalette.axis} />
                <YAxis domain={[0, 100]} stroke={chartPalette.axis} />
                <Tooltip contentStyle={chartPalette.tooltip} />
                <Line type="monotone" dataKey="score" stroke={chartPalette.primary} strokeWidth={2.8} dot={{ r: 4, fill: chartPalette.primary }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="pp-card pp-card-glow-cyan">
          <h3 className="pp-card-title">Weekly XP Velocity</h3>
          <div style={{ width: "100%", height: 250 }}>
            <ResponsiveContainer>
              <BarChart data={data.xp_trend || []}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartPalette.grid} />
                <XAxis dataKey="date" stroke={chartPalette.axis} />
                <YAxis stroke={chartPalette.axis} />
                <Tooltip contentStyle={chartPalette.tooltip} />
                <Bar dataKey="xp" fill={chartPalette.success} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="pp-card pp-card-glow-violet">
          <h3 className="pp-card-title">Interview Rubric Average</h3>
          <div style={{ width: "100%", height: 250 }}>
            <ResponsiveContainer>
              <RadarChart data={rubricAvg}>
                <PolarGrid stroke={chartPalette.grid} />
                <PolarAngleAxis dataKey="metric" tick={{ fill: chartPalette.tick, fontSize: 12 }} />
                <Tooltip contentStyle={chartPalette.tooltip} />
                <Radar dataKey="score" stroke={chartPalette.primary} fill={chartPalette.secondary} fillOpacity={0.38} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="pp-card pp-card-glow-violet">
          <h3 className="pp-card-title">Application Pipeline Funnel</h3>
          <div style={{ width: "100%", height: 250 }}>
            <ResponsiveContainer>
              <BarChart data={data.application_funnel || []}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartPalette.grid} />
                <XAxis dataKey="status" stroke={chartPalette.axis} />
                <YAxis allowDecimals={false} stroke={chartPalette.axis} />
                <Tooltip contentStyle={chartPalette.tooltip} />
                <Bar dataKey="count" fill={chartPalette.warning} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {(data.weak_topics || []).length > 0 && (
        <div className="pp-card pp-spacer">
          <h3 className="pp-card-title">Topic Breakdown (Lowest First)</h3>
          <div className="pp-table-wrap">
            <table className="pp-table">
              <thead><tr><th>Topic</th><th>Avg Score</th><th>Attempts</th></tr></thead>
              <tbody>
                {data.weak_topics.map((t) => (
                  <tr key={t.topic}>
                    <td>{t.topic}</td>
                    <td><span className={`pp-pill ${t.avg_score < 60 ? "pp-pill-danger" : "pp-pill-success"}`}>{t.avg_score}%</span></td>
                    <td>{t.attempts}</td>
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
