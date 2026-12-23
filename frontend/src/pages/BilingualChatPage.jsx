import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import AudioRecorder from "../components/AudioRecorder";
import VoiceOrb from "../components/VoiceOrb";

const STORAGE_KEY = "preppilot_chat_history";

export default function BilingualChatPage() {
  const [language, setLanguage] = useState("bilingual");
  const [messages, setMessages] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [audioUrl, setAudioUrl] = useState(null);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(messages.slice(-40)));
    } catch {}
  }, [messages]);

  useEffect(() => {
    return () => {
      if (audioUrl) URL.revokeObjectURL(audioUrl);
    };
  }, [audioUrl]);

  const sendMessage = async (e) => {
    e?.preventDefault();
    if (!input.trim()) return;
    const text = input.trim();
    setInput("");
    setError("");
    setMessages((prev) => [...prev, { role: "user", content: text, lang: language }]);
    setBusy(true);
    try {
      const data = await apiFetch("/api/chat/message", {
        method: "POST",
        body: { message: text, language },
      });
      setMessages((prev) => [...prev, { role: "assistant", content: data.reply, lang: data.language }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const playReply = async (text) => {
    setError("");
    try {
      const blob = await apiFetch("/api/voice/tts", { method: "POST", body: { text } });
      if (audioUrl) URL.revokeObjectURL(audioUrl);
      setAudioUrl(URL.createObjectURL(blob));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="pp-between">
        <div>
          <h1>💬 Tamil + English AI Chatbot</h1>
          <p className="pp-muted">Ask coding, SQL, aptitude, resume, or HR doubts in Tamil, English, or mixed Tanglish with voice I/O.</p>
        </div>
        <div className="pp-row">
          <div className="pp-seg-group">
            {[["en", "EN"], ["ta", "தமிழ்"], ["bilingual", "Tanglish"]].map(([val, lbl]) => (
              <button key={val} type="button" className={`pp-seg-btn ${language === val ? "active" : ""}`} onClick={() => setLanguage(val)}>
                {lbl}
              </button>
            ))}
          </div>
          <button type="button" className="pp-btn pp-btn-secondary pp-btn-sm" onClick={() => setMessages([])}>Clear</button>
        </div>
      </div>

      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      <div className="pp-card pp-spacer pp-card-glow-cyan">
        <VoiceOrb active={busy || Boolean(audioUrl)} caption={busy ? "PrepPilot Mentor is replying..." : "Ask anything in தமிழ், English, or Tanglish"} />
        <div className="pp-chat-box">
          {messages.length === 0 && (
            <div className="pp-muted" style={{ textAlign: "center", padding: "2rem 0" }}>
              Try: <em>"Binary search-ஐ easy Tamil + English-ல explain பண்ணு"</em> or <em>"Give me 3 SQL join interview tips"</em>
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`pp-msg ${m.role === "user" ? "pp-msg-user" : "pp-msg-ai"}`}>
              <div className="pp-between" style={{ marginBottom: "0.2rem" }}>
                <span className="pp-msg-meta">{m.role === "user" ? "You" : "PrepPilot Mentor"} · {(m.lang || "").toUpperCase()}</span>
                {m.role === "assistant" && (
                  <button type="button" className="pp-btn pp-btn-secondary pp-btn-sm" style={{ padding: "0.15rem 0.45rem", fontSize: "0.72rem" }} onClick={() => playReply(m.content)}>
                    🔊 Listen
                  </button>
                )}
              </div>
              {m.content}
            </div>
          ))}
        </div>

        {audioUrl && <audio controls autoPlay src={audioUrl} style={{ width: "100%", marginBottom: "0.7rem" }} />}

        <form className="pp-row" onSubmit={sendMessage}>
          <input
            className="pp-input"
            style={{ flex: 1, minWidth: 220 }}
            placeholder="Ask in Tamil, English, or Tanglish..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={busy}
          />
          <AudioRecorder language={language} onTranscript={(t) => setInput((prev) => (prev ? `${prev} ${t}` : t))} disabled={busy} />
          <button type="submit" className="pp-btn pp-btn-primary" disabled={busy || !input.trim()}>
            {busy ? "Sending..." : "Send"}
          </button>
        </form>
      </div>
    </div>
  );
}
