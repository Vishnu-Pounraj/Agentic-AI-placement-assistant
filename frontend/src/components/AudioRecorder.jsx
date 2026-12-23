import React, { useRef, useState } from "react";
import { apiFetch } from "../api/client";

export default function AudioRecorder({ language = "en", onTranscript, disabled = false }) {
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const mediaRef = useRef(null);
  const chunksRef = useRef([]);

  const start = async () => {
    setError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
        const form = new FormData();
        form.append("audio", blob, "recording.webm");
        form.append("language", language === "bilingual" ? "auto" : language);
        setBusy(true);
        try {
          const data = await apiFetch("/api/voice/stt", { method: "POST", body: form, isFormData: true });
          if (data?.text && onTranscript) onTranscript(data.text);
        } catch (err) {
          setError(err.message);
        } finally {
          setBusy(false);
        }
      };
      mediaRef.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      setError("Microphone permission denied or unavailable.");
    }
  };

  const stop = () => {
    if (mediaRef.current && recording) {
      mediaRef.current.stop();
      setRecording(false);
    }
  };

  return (
    <div style={{ display: "inline-flex", flexDirection: "column", gap: "0.25rem" }}>
      <button
        type="button"
        className={`pp-btn pp-btn-sm ${recording ? "pp-btn-danger pp-animate-pulse" : "pp-btn-secondary"}`}
        onClick={recording ? stop : start}
        disabled={disabled || busy}
      >
        {busy ? "⏳ Transcribing..." : recording ? "⏹ Stop Mic" : "🎤 Speak"}
      </button>
      {error && <span style={{ color: "var(--danger)", fontSize: "0.75rem" }}>{error}</span>}
    </div>
  );
}
