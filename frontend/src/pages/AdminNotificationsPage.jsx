import { useEffect, useState } from "react";
import { Send } from "lucide-react";
import { api } from "../api/client";

const TYPES = [
  "Route Change",
  "Bus Delay",
  "Service Disruption",
  "Schedule Update",
  "Announcement",
];

export default function AdminNotificationsPage() {
  const [notifications, setNotifications] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [buses, setBuses] = useState([]);
  const [form, setForm] = useState({
    title: "",
    message: "",
    notification_type: "Bus Delay",
    route_id: "",
    bus_id: "",
  });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [nRes, rRes, bRes] = await Promise.all([
      api.get("/api/admin/notifications", "admin"),
      api.get("/api/admin/routes", "admin"),
      api.get("/api/admin/buses", "admin"),
    ]);
    setNotifications(nRes.notifications || []);
    setRoutes(rRes.routes || []);
    setBuses(bRes.buses || []);
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      const res = await api.post("/api/admin/notifications", form, "admin");
      setMsg(`Notification published: ${res.notification.delivery_status}`);
      setForm({ title: "", message: "", notification_type: "Bus Delay", route_id: "", bus_id: "" });
      load();
    } catch (error) {
      setErr(error.message);
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>Amazon SNS Notification Center</h1>
      {msg && <div className="alert-banner real" style={{ marginBottom: 14 }}>{msg}</div>}
      {err && <div className="alert-banner error" style={{ marginBottom: 14 }}>{err}</div>}

      <form className="card" onSubmit={submit} style={{ marginBottom: 22 }}>
        <h3 style={{ marginBottom: 14 }}>Broadcast Transit Alert via Amazon SNS</h3>
        <div className="grid-3">
          <div className="form-group">
            <label>Notification Type</label>
            <select className="select" value={form.notification_type} onChange={(e) => setForm({ ...form, notification_type: e.target.value })}>
              {TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Target Route (Optional)</label>
            <select className="select" value={form.route_id} onChange={(e) => setForm({ ...form, route_id: e.target.value })}>
              <option value="">All Routes</option>
              {routes.map((r) => <option key={r.route_id} value={r.route_id}>{r.route_id} — {r.city}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Target Bus (Optional)</label>
            <select className="select" value={form.bus_id} onChange={(e) => setForm({ ...form, bus_id: e.target.value })}>
              <option value="">All Buses</option>
              {buses.map((b) => <option key={b.bus_id} value={b.bus_id}>{b.bus_number} ({b.bus_id})</option>)}
            </select>
          </div>
        </div>

        <div className="form-grid" style={{ marginTop: 12 }}>
          <div className="form-group">
            <label>Alert Title</label>
            <input className="input" required placeholder="e.g. Route M15 Detour Due to City Parade" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Message Body</label>
            <textarea className="textarea" rows={3} required placeholder="Provide details, expected delay, and alternate stops..." value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} />
          </div>
        </div>

        <button type="submit" className="btn btn-primary" style={{ marginTop: 14 }}>
          <Send size={15} /> Publish Email Alert via SNS
        </button>
      </form>

      <div className="card table-wrap">
        <h3 style={{ marginBottom: 12 }}>Notification Delivery Log</h3>
        <table className="data-table">
          <thead>
            <tr>
              <th>Type</th>
              <th>Title</th>
              <th>Target</th>
              <th>Recipients</th>
              <th>Delivery Status</th>
              <th>Sent At</th>
            </tr>
          </thead>
          <tbody>
            {notifications.map((n) => (
              <tr key={n.notification_id}>
                <td><span className="badge badge-warning">{n.notification_type}</span></td>
                <td><strong>{n.title}</strong></td>
                <td>{n.route_id} / {n.bus_id}</td>
                <td>{n.recipient_count}</td>
                <td><span className="badge badge-success">{n.delivery_status}</span></td>
                <td style={{ fontSize: "0.8rem" }}>{new Date(n.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
