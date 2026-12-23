import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import { useAuth } from "../context/AuthContext";

const COMPANY_LIST = ["TCS", "Infosys", "Wipro", "Zoho", "Cognizant", "Accenture", "Amazon", "Microsoft", "Freshworks", "HCL"];

export default function ProfilePage() {
  const { user, setUser } = useAuth();
  const [form, setForm] = useState({
    full_name: "",
    college: "",
    degree: "B.E.",
    branch: "",
    graduation_year: 2027,
    cgpa: 0,
    target_role: "",
    target_companies: [],
    preferred_language: "bilingual",
    bio: "",
  });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const p = user?.profile || {};
    setForm({
      full_name: user?.full_name || "",
      college: p.college || "",
      degree: p.degree || "B.E.",
      branch: p.branch || "",
      graduation_year: p.graduation_year || 2027,
      cgpa: Number(p.cgpa || 0),
      target_role: p.target_role || "",
      target_companies: p.target_companies || [],
      preferred_language: p.preferred_language || "bilingual",
      bio: p.bio || "",
    });
  }, [user]);

  const toggleCompany = (name) => {
    setForm((prev) => ({
      ...prev,
      target_companies: prev.target_companies.includes(name)
        ? prev.target_companies.filter((c) => c !== name)
        : [...prev.target_companies, name],
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    setSaving(true);
    try {
      const updated = await apiFetch("/api/profile", {
        method: "PUT",
        body: {
          ...form,
          graduation_year: Number(form.graduation_year),
          cgpa: Number(form.cgpa),
        },
      });
      setUser(updated);
      setMsg("Profile saved successfully!");
    } catch (error) {
      setErr(error.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <h1>👤 Student Profile</h1>
      <p className="pp-muted">AI agents use your target role, companies, and language preference to personalize prep.</p>
      {msg && <div className="pp-alert pp-alert-success">{msg}</div>}
      {err && <div className="pp-alert pp-alert-error">{err}</div>}

      <div className="pp-card pp-spacer pp-card-glow-cyan">
        <form className="pp-form" onSubmit={handleSubmit}>
          <div className="pp-grid-2">
            <div className="pp-field">
              <label>Full Name</label>
              <input className="pp-input" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>College / University</label>
              <input className="pp-input" value={form.college} onChange={(e) => setForm({ ...form, college: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>Degree</label>
              <input className="pp-input" value={form.degree} onChange={(e) => setForm({ ...form, degree: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>Branch / Specialization</label>
              <input className="pp-input" value={form.branch} onChange={(e) => setForm({ ...form, branch: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>Graduation Year</label>
              <input className="pp-input" type="number" min="2000" max="2035" value={form.graduation_year} onChange={(e) => setForm({ ...form, graduation_year: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>CGPA (out of 10)</label>
              <input className="pp-input" type="number" step="0.01" min="0" max="10" value={form.cgpa} onChange={(e) => setForm({ ...form, cgpa: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>Target Role</label>
              <input className="pp-input" placeholder="e.g., AI/ML Engineer, Backend Developer" value={form.target_role} onChange={(e) => setForm({ ...form, target_role: e.target.value })} />
            </div>
            <div className="pp-field">
              <label>Preferred Language</label>
              <select className="pp-select" value={form.preferred_language} onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}>
                <option value="bilingual">Bilingual (Tamil + English)</option>
                <option value="en">English</option>
                <option value="ta">தமிழ் (Tamil)</option>
              </select>
            </div>
          </div>

          <div className="pp-field">
            <label>Target Companies</label>
            <div className="pp-pills-wrap">
              {COMPANY_LIST.map((comp) => {
                const active = form.target_companies.includes(comp);
                return (
                  <button
                    key={comp}
                    type="button"
                    className={`pp-btn pp-btn-sm ${active ? "pp-btn-primary" : "pp-btn-secondary"}`}
                    onClick={() => toggleCompany(comp)}
                  >
                    {active ? "✓ " : ""}{comp}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="pp-field">
            <label>Short Bio / Placement Goals</label>
            <textarea className="pp-textarea" value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} placeholder="Share your strengths, interests, and goals..." />
          </div>

          <button type="submit" className="pp-btn pp-btn-primary" disabled={saving}>
            {saving ? "Saving..." : "Save Profile"}
          </button>
        </form>
      </div>
    </div>
  );
}
