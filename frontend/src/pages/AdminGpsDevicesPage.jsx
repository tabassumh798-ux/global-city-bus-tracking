import { useEffect, useState } from "react";
import { Cpu, KeyRound, ShieldAlert } from "lucide-react";
import { api } from "../api/client";

export default function AdminGpsDevicesPage() {
  const [devices, setDevices] = useState([]);
  const [buses, setBuses] = useState([]);
  const [form, setForm] = useState({ bus_id: "", device_type: "OBD-II Cellular GPS Tracker" });
  const [newKeyInfo, setNewKeyInfo] = useState(null);
  const [err, setErr] = useState("");

  const load = async () => {
    const [dRes, bRes] = await Promise.all([
      api.get("/api/admin/gps/devices", "admin"),
      api.get("/api/admin/buses", "admin"),
    ]);
    setDevices(dRes.devices || []);
    setBuses(bRes.buses || []);
    if (!form.bus_id && bRes.buses?.length) {
      setForm((prev) => ({ ...prev, bus_id: bRes.buses[0].bus_id }));
    }
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const registerDevice = async (e) => {
    e.preventDefault();
    setErr("");
    setNewKeyInfo(null);
    try {
      const res = await api.post("/api/admin/gps/devices", form, "admin");
      setNewKeyInfo(res);
      load();
    } catch (error) {
      setErr(error.message);
    }
  };

  const toggleStatus = async (dev) => {
    const nextAuth = dev.authentication_status === "authorized" ? "revoked" : "authorized";
    const nextState = dev.device_status === "active" ? "inactive" : "active";
    await api.put(
      `/api/admin/gps/devices/${dev.device_id}`,
      { authentication_status: nextAuth, device_status: nextState },
      "admin"
    );
    load();
  };

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>GPS Device Provisioning &amp; Security</h1>
      {err && <div className="alert-banner error" style={{ marginBottom: 14 }}>{err}</div>}

      {newKeyInfo && (
        <div className="alert-banner real" style={{ marginBottom: 16, flexDirection: "column", alignItems: "flex-start" }}>
          <div style={{ fontWeight: 700, display: "flex", alignItems: "center", gap: 6 }}>
            <KeyRound size={16} /> One-Time GPS Device API Key Provisioned ({newKeyInfo.device.device_id})
          </div>
          <div style={{ fontSize: "0.86rem" }}>
            Configure your hardware tracker with headers <code>X-Device-Id: {newKeyInfo.device.device_id}</code> and <code>X-Device-Key: {newKeyInfo.device_key}</code> when posting to <code>POST /api/tracking/location</code>. Store this secret securely; it will not be shown again.
          </div>
        </div>
      )}

      <form className="card" onSubmit={registerDevice} style={{ marginBottom: 22 }}>
        <h3 style={{ marginBottom: 14 }}>Assign Authorized GPS Device to Bus</h3>
        <div className="grid-3">
          <div className="form-group">
            <label>Target Bus</label>
            <select className="select" value={form.bus_id} onChange={(e) => setForm({ ...form, bus_id: e.target.value })}>
              {buses.map((b) => <option key={b.bus_id} value={b.bus_id}>{b.bus_number} ({b.bus_id})</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Hardware / Feed Type</label>
            <input className="input" required value={form.device_type} onChange={(e) => setForm({ ...form, device_type: e.target.value })} />
          </div>
          <div className="form-group" style={{ justifyContent: "flex-end" }}>
            <button type="submit" className="btn btn-primary">
              <Cpu size={16} /> Provision Device Key
            </button>
          </div>
        </div>
      </form>

      <div className="alert-banner demo" style={{ marginBottom: 16 }}>
        <span>
          <ShieldAlert size={15} style={{ verticalAlign: "middle", marginRight: 6 }} />
          Device secrets are PBKDF2-hashed on the server and never exposed to frontend passenger code.
        </span>
      </div>

      <div className="card table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Device ID</th>
              <th>Assigned Bus</th>
              <th>Type</th>
              <th>Auth Status</th>
              <th>Device Status</th>
              <th>Last Connected</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {devices.length === 0 ? (
              <tr><td colSpan={7} style={{ color: "var(--cb-muted)" }}>No hardware GPS devices provisioned yet.</td></tr>
            ) : (
              devices.map((d) => (
                <tr key={d.device_id}>
                  <td><code>{d.device_id}</code></td>
                  <td><strong>{d.bus_id}</strong></td>
                  <td>{d.device_type}</td>
                  <td><span className={`badge ${d.authentication_status === "authorized" ? "badge-success" : "badge-error"}`}>{d.authentication_status}</span></td>
                  <td>{d.device_status}</td>
                  <td>{d.last_connected ? new Date(d.last_connected).toLocaleString() : "Never"}</td>
                  <td>
                    <button type="button" className="btn btn-outline btn-sm" onClick={() => toggleStatus(d)}>
                      {d.authentication_status === "authorized" ? "Revoke" : "Authorize"}
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
