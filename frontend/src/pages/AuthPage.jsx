import React, { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import AuroraBackdrop from "../components/AuroraBackdrop";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export default function AuthPage() {
  const { user, login, signup } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [tab, setTab] = useState("login");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [confirmPw, setConfirmPw] = useState("");
  const [prefLang, setPrefLang] = useState("bilingual");

  if (user) return <Navigate to="/" replace />;

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await login(email.trim(), password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setError("");
    if (password.length < 6) return setError("Password must be at least 6 characters.");
    if (password !== confirmPw) return setError("Passwords do not match.");
    setBusy(true);
    try {
      await signup({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
        preferred_language: prefLang,
      });
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="pp-auth-page">
      <AuroraBackdrop />
      <button type="button" className="pp-theme-toggle pp-auth-theme-btn" onClick={toggleTheme}>
        {theme === "light" ? "🌙 Neon Dark" : "☀️ Light Glass"}
      </button>
      <div className="pp-auth-card pp-animate-pop">
        <div className="pp-row" style={{ marginBottom: "1rem" }}>
          <div className="pp-brand-logo" style={{ color: "#fff" }}>🚀</div>
          <div>
            <h1 style={{ margin: 0, fontSize: "1.45rem" }}>PrepPilot</h1>
            <div className="pp-muted">AI-Powered Placement Preparation Assistant</div>
          </div>
        </div>

        <div className="pp-tabs">
          <button type="button" className={`pp-tab ${tab === "login" ? "active" : ""}`} onClick={() => { setTab("login"); setError(""); }}>
            Login
          </button>
          <button type="button" className={`pp-tab ${tab === "signup" ? "active" : ""}`} onClick={() => { setTab("signup"); setError(""); }}>
            Sign Up
          </button>
        </div>

        {error && <div className="pp-alert pp-alert-error">{error}</div>}

        {tab === "login" ? (
          <form className="pp-form" onSubmit={handleLogin}>
            <div className="pp-field">
              <label>Email</label>
              <input className="pp-input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="student@college.edu" />
            </div>
            <div className="pp-field">
              <label>Password</label>
              <input className="pp-input" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Enter password" />
            </div>
            <button type="submit" className="pp-btn pp-btn-primary pp-btn-full" disabled={busy}>
              {busy ? "Signing in..." : "Login"}
            </button>
          </form>
        ) : (
          <form className="pp-form" onSubmit={handleSignup}>
            <div className="pp-field">
              <label>Full Name</label>
              <input className="pp-input" required value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="e.g., Brunda Hasini" />
            </div>
            <div className="pp-field">
              <label>Email Address</label>
              <input className="pp-input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="student@college.edu" />
            </div>
            <div className="pp-field">
              <label>Password (min 6 chars)</label>
              <input className="pp-input" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} />
            </div>
            <div className="pp-field">
              <label>Confirm Password</label>
              <input className="pp-input" type="password" required value={confirmPw} onChange={(e) => setConfirmPw(e.target.value)} />
            </div>
            <div className="pp-field">
              <label>Preferred AI Mentor Language</label>
              <select className="pp-select" value={prefLang} onChange={(e) => setPrefLang(e.target.value)}>
                <option value="bilingual">Bilingual (Tamil + English)</option>
                <option value="en">English Only</option>
                <option value="ta">தமிழ் (Tamil)</option>
              </select>
            </div>
            <button type="submit" className="pp-btn pp-btn-primary pp-btn-full" disabled={busy}>
              {busy ? "Creating account..." : "Create Account"}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
