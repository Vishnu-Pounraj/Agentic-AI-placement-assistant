import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import ConfettiBurst from "../components/ConfettiBurst";
import { useAuth } from "../context/AuthContext";

export default function McqArenaPage() {
  const { refreshUser } = useAuth();
  const [topic, setTopic] = useState("");
  const [difficulty, setDifficulty] = useState("medium");
  const [count, setCount] = useState(5);
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [startTime, setStartTime] = useState(null);
  const [celebrate, setCelebrate] = useState(false);

  const loadHistory = () => {
    apiFetch("/api/mcq/history").then((d) => setHistory(d.history || [])).catch(() => {});
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);
    setAnswers({});
    setBusy(true);
    try {
      const data = await apiFetch("/api/mcq/generate", {
        method: "POST",
        body: { topic: topic || null, difficulty, count: Number(count) },
      });
      setQuestions(data.questions || []);
      setStartTime(Date.now());
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleSubmit = async () => {
    setError("");
    const payloadAnswers = questions
      .filter((q) => answers[q.id])
      .map((q) => ({ question_id: q.id, selected_option: answers[q.id] }));
    if (payloadAnswers.length === 0) return setError("Please answer at least one question.");
    setBusy(true);
    try {
      const secs = startTime ? Math.round((Date.now() - startTime) / 1000) : 0;
      const data = await apiFetch("/api/mcq/submit", {
        method: "POST",
        body: { topic: topic || "Resume Quiz", time_taken_seconds: secs, answers: payloadAnswers },
      });
      setResult(data);
      if (data.score_percent >= 60) {
        setCelebrate(true);
        setTimeout(() => setCelebrate(false), 2000);
      }
      loadHistory();
      refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <ConfettiBurst show={celebrate} />
      <h1>⚡ Resume-Based MCQ Arena</h1>
      <p className="pp-muted">The MCQ Agent creates tailored technical quizzes from your uploaded resume skills.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      <div className="pp-card">
        <form className="pp-row" onSubmit={handleGenerate}>
          <input className="pp-input" style={{ flex: 1, minWidth: 200 }} placeholder="Optional topic (e.g., FastAPI, SQL, ML)" value={topic} onChange={(e) => setTopic(e.target.value)} />
          <select className="pp-select" style={{ width: 130 }} value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
          <select className="pp-select" style={{ width: 110 }} value={count} onChange={(e) => setCount(e.target.value)}>
            {[3, 5, 8, 10].map((n) => <option key={n} value={n}>{n} Qs</option>)}
          </select>
          <button type="submit" className="pp-btn pp-btn-primary" disabled={busy}>
            {busy ? "Generating..." : "Generate Quiz"}
          </button>
        </form>
      </div>

      {questions.length > 0 && !result && (
        <div className="pp-spacer" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          {questions.map((q, idx) => (
            <div key={q.id} className="pp-card pp-card-glow-cyan">
              <div className="pp-between">
                <strong>Q{idx + 1}. {q.question_text}</strong>
                <span className="pp-pill">{q.topic} · D{q.difficulty}</span>
              </div>
              <div className="pp-option-grid">
                {["A", "B", "C", "D"].map((opt) => (
                  <button
                    key={opt}
                    type="button"
                    className={`pp-option-btn ${answers[q.id] === opt ? "selected" : ""}`}
                    onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: opt }))}
                  >
                    <strong>{opt}.</strong> {q.options?.[opt]}
                  </button>
                ))}
              </div>
            </div>
          ))}
          <button type="button" className="pp-btn pp-btn-primary" onClick={handleSubmit} disabled={busy}>
            Submit Quiz & Claim XP
          </button>
        </div>
      )}

      {result && (
        <div className="pp-card pp-spacer pp-animate-pop">
          <div className="pp-between">
            <h3 className="pp-card-title" style={{ margin: 0 }}>
              Score: {result.correct_answers} / {result.total_questions} ({result.score_percent}%)
            </h3>
            <span className="pp-pill pp-pill-success">+{result.gamification?.xp_awarded || 0} XP</span>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.7rem", marginTop: "0.9rem" }}>
            {(result.details || []).map((d, i) => (
              <div key={i} className={`pp-alert ${d.is_correct ? "pp-alert-success" : "pp-alert-error"}`} style={{ marginBottom: 0 }}>
                <strong>{d.is_correct ? "✅" : "❌"} {d.question_text}</strong>
                <div>Your answer: <b>{d.selected_option}</b> · Correct: <b>{d.correct_option}</b></div>
                {d.explanation && <div style={{ fontSize: "0.86rem", marginTop: "0.25rem" }}>{d.explanation}</div>}
              </div>
            ))}
          </div>
        </div>
      )}

      {history.length > 0 && (
        <div className="pp-card pp-spacer">
          <h3 className="pp-card-title">Quiz History</h3>
          <div className="pp-table-wrap">
            <table className="pp-table">
              <thead><tr><th>Type</th><th>Topic</th><th>Score</th><th>XP</th></tr></thead>
              <tbody>
                {history.map((h) => (
                  <tr key={h.id}>
                    <td>{h.quiz_type}</td>
                    <td>{h.topic}</td>
                    <td>{h.correct_answers}/{h.total_questions} ({h.score_percent}%)</td>
                    <td>+{h.xp_awarded}</td>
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
