import { useEffect, useState } from "react";
import { Save } from "lucide-react";
import { api } from "../api/client";

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export default function AdminSchedulesPage() {
  const [schedules, setSchedules] = useState([]);
  const [buses, setBuses] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [form, setForm] = useState({
    bus_id: "",
    route_id: "",
    departure_time: "06:00",
    arrival_time: "22:00",
    operating_days: DAYS,
    schedule_status: "Active",
  });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [sRes, bRes, rRes] = await Promise.all([
      api.get("/api/admin/schedules", "admin"),
      api.get("/api/admin/buses", "admin"),
      api.get("/api/admin/routes", "admin"),
    ]);
    setSchedules(sRes.schedules || []);
    setBuses(bRes.buses || []);
    setRoutes(rRes.routes || []);
    if (!form.bus_id && bRes.buses?.length) {
      const b = bRes.buses[0];
      setForm((prev) => ({
        ...prev,
        bus_id: b.bus_id,
        route_id: b.route_id || "",
        departure_time: b.departure_time || "06:00",
        arrival_time: b.arrival_time || "22:00",
      }));
    }
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const toggleDay = (day) => {
    setForm((prev) => {
      const exists = prev.operating_days.includes(day);
      return {
        ...prev,
        operating_days: exists
          ? prev.operating_days.filter((d) => d !== day)
          : [...prev.operating_days, day],
      };
    });
  };

  const submit = async (e) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await api.put(`/api/admin/buses/${form.bus_id}/schedule`, form, "admin");
      setMsg(`Updated schedule for ${form.bus_id}`);
      load();
    } catch (error) {
      setErr(error.message);
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>Bus Schedule Management</h1>
      {msg && <div className="alert-banner real" style={{ marginBottom: 14 }}>{msg}</div>}
      {err && <div className="alert-banner error" style={{ marginBottom: 14 }}>{err}</div>}

      <form className="card" onSubmit={submit} style={{ marginBottom: 22 }}>
        <h3 style={{ marginBottom: 14 }}>Update Departure &amp; Arrival Timings</h3>
        <div className="grid-4">
          <div className="form-group">
            <label>Select Bus</label>
            <select
              className="select"
              value={form.bus_id}
              onChange={(e) => {
                const b = buses.find((x) => x.bus_id === e.target.value);
                setForm({
                  ...form,
                  bus_id: e.target.value,
                  route_id: b?.route_id || form.route_id,
                  departure_time: b?.departure_time || form.departure_time,
                  arrival_time: b?.arrival_time || form.arrival_time,
                });
              }}
            >
              {buses.map((b) => <option key={b.bus_id} value={b.bus_id}>{b.bus_number} ({b.bus_id})</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Route</label>
            <select className="select" value={form.route_id} onChange={(e) => setForm({ ...form, route_id: e.target.value })}>
              {routes.map((r) => <option key={r.route_id} value={r.route_id}>{r.route_id}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Departure Time</label>
            <input className="input" value={form.departure_time} onChange={(e) => setForm({ ...form, departure_time: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Arrival Time</label>
            <input className="input" value={form.arrival_time} onChange={(e) => setForm({ ...form, arrival_time: e.target.value })} />
          </div>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center", marginTop: 14 }}>
          <strong style={{ fontSize: "0.85rem" }}>Operating Days:</strong>
          {DAYS.map((d) => (
            <button
              key={d}
              type="button"
              className={`btn btn-sm ${form.operating_days.includes(d) ? "btn-navy" : "btn-outline"}`}
              onClick={() => toggleDay(d)}
            >
              {d}
            </button>
          ))}
        </div>

        <button type="submit" className="btn btn-primary btn-sm" style={{ marginTop: 16 }}>
          <Save size={15} /> Save Schedule
        </button>
      </form>

      <div className="card table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Schedule ID</th>
              <th>Bus ID</th>
              <th>Route ID</th>
              <th>Departure</th>
              <th>Arrival</th>
              <th>Operating Days</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {schedules.map((s) => (
              <tr key={s.schedule_id}>
                <td><code>{s.schedule_id}</code></td>
                <td><strong>{s.bus_id}</strong></td>
                <td>{s.route_id}</td>
                <td>{s.departure_time}</td>
                <td>{s.arrival_time}</td>
                <td>{(s.operating_days || []).join(", ")}</td>
                <td><span className="badge badge-success">{s.schedule_status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
