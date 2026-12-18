import { useEffect, useState } from "react";
import { Plus, PowerOff, Save, Trash2 } from "lucide-react";
import { api } from "../api/client";
import { OperatingBadge } from "../components/StatusBadge";

const BUS_TYPES = [
  "City Public Transport Bus",
  "Electric Bus",
  "AC City Bus",
  "Non-AC Public Bus",
  "Double-Decker Bus",
  "School Bus",
  "Luxury Coach",
  "Intercity Bus",
  "Modern Electric Bus",
  "Articulated City Bus",
];

const EMPTY_FORM = {
  bus_number: "",
  bus_type: "City Public Transport Bus",
  route_id: "",
  city: "",
  country: "",
  capacity: 50,
  operating_status: "Operating",
  service_availability: "Available",
  departure_time: "06:00",
  arrival_time: "22:00",
};

export default function AdminBusesPage() {
  const [buses, setBuses] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [bRes, rRes] = await Promise.all([
      api.get("/api/admin/buses", "admin"),
      api.get("/api/admin/routes", "admin"),
    ]);
    setBuses(bRes.buses || []);
    setRoutes(rRes.routes || []);
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      if (editingId) {
        await api.put(`/api/admin/buses/${editingId}`, form, "admin");
        setMsg(`Updated bus ${form.bus_number}`);
      } else {
        await api.post("/api/admin/buses", form, "admin");
        setMsg(`Added new bus ${form.bus_number}`);
      }
      setEditingId(null);
      setForm(EMPTY_FORM);
      load();
    } catch (error) {
      setErr(error.message);
    }
  };

  const startEdit = (bus) => {
    setEditingId(bus.bus_id);
    setForm({
      bus_number: bus.bus_number || "",
      bus_type: bus.bus_type || "City Public Transport Bus",
      route_id: bus.route_id || "",
      city: bus.city || "",
      country: bus.country || "",
      capacity: bus.capacity || 50,
      operating_status: bus.operating_status || "Operating",
      service_availability: bus.service_availability || "Available",
      departure_time: bus.departure_time || "06:00",
      arrival_time: bus.arrival_time || "22:00",
    });
  };

  const deactivateBus = async (busId) => {
    await api.del(`/api/admin/buses/${busId}?mode=deactivate`, "admin");
    setMsg(`Deactivated ${busId}`);
    load();
  };

  const deleteBus = async (busId) => {
    await api.del(`/api/admin/buses/${busId}`, "admin");
    setMsg(`Deleted ${busId}`);
    load();
  };

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>Bus Management</h1>
      {msg && <div className="alert-banner real" style={{ marginBottom: 14 }}>{msg}</div>}
      {err && <div className="alert-banner error" style={{ marginBottom: 14 }}>{err}</div>}

      <form className="card" onSubmit={submit} style={{ marginBottom: 22 }}>
        <h3 style={{ marginBottom: 14 }}>{editingId ? `Edit Bus (${editingId})` : "Register New Bus"}</h3>
        <div className="grid-4">
          <div className="form-group">
            <label>Bus Number</label>
            <input className="input" required value={form.bus_number} onChange={(e) => setForm({ ...form, bus_number: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Bus Type</label>
            <select className="select" value={form.bus_type} onChange={(e) => setForm({ ...form, bus_type: e.target.value })}>
              {BUS_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Assigned Route</label>
            <select className="select" value={form.route_id} onChange={(e) => setForm({ ...form, route_id: e.target.value })}>
              <option value="">Unassigned</option>
              {routes.map((r) => <option key={r.route_id} value={r.route_id}>{r.route_id} — {r.city}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Operating Status</label>
            <select className="select" value={form.operating_status} onChange={(e) => setForm({ ...form, operating_status: e.target.value })}>
              <option value="Operating">Operating</option>
              <option value="Delayed">Delayed</option>
              <option value="Maintenance">Maintenance</option>
              <option value="Inactive">Inactive</option>
            </select>
          </div>
          <div className="form-group">
            <label>City</label>
            <input className="input" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Country</label>
            <input className="input" value={form.country} onChange={(e) => setForm({ ...form, country: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Departure Timing</label>
            <input className="input" value={form.departure_time} onChange={(e) => setForm({ ...form, departure_time: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Arrival Timing</label>
            <input className="input" value={form.arrival_time} onChange={(e) => setForm({ ...form, arrival_time: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Service Availability</label>
            <select className="select" value={form.service_availability} onChange={(e) => setForm({ ...form, service_availability: e.target.value })}>
              <option value="Available">Available</option>
              <option value="Limited">Limited</option>
              <option value="Unavailable">Unavailable</option>
            </select>
          </div>
        </div>
        <div style={{ display: "flex", gap: 10, marginTop: 16 }}>
          <button type="submit" className="btn btn-primary btn-sm">
            {editingId ? <><Save size={15} /> Save Changes</> : <><Plus size={15} /> Add Bus</>}
          </button>
          {editingId && (
            <button type="button" className="btn btn-outline btn-sm" onClick={() => { setEditingId(null); setForm(EMPTY_FORM); }}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="card table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Bus ID</th>
              <th>Number</th>
              <th>Type</th>
              <th>Route</th>
              <th>City / Country</th>
              <th>Timings</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {buses.map((b) => (
              <tr key={b.bus_id}>
                <td><code>{b.bus_id}</code></td>
                <td><strong>{b.bus_number}</strong></td>
                <td>{b.bus_type}</td>
                <td>{b.route_id || "—"}</td>
                <td>{b.city}, {b.country}</td>
                <td>{b.departure_time} - {b.arrival_time}</td>
                <td><OperatingBadge status={b.operating_status} /></td>
                <td style={{ display: "flex", gap: 6 }}>
                  <button type="button" className="btn btn-outline btn-sm" onClick={() => startEdit(b)}>Edit</button>
                  <button type="button" className="btn btn-outline btn-sm" title="Deactivate" onClick={() => deactivateBus(b.bus_id)}><PowerOff size={14} /></button>
                  <button type="button" className="btn btn-danger btn-sm" title="Delete" onClick={() => deleteBus(b.bus_id)}><Trash2 size={14} /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
