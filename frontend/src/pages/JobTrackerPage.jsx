import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";

const STAGES = ["saved", "applied", "assessment", "interview", "offer", "rejected"];

export default function JobTrackerPage() {
  const [apps, setApps] = useState([]);
  const [form, setForm] = useState({ company_name: "", role_title: "", status: "saved", follow_up_date: "", package_lpa: "", notes: "" });
  const [error, setError] = useState("");

  const load = () => {
    apiFetch("/api/tracker").then((d) => setApps(d.applications || [])).catch((e) => setError(e.message));
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await apiFetch("/api/tracker", {
        method: "POST",
        body: {
          ...form,
          follow_up_date: form.follow_up_date || null,
          package_lpa: form.package_lpa ? Number(form.package_lpa) : null,
        },
      });
      setForm({ company_name: "", role_title: "", status: "saved", follow_up_date: "", package_lpa: "", notes: "" });
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const moveStatus = async (id, status) => {
    try {
      await apiFetch(`/api/tracker/${id}`, { method: "PATCH", body: { status } });
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const removeApp = async (id) => {
    try {
      await apiFetch(`/api/tracker/${id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <h1>📋 Job Application Tracker</h1>
      <p className="pp-muted">Track every placement opportunity from Saved to Offer.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      <div className="pp-card pp-card-glow-violet">
        <form className="pp-row" onSubmit={handleAdd}>
          <input className="pp-input" style={{ width: 160 }} required placeholder="Company" value={form.company_name} onChange={(e) => setForm({ ...form, company_name: e.target.value })} />
          <input className="pp-input" style={{ flex: 1, minWidth: 160 }} required placeholder="Role Title" value={form.role_title} onChange={(e) => setForm({ ...form, role_title: e.target.value })} />
          <select className="pp-select" style={{ width: 135 }} value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            {STAGES.map((s) => <option key={s} value={s}>{s.toUpperCase()}</option>)}
          </select>
          <input className="pp-input" style={{ width: 145 }} type="date" value={form.follow_up_date} onChange={(e) => setForm({ ...form, follow_up_date: e.target.value })} />
          <input className="pp-input" style={{ width: 100 }} type="number" step="0.1" placeholder="LPA" value={form.package_lpa} onChange={(e) => setForm({ ...form, package_lpa: e.target.value })} />
          <button type="submit" className="pp-btn pp-btn-primary">Add</button>
        </form>
      </div>

      <div className="pp-kanban pp-spacer">
        {STAGES.map((stage) => {
          const items = apps.filter((a) => a.status === stage);
          return (
            <div key={stage} className="pp-kanban-col">
              <div className="pp-between">
                <strong style={{ fontSize: "0.8rem", textTransform: "uppercase", letterSpacing: "0.05em" }}>{stage}</strong>
                <span className="pp-pill pp-pill-muted">{items.length}</span>
              </div>
              {items.map((a) => (
                <div key={a.id} className="pp-kanban-card">
                  <strong>{a.company_name}</strong>
                  <div className="pp-muted" style={{ fontSize: "0.82rem" }}>{a.role_title}</div>
                  {a.package_lpa && <div style={{ fontSize: "0.78rem", color: "var(--success)", fontWeight: 600 }}>₹{a.package_lpa} LPA</div>}
                  {a.follow_up_date && <div style={{ fontSize: "0.75rem", color: "var(--warning)" }}>Follow-up: {a.follow_up_date}</div>}
                  <div className="pp-row" style={{ marginTop: "0.5rem", gap: "0.35rem" }}>
                    <select className="pp-select" style={{ padding: "0.25rem 0.4rem", fontSize: "0.76rem", flex: 1 }} value={a.status} onChange={(e) => moveStatus(a.id, e.target.value)}>
                      {STAGES.map((s) => <option key={s} value={s}>{s}</option>)}
                    </select>
                    <button type="button" className="pp-btn pp-btn-danger pp-btn-sm" style={{ padding: "0.22rem 0.5rem" }} onClick={() => removeApp(a.id)}>✕</button>
                  </div>
                </div>
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
}
