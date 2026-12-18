import { useEffect, useState } from "react";
import { RefreshCw } from "lucide-react";
import { api } from "../api/client";
import { GpsHealthBadge, OperatingBadge, SourceBadge } from "../components/StatusBadge";

export default function AdminDashboardPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const res = await api.get("/api/admin/dashboard", "admin");
      setData(res);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const m = data?.metrics || {};
  const cards = [
    { label: "Total Registered Buses", value: m.total_registered_buses ?? 0, color: "#142B4A" },
    { label: "Active Buses", value: m.active_buses ?? 0, color: "#16A34A" },
    { label: "Inactive Buses", value: m.inactive_buses ?? 0, color: "#DC2626" },
    { label: "Total Routes", value: m.total_routes ?? 0, color: "#2697E8" },
    { label: "Buses Currently Operating", value: m.buses_currently_operating ?? 0, color: "#16A34A" },
    { label: "Delayed Buses", value: m.delayed_buses ?? 0, color: "#EA580C" },
    { label: "GPS-Connected Buses", value: m.gps_connected_buses ?? 0, color: "#16A34A" },
    { label: "Outdated / Missing GPS", value: m.outdated_gps_buses ?? 0, color: "#EA580C" },
    { label: "Total Registered Passengers", value: m.total_registered_passengers ?? 0, color: "#2697E8" },
  ];

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 22 }}>
        <div>
          <span className="section-kicker">Transportation Control Center</span>
          <h1 style={{ margin: 0 }}>Admin Dashboard</h1>
        </div>
        <button type="button" className="btn btn-outline btn-sm" onClick={load}>
          <RefreshCw size={15} /> Refresh Metrics
        </button>
      </div>

      {error && <div className="alert-banner error" style={{ marginBottom: 16 }}>{error}</div>}

      <div className="grid-3" style={{ marginBottom: 26 }}>
        {cards.map((c) => (
          <div key={c.label} className="card" style={{ borderLeft: `4px solid ${c.color}` }}>
            <div style={{ fontSize: "0.82rem", fontWeight: 600, color: "var(--cb-muted)" }}>{c.label}</div>
            <div style={{ fontSize: "2rem", fontWeight: 800, color: c.color, marginTop: 4 }}>{c.value}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 style={{ fontSize: "1.15rem", marginBottom: 14 }}>Recent Bus Updates</h2>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Bus</th>
                <th>Route</th>
                <th>Operating Status</th>
                <th>GPS Health</th>
                <th>Location Source</th>
                <th>Coordinates</th>
                <th>Timestamp (Local)</th>
              </tr>
            </thead>
            <tbody>
              {(data?.recent_bus_updates || []).map((u) => (
                <tr key={`${u.bus_id}-${u.timestamp}`}>
                  <td><strong>{u.bus_number}</strong> <span style={{ color: "var(--cb-muted)", fontSize: "0.78rem" }}>({u.bus_id})</span></td>
                  <td>{u.route_id}</td>
                  <td><OperatingBadge status={u.operating_status} /></td>
                  <td><GpsHealthBadge health={u.GPS_status} /></td>
                  <td><SourceBadge source={u.location_source} isDemo={u.location_source === "DEMO_DATA"} /></td>
                  <td>{u.latitude?.toFixed(4)}, {u.longitude?.toFixed(4)}</td>
                  <td style={{ fontSize: "0.8rem" }}>{u.timestamp ? new Date(u.timestamp).toLocaleString() : "N/A"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
