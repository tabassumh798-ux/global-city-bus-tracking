import { useEffect, useState } from "react";
import { Play, RefreshCw, ShieldAlert } from "lucide-react";
import { api } from "../api/client";
import BusMap from "../components/BusMap";
import { GpsHealthBadge, OperatingBadge, SourceBadge } from "../components/StatusBadge";

export default function AdminGpsMonitorPage() {
  const [fleet, setFleet] = useState([]);
  const [selectedBus, setSelectedBus] = useState(null);
  const [manualForm, setManualForm] = useState({ bus_id: "", latitude: "", longitude: "", note: "" });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const res = await api.get("/api/admin/gps", "admin");
    setFleet(res.fleet || []);
    if (!manualForm.bus_id && res.fleet?.length) {
      setManualForm((prev) => ({ ...prev, bus_id: res.fleet[0].bus_id }));
    }
    if (selectedBus) {
      const updated = (res.fleet || []).find((f) => f.bus_id === selectedBus.bus_id);
      if (updated) setSelectedBus(updated);
    }
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const stepDemo = async () => {
    const res = await api.post("/api/admin/gps/demo/tick", {}, "admin");
    setMsg(`Generated ${res.updated_count} simulated DEMO_DATA movement updates.`);
    load();
  };

  const submitManual = async (e) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      const res = await api.post("/api/admin/gps/manual", manualForm, "admin");
      setMsg(`Recorded ADMIN-MANUAL location for ${res.location.bus_id} (explicitly tagged ADMIN_MANUAL).`);
      load();
    } catch (error) {
      setErr(error.message);
    }
  };

  const mapBuses = fleet
    .filter((f) => f.latest_location?.latitude != null)
    .map((f) => ({
      ...f,
      latitude: f.latest_location.latitude,
      longitude: f.latest_location.longitude,
      speed: f.latest_location.speed,
      gps_timestamp: f.latest_location.timestamp,
      location_source: f.latest_location.location_source,
      is_demo: f.latest_location.location_source === "DEMO_DATA",
    }));

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 12, marginBottom: 16 }}>
        <div>
          <h1 style={{ margin: 0 }}>Admin GPS Monitoring Center</h1>
          <p style={{ margin: 0, color: "var(--cb-muted)" }}>
            Monitor all registered buses, detect missing/outdated GPS hardware, inspect telemetry history, or step DEMO routes.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button type="button" className="btn btn-primary btn-sm" onClick={stepDemo}>
            <Play size={15} /> Step Demo GPS Routes
          </button>
          <button type="button" className="btn btn-outline btn-sm" onClick={load}>
            <RefreshCw size={15} /> Refresh
          </button>
        </div>
      </div>

      {msg && <div className="alert-banner real" style={{ marginBottom: 14 }}>{msg}</div>}
      {err && <div className="alert-banner error" style={{ marginBottom: 14 }}>{err}</div>}

      <div className="card" style={{ padding: 12, marginBottom: 20 }}>
        <BusMap buses={mapBuses} selectedBusId={selectedBus?.bus_id} onSelectBus={setSelectedBus} height={380} />
      </div>

      <div className="grid-2" style={{ marginBottom: 20, alignItems: "start" }}>
        <form className="card" onSubmit={submitManual}>
          <h3 style={{ marginBottom: 8 }}>Explicit Admin Manual Location Override</h3>
          <p style={{ fontSize: "0.82rem", color: "var(--cb-muted)", marginBottom: 12 }}>
            <ShieldAlert size={14} style={{ verticalAlign: "middle", marginRight: 4 }} />
            Security rule: Manual coordinates are permanently labelled <strong>ADMIN_MANUAL</strong> and can never masquerade as <strong>REAL_GPS</strong>.
          </p>
          <div className="grid-2">
            <div className="form-group">
              <label>Bus</label>
              <select className="select" value={manualForm.bus_id} onChange={(e) => setManualForm({ ...manualForm, bus_id: e.target.value })}>
                {fleet.map((f) => <option key={f.bus_id} value={f.bus_id}>{f.bus_number} ({f.bus_id})</option>)}
              </select>
            </div>
            <div className="form-group">
              <label>Audit Note</label>
              <input className="input" placeholder="Dispatch yard verification" value={manualForm.note} onChange={(e) => setManualForm({ ...manualForm, note: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Latitude</label>
              <input className="input" type="number" step="any" required value={manualForm.latitude} onChange={(e) => setManualForm({ ...manualForm, latitude: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Longitude</label>
              <input className="input" type="number" step="any" required value={manualForm.longitude} onChange={(e) => setManualForm({ ...manualForm, longitude: e.target.value })} />
            </div>
          </div>
          <button type="submit" className="btn btn-navy btn-sm" style={{ marginTop: 14 }}>
            Save ADMIN-MANUAL Coordinates
          </button>
        </form>

        <div className="card" style={{ maxHeight: 340, overflowY: "auto" }}>
          <h3 style={{ marginBottom: 10 }}>
            Historical GPS Records {selectedBus ? `(${selectedBus.bus_number})` : "(Select a bus below)"}
          </h3>
          {selectedBus?.history?.length ? (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Source</th>
                  <th>Lat, Lon</th>
                  <th>Speed</th>
                  <th>UTC Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {selectedBus.history.map((h) => (
                  <tr key={`${h.bus_id}-${h.timestamp}`}>
                    <td><SourceBadge source={h.location_source} isDemo={h.location_source === "DEMO_DATA"} /></td>
                    <td>{h.latitude?.toFixed(4)}, {h.longitude?.toFixed(4)}</td>
                    <td>{h.speed} km/h</td>
                    <td style={{ fontSize: "0.78rem" }}>{h.timestamp}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={{ color: "var(--cb-muted)", fontSize: "0.88rem" }}>
              Click any bus in the table or map to inspect its historical GPS coordinates.
            </p>
          )}
        </div>
      </div>

      <div className="card table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Bus</th>
              <th>Route</th>
              <th>Operating</th>
              <th>GPS Health</th>
              <th>Source</th>
              <th>Device</th>
              <th>Last Coordinates</th>
              <th>History</th>
            </tr>
          </thead>
          <tbody>
            {fleet.map((f) => (
              <tr key={f.bus_id}>
                <td><strong>{f.bus_number}</strong></td>
                <td>{f.route_id}</td>
                <td><OperatingBadge status={f.operating_status} /></td>
                <td><GpsHealthBadge health={f.gps_health} /></td>
                <td><SourceBadge source={f.latest_location?.location_source} isDemo={f.latest_location?.location_source === "DEMO_DATA"} /></td>
                <td>{f.device_id || "Unassigned"}</td>
                <td>
                  {f.latest_location
                    ? `${f.latest_location.latitude.toFixed(4)}, ${f.latest_location.longitude.toFixed(4)}`
                    : "No coordinates"}
                </td>
                <td>
                  <button type="button" className="btn btn-outline btn-sm" onClick={() => setSelectedBus(f)}>
                    Inspect
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
