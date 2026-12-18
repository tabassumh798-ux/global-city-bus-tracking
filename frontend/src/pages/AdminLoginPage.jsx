import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Lock, ShieldCheck } from "lucide-react";
import { useAdminAuth } from "../context/AdminAuthContext";

export default function AdminLoginPage() {
  const { loginAdmin } = useAdminAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await loginAdmin(email, password);
      navigate("/admin/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: "calc(100vh - 140px)", display: "grid", placeItems: "center", padding: "40px 20px", background: "linear-gradient(135deg, #0D1E35, #142B4A)" }}>
      <div className="card" style={{ width: "100%", maxWidth: 460, padding: 30 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 14 }}>
          <span
            style={{
              width: 42,
              height: 42,
              borderRadius: 12,
              background: "#142B4A",
              color: "#38BDF8",
              display: "grid",
              placeItems: "center",
            }}
          >
            <ShieldCheck size={22} />
          </span>
          <div>
            <span className="section-kicker" style={{ marginBottom: 2 }}>Restricted Access</span>
            <h1 style={{ fontSize: "1.45rem", margin: 0 }}>Administrator Login</h1>
          </div>
        </div>

        <p style={{ color: "var(--cb-muted)", fontSize: "0.88rem", marginBottom: 18 }}>
          Separate role-based portal for <strong>Super Admin</strong>, <strong>Transport Admin</strong>, and <strong>GPS Operator</strong> personnel. Passenger accounts cannot access this portal.
        </p>

        {error && <div className="alert-banner error" style={{ marginBottom: 14 }}>{error}</div>}

        <form onSubmit={handleSubmit} className="form-grid">
          <div className="form-group">
            <label>Administrator Email</label>
            <input
              className="input"
              type="email"
              required
              placeholder="admin@citybus-transit.example"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input
              className="input"
              type="password"
              required
              placeholder="Enter administrator password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button type="submit" className="btn btn-navy" disabled={submitting}>
            <Lock size={16} /> {submitting ? "Authenticating..." : "Sign In to Admin Control"}
          </button>
        </form>

        <div style={{ marginTop: 18, paddingTop: 14, borderTop: "1px solid var(--cb-border)", fontSize: "0.82rem", color: "var(--cb-muted)", display: "flex", justifyContent: "space-between" }}>
          <span>Provisioned via <code>scripts/seed_admin.py</code></span>
          <Link to="/" style={{ color: "var(--cb-secondary)", fontWeight: 600 }}>&larr; Public Site</Link>
        </div>
      </div>
    </div>
  );
}
