import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bell, Clock, MapPin, Route as RouteIcon, Search } from "lucide-react";
import { api } from "../api/client";
import { usePassengerAuth } from "../context/AuthContext";
import BusMap from "../components/BusMap";

export default function RoutesPage() {
  const { user } = usePassengerAuth();
  const [routes, setRoutes] = useState([]);
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [alertMsg, setAlertMsg] = useState("");
  const [error, setError] = useState("");

  const loadRoutes = async (q = "") => {
    try {
      const res = await api.get(`/api/routes${q ? `?search=${encodeURIComponent(q)}` : ""}`);
      setRoutes(res.routes || []);
      if (!selected && res.routes?.length) {
        selectRoute(res.routes[0].route_id);
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const selectRoute = async (routeId) => {
    setSelected(routeId);
    setAlertMsg("");
    try {
      const res = await api.get(`/api/routes/${routeId}`);
      setDetail(res);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadRoutes();
  }, []);

  const handleSubscribe = async (routeId) => {
    setAlertMsg("");
    setError("");
    if (!user) {
      setError("Please log in as a passenger to subscribe to SNS email alerts.");
      return;
    }
    try {
      await api.post("/api/alerts/subscribe", { route_id: routeId, email: user.email }, "passenger");
      setAlertMsg(`Subscribed ${user.email} to alerts for route ${routeId}.`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="container" style={{ padding: "32px 20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 16, marginBottom: 24 }}>
        <div>
          <span className="section-kicker">Worldwide Transit Directory</span>
          <h1 style={{ marginBottom: 4 }}>Explore Bus Routes &amp; Schedules</h1>
          <p style={{ margin: 0, color: "var(--cb-muted)" }}>
            Inspect route stops, estimated durations, operating schedules, and subscribe to Amazon SNS alerts.
          </p>
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            loadRoutes(search);
          }}
          style={{ display: "flex", gap: 8, alignItems: "center" }}
        >
          <input
            className="input"
            placeholder="Search route ID, city, country..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ minWidth: 260 }}
          />
          <button type="submit" className="btn btn-primary">
            <Search size={16} /> Search
          </button>
        </form>
      </div>

      {error && <div className="alert-banner error" style={{ marginBottom: 16 }}>{error}</div>}
      {alertMsg && <div className="alert-banner real" style={{ marginBottom: 16 }}>{alertMsg}</div>}

      <div className="grid-2" style={{ gridTemplateColumns: "1fr 1.25fr", alignItems: "start" }}>
        <div style={{ display: "grid", gap: 12 }}>
          {routes.map((r) => (
            <div
              key={r.route_id}
              className="card"
              onClick={() => selectRoute(r.route_id)}
              style={{
                cursor: "pointer",
                borderColor: selected === r.route_id ? "var(--cb-secondary)" : "var(--cb-border)",
                boxShadow: selected === r.route_id ? "0 0 0 2px rgba(38,151,232,0.2)" : undefined,
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span className="badge badge-info">{r.route_id}</span>
                <span style={{ fontSize: "0.82rem", color: "var(--cb-muted)", fontWeight: 600 }}>
                  {r.city}, {r.country}
                </span>
              </div>
              <h3 style={{ fontSize: "1.05rem", marginBottom: 4 }}>{r.route_name}</h3>
              <p style={{ margin: "0 0 8px", fontSize: "0.88rem", color: "var(--cb-muted)" }}>
                {r.origin} &rarr; {r.destination}
              </p>
              <div style={{ display: "flex", gap: 16, fontSize: "0.8rem", color: "var(--cb-muted)" }}>
                <span><Clock size={13} style={{ verticalAlign: "middle" }} /> {r.estimated_duration_min} min</span>
                <span><MapPin size={13} style={{ verticalAlign: "middle" }} /> {r.stops?.length || 0} stops</span>
                <span>{r.service_availability}</span>
              </div>
            </div>
          ))}
        </div>

        {detail?.route && (
          <div className="card" style={{ display: "grid", gap: 18 }}>
            <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
              <div>
                <span className="badge badge-navy">{detail.route.route_id}</span>
                <h2 style={{ marginTop: 8, marginBottom: 4 }}>{detail.route.route_name}</h2>
                <p style={{ margin: 0, color: "var(--cb-muted)" }}>
                  {detail.route.origin} &rarr; {detail.route.destination} ({detail.route.city}, {detail.route.country})
                </p>
              </div>
              <div style={{ display: "flex", gap: 8, alignItems: "flex-start" }}>
                <button
                  type="button"
                  className="btn btn-outline btn-sm"
                  onClick={() => handleSubscribe(detail.route.route_id)}
                >
                  <Bell size={15} /> Subscribe Email Alerts
                </button>
                <Link to={`/track?route=${detail.route.route_id}`} className="btn btn-primary btn-sm">
                  <RouteIcon size={15} /> Track Live
                </Link>
              </div>
            </div>

            <BusMap
              selectedRoute={detail.route}
              height={280}
              center={
                detail.route.stops?.[0]
                  ? [detail.route.stops[0].lat, detail.route.stops[0].lon]
                  : [20, 0]
              }
              zoom={12}
              autoFit
            />

            <div>
              <h3 style={{ fontSize: "1rem", marginBottom: 10 }}>Route Stops</h3>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                {(detail.route.stops || []).map((s, idx) => (
                  <span key={s.stop_id || idx} className="badge badge-navy">
                    {idx + 1}. {s.name}
                  </span>
                ))}
              </div>
            </div>

            <div>
              <h3 style={{ fontSize: "1rem", marginBottom: 10 }}>Assigned Buses &amp; Schedules</h3>
              {detail.schedules?.length ? (
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Bus ID</th>
                        <th>Departure</th>
                        <th>Arrival</th>
                        <th>Operating Days</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {detail.schedules.map((sch) => (
                        <tr key={sch.schedule_id}>
                          <td><strong>{sch.bus_id}</strong></td>
                          <td>{sch.departure_time}</td>
                          <td>{sch.arrival_time}</td>
                          <td>{(sch.operating_days || []).join(", ")}</td>
                          <td><span className="badge badge-success">{sch.schedule_status}</span></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p style={{ color: "var(--cb-muted)", fontSize: "0.88rem" }}>No schedules published yet.</p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
