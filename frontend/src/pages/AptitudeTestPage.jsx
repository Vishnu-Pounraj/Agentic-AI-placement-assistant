import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import ConfettiBurst from "../components/ConfettiBurst";
import NeonRing from "../components/NeonRing";
import { useAuth } from "../context/AuthContext";

export default function AptitudeTestPage() {
  const { refreshUser } = useAuth();
  const [totalQ, setTotalQ] = useState(6);
  const [timeLimit, setTimeLimit] = useState(300);
  const [session, setSession] = useState(null);
  const [remaining, setRemaining] = useState(0);
  const [feedback, setFeedback] = useState(null);
  const [summary, setSummary] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [celebrate, setCelebrate] = useState(false);

  // Smooth client countdown synced to server-enforced timer
  useEffect(() => {
    if (!session || summary) return;
    const id = setInterval(() => {
      setRemaining((prev) => {
        if (prev <= 1) {
          clearInterval(id);
          handleFinish();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [session?.session_id, summary]);

  const startTest = async () => {
    setError("");
    setFeedback(null);
    setSummary(null);
    setBusy(true);
    try {
      const data = await apiFetch("/api/aptitude/start", {
        method: "POST",
        body: { total_questions: Number(totalQ), time_limit_seconds: Number(timeLimit) },
      });
      setSession(data);
      setRemaining(data.remaining_seconds);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const answerQuestion = async (opt) => {
    if (!session?.question) return;
    setError("");
    setBusy(true);
    try {
      const data = await apiFetch("/api/aptitude/answer", {
        method: "POST",
        body: { session_id: session.session_id, question_id: session.question.id, selected_option: opt },
      });
      setFeedback(data.last_feedback || null);
      if (data.done) {
        setSummary(data);
        setSession(null);
        setCelebrate(data.score_percent >= 70);
        setTimeout(() => setCelebrate(false), 2000);
        refreshUser();
      } else {
        setSession(data);
        setRemaining(data.remaining_seconds);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleFinish = async () => {
    if (!session) return;
    try {
      const data = await apiFetch("/api/aptitude/finish", {
        method: "POST",
        body: { session_id: session.session_id },
      });
      setSummary(data);
      setSession(null);
      refreshUser();
    } catch {
      setSession(null);
    }
  };

  const fmtTime = (s) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;

  return (
    <div>
      <ConfettiBurst show={celebrate} />
      <h1>🧠 Adaptive Aptitude Test</h1>
      <p className="pp-muted">Difficulty adapts automatically (1–5): correct answers climb up, wrong answers step down. Timer enforced server-side.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      {!session && !summary && (
        <div className="pp-card">
          <div className="pp-row">
            <select className="pp-select" style={{ width: 150 }} value={totalQ} onChange={(e) => setTotalQ(e.target.value)}>
              {[5, 6, 8, 10].map((n) => <option key={n} value={n}>{n} Questions</option>)}
            </select>
            <select className="pp-select" style={{ width: 150 }} value={timeLimit} onChange={(e) => setTimeLimit(e.target.value)}>
              <option value={180}>3 Minutes</option>
              <option value={300}>5 Minutes</option>
              <option value={600}>10 Minutes</option>
            </select>
            <button type="button" className="pp-btn pp-btn-primary" onClick={startTest} disabled={busy}>
              {busy ? "Starting..." : "Start Timed Test"}
            </button>
          </div>
        </div>
      )}

      {feedback && (
        <div className={`pp-alert ${feedback.is_correct ? "pp-alert-success" : "pp-alert-warning"} pp-spacer`}>
          {feedback.is_correct ? "✅ Correct! Difficulty stepped up." : `❌ Incorrect (Correct: ${feedback.correct_option}).`} {feedback.explanation}
        </div>
      )}

      {session?.question && (
        <div className="pp-card pp-spacer pp-animate-pop">
          <div className="pp-between" style={{ marginBottom: "0.75rem" }}>
            <div className="pp-row">
              <span className="pp-pill">Q {session.question_number} / {session.total_questions}</span>
              <span className="pp-pill">{session.question.topic}</span>
              <span className="pp-pill pp-pill-warning">Difficulty {session.question.difficulty}/5</span>
            </div>
            <span className={`pp-timer ${remaining < 45 ? "pp-timer-urgent" : ""}`}>
              ⏱ {fmtTime(remaining)}
            </span>
          </div>
          <h3 style={{ margin: "0.5rem 0 1rem" }}>{session.question.question_text}</h3>
          <div className="pp-option-grid">
            {["A", "B", "C", "D"].map((opt) => (
              <button key={opt} type="button" className="pp-option-btn" disabled={busy} onClick={() => answerQuestion(opt)}>
                <strong>{opt}.</strong> {session.question.options?.[opt]}
              </button>
            ))}
          </div>
          <div className="pp-spacer">
            <button type="button" className="pp-btn pp-btn-secondary pp-btn-sm" onClick={handleFinish}>Finish Early</button>
          </div>
        </div>
      )}

      {summary && (
        <div className="pp-card pp-spacer pp-animate-pop pp-card-glow-cyan">
          <div className="pp-between">
            <div className="pp-row">
              <NeonRing value={summary.score_percent} max={100} size={70} color={summary.score_percent >= 70 ? "var(--success)" : "var(--warning)"} label={`${Math.round(summary.score_percent)}%`} />
              <h3 className="pp-card-title" style={{ margin: 0 }}>Test Complete!</h3>
            </div>
            <span className="pp-pill pp-pill-success">+{summary.gamification?.xp_awarded || 0} XP</span>
          </div>
          <div className="pp-grid-4 pp-spacer">
            <div><div className="pp-muted">Accuracy</div><strong style={{ fontSize: "1.4rem" }}>{summary.correct_answers}/{summary.total_questions}</strong></div>
            <div><div className="pp-muted">Weighted Score</div><strong style={{ fontSize: "1.4rem" }}>{summary.score_percent}%</strong></div>
            <div><div className="pp-muted">Avg Difficulty</div><strong style={{ fontSize: "1.4rem" }}>{summary.avg_difficulty}/5</strong></div>
            <div><div className="pp-muted">Time Taken</div><strong style={{ fontSize: "1.4rem" }}>{summary.time_taken_seconds}s</strong></div>
          </div>
          <button type="button" className="pp-btn pp-btn-primary pp-spacer" onClick={() => setSummary(null)}>Take Another Test</button>
        </div>
      )}
    </div>
  );
}
