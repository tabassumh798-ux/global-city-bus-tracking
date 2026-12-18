import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Bell, Trash2, UserCheck } from "lucide-react";
import { api } from "../api/client";
import { usePassengerAuth } from "../context/AuthContext";

export function PassengerLoginPage() {
  const { login } = usePassengerAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await login(email, password);
      navigate("/alerts");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="container" style={{ maxWidth: 460, padding: "56px 20px" }}>
      <div className="card">
        <span className="section-kicker">Passenger Portal</span>
        <h1 style={{ fontSize: "1.6rem", marginBottom: 6 }}>User Login</h1>
        <p style={{ color: "var(--cb-muted)", fontSize: "0.9rem", marginBottom: 20 }}>
          Sign in to manage route alert subscriptions and track your daily commute.
        </p>

        {error && <div className="alert-banner error" style={{ marginBottom: 14 }}>{error}</div>}

        <form onSubmit={handleSubmit} className="form-grid">
          <div className="form-group">
            <label>Email Address</label>
            <input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input className="input" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} />
          </div>
          <button type="submit" className="btn btn-primary">Sign In</button>
        </form>

        <div style={{ marginTop: 18, fontSize: "0.86rem", color: "var(--cb-muted)", display: "flex", justifyContent: "space-between" }}>
          <span>New commuter? <Link to="/register" style={{ color: "var(--cb-secondary)", fontWeight: 600 }}>Register</Link></span>
          <Link to="/admin/login" style={{ color: "var(--cb-primary)", fontWeight: 600 }}>Admin Login &rarr;</Link>
        </div>
      </div>
    </div>
  );
}

export function PassengerRegisterPage() {
  const { register } = usePassengerAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ full_name: "", email: "", phone: "", city: "", password: "" });
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await register(form);
      navigate("/alerts");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="container" style={{ maxWidth: 500, padding: "48px 20px" }}>
      <div className="card">
        <span className="section-kicker">Join CITY BUS</span>
        <h1 style={{ fontSize: "1.6rem", marginBottom: 6 }}>Create Passenger Account</h1>
        <p style={{ color: "var(--cb-muted)", fontSize: "0.9rem", marginBottom: 20 }}>
          Receive email notifications via Amazon SNS when routes change or buses are delayed.
        </p>

        {error && <div className="alert-banner error" style={{ marginBottom: 14 }}>{error}</div>}

        <form onSubmit={handleSubmit} className="form-grid">
          <div className="form-group">
            <label>Full Name</label>
            <input className="input" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Email</label>
            <input className="input" type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div className="grid-2">
            <div className="form-group">
              <label>City</label>
              <input className="input" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Phone (Optional)</label>
              <input className="input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            </div>
          </div>
          <div className="form-group">
            <label>Password (min 8 characters)</label>
            <input className="input" type="password" minLength={8} required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </div>
          <button type="submit" className="btn btn-primary">Create Account</button>
        </form>
      </div>
    </div>
  );
}

export function PassengerAlertsPage() {
  const { user } = usePassengerAuth();
  const [routes, setRoutes] = useState([]);
  const [subs, setSubs] = useState([]);
  const [publicAlerts, setPublicAlerts] = useState([]);
  const [selectedRoute, setSelectedRoute] = useState("");
  const [msg, setMsg] = useState("");

  const loadAll = async () => {
    const [rtRes, pubRes] = await Promise.all([
      api.get("/api/routes"),
      api.get("/api/alerts/public"),
    ]);
    setRoutes(rtRes.routes || []);
    setPublicAlerts(pubRes.alerts || []);
    if (rtRes.routes?.length && !selectedRoute) setSelectedRoute(rtRes.routes[0].route_id);
    if (user) {
      const subRes = await api.get("/api/alerts/subscriptions", "passenger");
      setSubs(subRes.subscriptions || []);
    }
  };

  useEffect(() => {
    loadAll().catch(() => {});
  }, [user]);

  const subscribe = async (e) => {
    e.preventDefault();
    if (!selectedRoute) return;
    const res = await api.post("/api/alerts/subscribe", { route_id: selectedRoute, email: user.email }, "passenger");
    setMsg(`Subscribed to ${selectedRoute} (${res.subscription.sns_status})`);
    loadAll();
  };

  const unsubscribe = async (id) => {
    await api.del(`/api/alerts/subscriptions/${id}`, "passenger");
    loadAll();
  };

  return (
    <div className="container" style={{ padding: "32px 20px" }}>
      <h1 style={{ marginBottom: 6 }}>Passenger Alerts &amp; Subscriptions</h1>
      <p style={{ color: "var(--cb-muted)", marginBottom: 24 }}>
        Stay informed about bus delays, route modifications, and service disruptions.
      </p>

      {msg && <div className="alert-banner real" style={{ marginBottom: 16 }}>{msg}</div>}

      <div className="grid-2">
        <div className="card">
          <h3 style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <UserCheck size={18} color="#2697E8" /> My Route Alert Subscriptions
          </h3>
          {user ? (
            <>
              <form onSubmit={subscribe} style={{ display: "flex", gap: 8, marginBottom: 18 }}>
                <select className="select" value={selectedRoute} onChange={(e) => setSelectedRoute(e.target.value)}>
                  {routes.map((r) => (
                    <option key={r.route_id} value={r.route_id}>{r.route_id} — {r.route_name}</option>
                  ))}
                </select>
                <button type="submit" className="btn btn-primary btn-sm">Subscribe</button>
              </form>
              {subs.length === 0 ? (
                <p style={{ color: "var(--cb-muted)", fontSize: "0.88rem" }}>No active subscriptions yet.</p>
              ) : (
                <div style={{ display: "grid", gap: 8 }}>
                  {subs.map((s) => (
                    <div key={s.subscription_id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: 10, border: "1px solid var(--cb-border)", borderRadius: 10 }}>
                      <div>
                        <strong>{s.route_id}</strong> &bull; {s.email}
                        <div style={{ fontSize: "0.76rem", color: "var(--cb-muted)" }}>SNS Status: {s.sns_status}</div>
                      </div>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => unsubscribe(s.subscription_id)}>
                        <Trash2 size={14} />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </>
          ) : (
            <p>Please <Link to="/login" style={{ color: "var(--cb-secondary)", fontWeight: 700 }}>log in</Link> to manage email alert subscriptions.</p>
          )}
        </div>

        <div className="card">
          <h3 style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <Bell size={18} color="#EA580C" /> Latest Transit Service Alerts
          </h3>
          {publicAlerts.length === 0 ? (
            <p style={{ color: "var(--cb-muted)", fontSize: "0.88rem" }}>No service disruptions reported.</p>
          ) : (
            <div style={{ display: "grid", gap: 10 }}>
              {publicAlerts.map((a) => (
                <div key={a.notification_id} style={{ padding: 12, borderRadius: 10, background: "#F8FAFC", border: "1px solid var(--cb-border)" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                    <span className="badge badge-warning">{a.notification_type}</span>
                    <span style={{ fontSize: "0.76rem", color: "var(--cb-muted)" }}>{a.route_id}</span>
                  </div>
                  <strong>{a.title}</strong>
                  <p style={{ margin: "4px 0 0", fontSize: "0.85rem", color: "var(--cb-muted)" }}>{a.message}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
