import { useCallback, useEffect, useState } from "react";
import { Clock, Crosshair, MapPin, Navigation, RefreshCw } from "lucide-react";
import { api } from "../api/client";
import BusMap from "../components/BusMap";
import { OperatingBadge, SourceBadge } from "../components/StatusBadge";

const RADII = [1, 3, 5, 10];

export default function NearbyBusesPage() {
  const [coords, setCoords] = useState(null);
  const [radiusKm, setRadiusKm] = useState(5);
  const [mode, setMode] = useState("demo");
  const [buses, setBuses] = useState([]);
  const [selectedBus, setSelectedBus] = useState(null);
  const [selectedRoute, setSelectedRoute] = useState(null);
  const [statusMsg, setStatusMsg] = useState(
    "Click 'USE MY CURRENT LOCATION' to grant permission and find buses near you."
  );
  const [loading, setLoading] = useState(false);

  const fetchNearby = useCallback(
    async (loc, rad, currentMode) => {
      if (!loc) return;
      setLoading(true);
      try {
        const res = await api.get(
          `/api/tracking/nearby?lat=${loc.latitude}&lon=${loc.longitude}&radius_km=${rad}&mode=${currentMode}`
        );
        setBuses(res.buses || []);
        setStatusMsg(
          res.count > 0
            ? `Found ${res.count} bus(es) within ${rad} km of your location.`
            : `No buses found within ${rad} km of your current coordinates (${loc.latitude.toFixed(4)}, ${loc.longitude.toFixed(4)}). Try increasing the radius or testing a major city hub.`
        );
      } catch (err) {
        setStatusMsg(err.message);
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    if (coords) {
      fetchNearby(coords, radiusKm, mode);
    }
  }, [coords, radiusKm, mode, fetchNearby]);

  const requestLocation = () => {
    if (!navigator.geolocation) {
      setStatusMsg("Your browser does not support Geolocation.");
      return;
    }
    setStatusMsg("Waiting for browser geolocation permission...");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const next = {
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
        };
        setCoords(next);
      },
      (err) => {
        setStatusMsg(`Permission denied or GPS unavailable (${err.message}). Location was not accessed.`);
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  };

  const handleSelectBus = async (bus) => {
    setSelectedBus(bus);
    if (bus.route_id) {
      try {
        const res = await api.get(`/api/routes/${bus.route_id}`);
        setSelectedRoute(res.route);
      } catch {
        setSelectedRoute(null);
      }
    }
  };

  return (
    <div className="container" style={{ padding: "28px 20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 16, marginBottom: 20 }}>
        <div>
          <span className="section-kicker">Passenger Proximity Radar</span>
          <h1 style={{ marginBottom: 4 }}>NEARBY BUSES</h1>
          <p style={{ margin: 0, color: "var(--cb-muted)" }}>
            Discover active buses around your current GPS location with distance filtering and estimated arrival times.
          </p>
        </div>

        <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center" }}>
          <button type="button" className="btn btn-primary" onClick={requestLocation}>
            <Crosshair size={16} /> USE MY CURRENT LOCATION
          </button>
          <button
            type="button"
            className="btn btn-outline"
            disabled={!coords || loading}
            onClick={() => fetchNearby(coords, radiusKm, mode)}
          >
            <RefreshCw size={16} /> Refresh Location
          </button>
        </div>
      </div>

      {/* Controls Bar */}
      <div className="card" style={{ marginBottom: 18, display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 16, alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
          <strong style={{ fontSize: "0.88rem" }}>Distance Filter:</strong>
          {RADII.map((r) => (
            <button
              key={r}
              type="button"
              className={`btn btn-sm ${radiusKm === r ? "btn-navy" : "btn-outline"}`}
              onClick={() => setRadiusKm(r)}
            >
              Within {r} km
            </button>
          ))}
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <strong style={{ fontSize: "0.88rem" }}>Feed Mode:</strong>
          <button
            type="button"
            className={`btn btn-sm ${mode === "real" ? "btn-navy" : "btn-outline"}`}
            onClick={() => setMode("real")}
          >
            REAL GPS
          </button>
          <button
            type="button"
            className={`btn btn-sm ${mode === "demo" ? "btn-primary" : "btn-outline"}`}
            onClick={() => setMode("demo")}
          >
            DEMO GPS
          </button>
        </div>
      </div>

      <div className={`alert-banner ${mode === "demo" ? "demo" : "real"}`} style={{ marginBottom: 18 }}>
        <span>{statusMsg}</span>
        {coords && (
          <span style={{ fontSize: "0.82rem", fontWeight: 700 }}>
            Your GPS: {coords.latitude.toFixed(4)}, {coords.longitude.toFixed(4)}
          </span>
        )}
      </div>

      <div className="grid-2" style={{ gridTemplateColumns: "1.4fr 1fr", alignItems: "start" }}>
        <div className="card" style={{ padding: 12 }}>
          <BusMap
            buses={buses}
            passengerLocation={coords}
            radiusKm={coords ? radiusKm : null}
            selectedBusId={selectedBus?.bus_id}
            selectedRoute={selectedRoute}
            onSelectBus={handleSelectBus}
            height={480}
            center={coords ? [coords.latitude, coords.longitude] : [20, 0]}
            zoom={coords ? 13 : 2}
            autoFit={Boolean(coords)}
          />
        </div>

        <div style={{ display: "grid", gap: 14 }}>
          {buses.length === 0 ? (
            <div className="card" style={{ textAlign: "center", padding: 36 }}>
              <Navigation size={32} color="#2697E8" style={{ margin: "0 auto 12px" }} />
              <h3>{coords ? "No Nearby Buses Found" : "Awaiting Your Location"}</h3>
              <p style={{ color: "var(--cb-muted)", fontSize: "0.9rem" }}>
                {coords
                  ? `No active buses were detected within ${radiusKm} km in ${mode.toUpperCase()} mode. Try expanding the radius to 10 km or view Global Live Tracking.`
                  : "We respect your privacy and only detect your coordinates when you click USE MY CURRENT LOCATION."}
              </p>
            </div>
          ) : (
            buses.map((bus) => (
              <div
                key={bus.bus_id}
                className="card"
                onClick={() => handleSelectBus(bus)}
                style={{
                  cursor: "pointer",
                  borderColor: selectedBus?.bus_id === bus.bus_id ? "var(--cb-secondary)" : undefined,
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <strong style={{ fontSize: "1.1rem" }}>Bus {bus.bus_number}</strong>
                    <SourceBadge source={bus.location_source} isDemo={bus.is_demo} />
                  </div>
                  <OperatingBadge status={bus.operating_status} />
                </div>

                <div style={{ fontSize: "0.9rem", fontWeight: 600, marginBottom: 4 }}>
                  {bus.route_id}: {bus.route_name}
                </div>
                <div style={{ fontSize: "0.84rem", color: "var(--cb-muted)", marginBottom: 10 }}>
                  Destination: {bus.destination || "City Terminus"}
                </div>

                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderTop: "1px solid var(--cb-border)", paddingTop: 10, fontSize: "0.86rem" }}>
                  <span style={{ color: "var(--cb-secondary)", fontWeight: 700 }}>
                    <MapPin size={14} style={{ verticalAlign: "middle" }} /> {bus.distance_km} km away
                  </span>
                  <span style={{ fontWeight: 600 }}>
                    <Clock size={14} style={{ verticalAlign: "middle" }} />{" "}
                    {bus.estimated_arrival_minutes != null
                      ? `~${bus.estimated_arrival_minutes} min ETA`
                      : "ETA unavailable"}
                  </span>
                </div>
              </div>
            ))
          )}

          {selectedRoute && (
            <div className="card">
              <h3 style={{ fontSize: "0.98rem", marginBottom: 8 }}>
                Complete Route: {selectedRoute.route_name}
              </h3>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                {(selectedRoute.stops || []).map((s, idx) => (
                  <span key={s.stop_id || idx} className="badge badge-navy">
                    {idx + 1}. {s.name}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
