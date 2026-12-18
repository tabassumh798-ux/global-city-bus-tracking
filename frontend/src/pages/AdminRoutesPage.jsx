import { useEffect, useState } from "react";
import { Plus, Save, Trash2 } from "lucide-react";
import { api } from "../api/client";

const EMPTY_ROUTE = {
  route_id: "",
  route_name: "",
  origin: "",
  destination: "",
  city: "",
  country: "",
  estimated_duration_min: 45,
  service_availability: "Daily 05:30 - 23:30",
  stops: [],
};

export default function AdminRoutesPage() {
  const [routes, setRoutes] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_ROUTE);
  const [stopDraft, setStopDraft] = useState({ name: "", lat: "", lon: "" });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const res = await api.get("/api/admin/routes", "admin");
    setRoutes(res.routes || []);
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const addStop = () => {
    if (!stopDraft.name || !stopDraft.lat || !stopDraft.lon) return;
    const nextStop = {
      stop_id: `STP-${Date.now().toString().slice(-4)}`,
      name: stopDraft.name,
      lat: Number(stopDraft.lat),
      lon: Number(stopDraft.lon),
    };
    setForm((prev) => ({ ...prev, stops: [...(prev.stops || []), nextStop] }));
    setStopDraft({ name: "", lat: "", lon: "" });
  };

  const removeStop = (idx) => {
    setForm((prev) => ({
      ...prev,
      stops: (prev.stops || []).filter((_, i) => i !== idx),
    }));
  };

  const submit = async (e) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      if (editingId) {
        await api.put(`/api/admin/routes/${editingId}`, form, "admin");
        setMsg(`Updated route ${editingId}`);
      } else {
        await api.post("/api/admin/routes", form, "admin");
        setMsg(`Created route ${form.route_name}`);
      }
      setEditingId(null);
      setForm(EMPTY_ROUTE);
      load();
    } catch (error) {
      setErr(error.message);
    }
  };

  const editRoute = (r) => {
    setEditingId(r.route_id);
    setForm({
      route_id: r.route_id,
      route_name: r.route_name,
      origin: r.origin,
      destination: r.destination,
      city: r.city,
      country: r.country,
      estimated_duration_min: r.estimated_duration_min || 45,
      service_availability: r.service_availability || "Daily",
      stops: r.stops || [],
    });
  };

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>Route &amp; Bus Stop Management</h1>
      {msg && <div className="alert-banner real" style={{ marginBottom: 14 }}>{msg}</div>}
      {err && <div className="alert-banner error" style={{ marginBottom: 14 }}>{err}</div>}

      <form className="card" onSubmit={submit} style={{ marginBottom: 22 }}>
        <h3 style={{ marginBottom: 14 }}>{editingId ? `Edit Route (${editingId})` : "Create New Route"}</h3>
        <div className="grid-4">
          <div className="form-group">
            <label>Route ID</label>
            <input className="input" disabled={Boolean(editingId)} placeholder="Auto or RT-XXX" value={form.route_id} onChange={(e) => setForm({ ...form, route_id: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Route Name</label>
            <input className="input" required value={form.route_name} onChange={(e) => setForm({ ...form, route_name: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Starting Location (Origin)</label>
            <input className="input" required value={form.origin} onChange={(e) => setForm({ ...form, origin: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Destination</label>
            <input className="input" required value={form.destination} onChange={(e) => setForm({ ...form, destination: e.target.value })} />
          </div>
          <div className="form-group">
            <label>City</label>
            <input className="input" required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Country</label>
            <input className="input" required value={form.country} onChange={(e) => setForm({ ...form, country: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Estimated Duration (min)</label>
            <input className="input" type="number" min={5} value={form.estimated_duration_min} onChange={(e) => setForm({ ...form, estimated_duration_min: Number(e.target.value) })} />
          </div>
          <div className="form-group">
            <label>Service Availability</label>
            <input className="input" value={form.service_availability} onChange={(e) => setForm({ ...form, service_availability: e.target.value })} />
          </div>
        </div>

        {/* Bus Stop Editor */}
        <div style={{ marginTop: 18, paddingTop: 14, borderTop: "1px solid var(--cb-border)" }}>
          <h4 style={{ marginBottom: 10 }}>Bus Stops ({form.stops?.length || 0})</h4>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
            {(form.stops || []).map((s, idx) => (
              <span key={s.stop_id || idx} className="badge badge-navy" style={{ gap: 8 }}>
                {idx + 1}. {s.name} ({s.lat}, {s.lon})
                <button type="button" onClick={() => removeStop(idx)} style={{ background: "none", border: "none", cursor: "pointer", color: "#DC2626", padding: 0 }}>
                  <Trash2 size={12} />
                </button>
              </span>
            ))}
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <input className="input" style={{ maxWidth: 220 }} placeholder="Stop Name" value={stopDraft.name} onChange={(e) => setStopDraft({ ...stopDraft, name: e.target.value })} />
            <input className="input" style={{ maxWidth: 140 }} placeholder="Latitude" type="number" step="any" value={stopDraft.lat} onChange={(e) => setStopDraft({ ...stopDraft, lat: e.target.value })} />
            <input className="input" style={{ maxWidth: 140 }} placeholder="Longitude" type="number" step="any" value={stopDraft.lon} onChange={(e) => setStopDraft({ ...stopDraft, lon: e.target.value })} />
            <button type="button" className="btn btn-outline btn-sm" onClick={addStop}>
              <Plus size={14} /> Add Stop
            </button>
          </div>
        </div>

        <div style={{ display: "flex", gap: 10, marginTop: 18 }}>
          <button type="submit" className="btn btn-primary btn-sm">
            {editingId ? <><Save size={15} /> Update Route</> : <><Plus size={15} /> Create Route</>}
          </button>
          {editingId && (
            <button type="button" className="btn btn-outline btn-sm" onClick={() => { setEditingId(null); setForm(EMPTY_ROUTE); }}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="card table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Route ID</th>
              <th>Name</th>
              <th>Origin &rarr; Destination</th>
              <th>City / Country</th>
              <th>Duration</th>
              <th>Stops</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {routes.map((r) => (
              <tr key={r.route_id}>
                <td><code>{r.route_id}</code></td>
                <td><strong>{r.route_name}</strong></td>
                <td>{r.origin} &rarr; {r.destination}</td>
                <td>{r.city}, {r.country}</td>
                <td>{r.estimated_duration_min} min</td>
                <td>{r.stops?.length || 0}</td>
                <td>
                  <button type="button" className="btn btn-outline btn-sm" onClick={() => editRoute(r)}>Edit Stops &amp; Details</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
