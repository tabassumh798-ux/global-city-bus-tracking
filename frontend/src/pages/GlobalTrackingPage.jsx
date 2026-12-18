import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  Crosshair,
  Globe,
  RefreshCw,
  Search,
  ShieldAlert,
} from "lucide-react";
import { api } from "../api/client";
import BusMap from "../components/BusMap";
import { GpsHealthBadge, OperatingBadge, SourceBadge } from "../components/StatusBadge";

function haversineKm(lat1, lon1, lat2, lon2) {
  const toRad = (v) => (v * Math.PI) / 180;
  const R = 6371.0088;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return Number((R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))).toFixed(2));
}

export default function GlobalTrackingPage() {
  const [searchParams] = useSearchParams();
  const initialRoute = searchParams.get("route") || "";

  const [mode, setMode] = useState("demo");
  const [search, setSearch] = useState(initialRoute);
  const [country, setCountry] = useState("");
  const [city, setCity] = useState("");
  const [buses, setBuses] = useState([]);
  const [selectedBus, setSelectedBus] = useState(null);
  const [selectedRoute, setSelectedRoute] = useState(null);
  const [passengerLocation, setPassengerLocation] = useState(null);
  const [geoMessage, setGeoMessage] = useState("");
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [loading, setLoading] = useState(false);

  const fetchLive = useCallback(
    async (advanceDemo = false) => {
      setLoading(true);
      try {
        const params = new URLSearchParams({ mode });
        if (mode === "demo" && advanceDemo) params.set("tick", "1");
        if (search.trim()) params.set("search", search.trim());
        if (country.trim()) params.set("country", country.trim());
        if (city.trim()) params.set("city", city.trim());
        const res = await api.get(`/api/tracking/live?${params.toString()}`);
        setBuses(res.buses || []);
        if (selectedBus) {
          const updated = (res.buses || []).find((b) => b.bus_id === selectedBus.bus_id);
          if (updated) setSelectedBus(updated);
        }
      } catch (err) {
        setGeoMessage(err.message);
      } finally {
        setLoading(false);
      }
    },
    [mode, search, country, city, selectedBus?.bus_id]
  );

  useEffect(() => {
    fetchLive(false);
  }, [mode, country, city]);

  useEffect(() => {
    if (!autoRefresh) return;
    const id = setInterval(() => {
      fetchLive(mode === "demo");
    }, 5000);
    return () => clearInterval(id);
  }, [autoRefresh, mode, fetchLive]);

  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      setGeoMessage("Geolocation is not supported by your browser.");
      return;
    }
    setGeoMessage("Requesting your location permission...");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setPassengerLocation({
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
        });
        setGeoMessage(
          `Location active (${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}). Distances updated.`
        );
      },
      (err) => {
        setGeoMessage(`Location permission denied or unavailable: ${err.message}`);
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
    } else {
      setSelectedRoute(null);
    }
  };

  const enrichedBuses = useMemo(() => {
    return buses.map((b) => {
      if (passengerLocation && b.latitude != null && b.longitude != null) {
        return {
          ...b,
          distance_km: haversineKm(
            passengerLocation.latitude,
            passengerLocation.longitude,
            b.latitude,
            b.longitude
          ),
        };
      }
      return b;
    });
  }, [buses, passengerLocation]);

  const countries = useMemo(
    () => Array.from(new Set(buses.map((b) => b.country).filter(Boolean))).sort(),
    [buses]
  );

  return (
    <div className="container" style={{ padding: "28px 20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: 16, marginBottom: 18 }}>
        <div>
          <span className="section-kicker">Worldwide OpenStreetMap Telemetry</span>
          <h1 style={{ marginBottom: 4 }}>Global Live Bus Tracking</h1>
          <p style={{ margin: 0, color: "var(--cb-muted)" }}>
            Track buses across cities and countries, filter by bus number or route, and measure distance from your position.
          </p>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}>
          <div style={{ display: "inline-flex", background: "#E2E8F0", padding: 4, borderRadius: 10 }}>
            <button
              type="button"
              className={`btn btn-sm ${mode === "real" ? "btn-navy" : ""}`}
              style={{ background: mode === "real" ? undefined : "transparent", color: mode === "real" ? "#fff" : "#142B4A" }}
              onClick={() => setMode("real")}
            >
              REAL GPS MODE
            </button>
            <button
              type="button"
              className={`btn btn-sm ${mode === "demo" ? "btn-primary" : ""}`}
              style={{ background: mode === "demo" ? undefined : "transparent", color: mode === "demo" ? "#fff" : "#142B4A" }}
              onClick={() => setMode("demo")}
            >
              DEMO GPS MODE
            </button>
          </div>

          <button type="button" className="btn btn-primary btn-sm" onClick={handleUseMyLocation}>
            <Crosshair size={15} /> USE MY CURRENT LOCATION
          </button>

          <button type="button" className="btn btn-outline btn-sm" onClick={() => fetchLive(mode === "demo")}>
            <RefreshCw size={15} className={loading ? "spin" : ""} /> Refresh
          </button>
        </div>
      </div>

      {/* Explicit REAL vs DEMO safety banner */}
      {mode === "demo" ? (
        <div className="alert-banner demo" style={{ marginBottom: 16 }}>
          <span>
            <ShieldAlert size={16} style={{ verticalAlign: "middle", marginRight: 6 }} />
            <strong>DEMO DATA MODE ACTIVE:</strong> Coordinates shown below are simulated movements for project demonstration and are never real-world GPS telemetry.
          </span>
          <label style={{ fontSize: "0.82rem", display: "flex", alignItems: "center", gap: 6 }}>
            <input type="checkbox" checked={autoRefresh} onChange={(e) => setAutoRefresh(e.target.checked)} />
            Auto-move every 5s
          </label>
        </div>
      ) : (
        <div className="alert-banner real" style={{ marginBottom: 16 }}>
          <span>
            <Globe size={16} style={{ verticalAlign: "middle", marginRight: 6 }} />
            <strong>REAL GPS MODE ACTIVE:</strong> Displaying only authenticated GPS hardware or authorized transport feed updates.
          </span>
          <span style={{ fontSize: "0.82rem" }}>{buses.length} live real-GPS bus(es)</span>
        </div>
      )}

      {geoMessage && (
        <div className="card" style={{ padding: "10px 14px", marginBottom: 14, fontSize: "0.88rem" }}>
          {geoMessage}
        </div>
      )}

      {/* Search & Filters */}
      <form
        className="card"
        onSubmit={(e) => {
          e.preventDefault();
          fetchLive(false);
        }}
        style={{ marginBottom: 18, display: "grid", gridTemplateColumns: "2fr 1fr 1fr auto", gap: 12, alignItems: "end" }}
      >
        <div className="form-group">
          <label>Search Bus Number, Route ID, City, or Country</label>
          <input
            className="input"
            placeholder="e.g. M15-EV01, London, BLR-AC500, RT-TYO-01"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <div className="form-group">
          <label>Country</label>
          <select className="select" value={country} onChange={(e) => setCountry(e.target.value)}>
            <option value="">All Countries</option>
            {countries.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
        <div className="form-group">
          <label>City</label>
          <input
            className="input"
            placeholder="Filter city..."
            value={city}
            onChange={(e) => setCity(e.target.value)}
          />
        </div>
        <button type="submit" className="btn btn-navy">
          <Search size={16} /> Filter
        </button>
      </form>

      {/* Map + Selected Bus Sidebar */}
      <div className="grid-2" style={{ gridTemplateColumns: "1.65fr 0.85fr", alignItems: "start" }}>
        <div className="card" style={{ padding: 12 }}>
          <BusMap
            buses={enrichedBuses}
            passengerLocation={passengerLocation}
            selectedBusId={selectedBus?.bus_id}
            selectedRoute={selectedRoute}
            onSelectBus={handleSelectBus}
            height={520}
            autoFit={Boolean(passengerLocation || country || city || search)}
          />
        </div>

        <div style={{ display: "grid", gap: 14 }}>
          {selectedBus && (
            <div className="card" style={{ borderColor: "var(--cb-secondary)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                <h3 style={{ margin: 0 }}>Bus {selectedBus.bus_number}</h3>
                <SourceBadge source={selectedBus.location_source} isDemo={selectedBus.is_demo} />
              </div>
              <p style={{ margin: "0 0 10px", fontSize: "0.86rem", color: "var(--cb-muted)" }}>
                {selectedBus.bus_type} &bull; {selectedBus.city}, {selectedBus.country}
              </p>
              <div style={{ display: "grid", gap: 6, fontSize: "0.86rem" }}>
                <div><strong>Route:</strong> {selectedBus.route_id} ({selectedBus.route_name})</div>
                <div><strong>Corridor:</strong> {selectedBus.origin} &rarr; {selectedBus.destination}</div>
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <strong>Operating Status:</strong> <OperatingBadge status={selectedBus.operating_status} />
                </div>
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <strong>GPS Status:</strong> <GpsHealthBadge health={selectedBus.GPS_status} />
                </div>
                <div><strong>Speed / Heading:</strong> {selectedBus.speed ?? 0} km/h &bull; {selectedBus.direction ?? 0}&deg;</div>
                {selectedBus.distance_km != null && (
                  <div style={{ color: "var(--cb-secondary)", fontWeight: 700 }}>
                    Distance from you: {selectedBus.distance_km} km
                  </div>
                )}
                <div style={{ fontSize: "0.78rem", color: "var(--cb-muted)" }}>
                  <strong>Last GPS Update (Local):</strong>{" "}
                  {selectedBus.gps_timestamp
                    ? new Date(selectedBus.gps_timestamp).toLocaleString()
                    : "N/A"}
                  <br />
                  <strong>UTC:</strong> {selectedBus.gps_timestamp || "N/A"}
                </div>
              </div>
            </div>
          )}

          <div className="card" style={{ maxHeight: 400, overflowY: "auto" }}>
            <h3 style={{ fontSize: "1rem", marginBottom: 10 }}>
              Active Fleet List ({enrichedBuses.length})
            </h3>
            {enrichedBuses.length === 0 ? (
              <p style={{ color: "var(--cb-muted)", fontSize: "0.88rem" }}>
                {mode === "real"
                  ? "No authorized real GPS devices are currently reporting. Switch to DEMO GPS MODE to preview simulated routes, or connect a GPS device via /api/tracking/location."
                  : "No buses match your search filter."}
              </p>
            ) : (
              <div style={{ display: "grid", gap: 8 }}>
                {enrichedBuses.map((bus) => (
                  <button
                    key={bus.bus_id}
                    type="button"
                    onClick={() => handleSelectBus(bus)}
                    style={{
                      textAlign: "left",
                      padding: 10,
                      borderRadius: 10,
                      border:
                        selectedBus?.bus_id === bus.bus_id
                          ? "1.5px solid var(--cb-secondary)"
                          : "1px solid var(--cb-border)",
                      background: selectedBus?.bus_id === bus.bus_id ? "#F0F9FF" : "#FFFFFF",
                      cursor: "pointer",
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                      <strong>{bus.bus_number}</strong>
                      <OperatingBadge status={bus.operating_status} />
                    </div>
                    <div style={{ fontSize: "0.8rem", color: "var(--cb-muted)" }}>
                      {bus.route_id} &bull; {bus.city}, {bus.country}
                      {bus.distance_km != null ? ` • ${bus.distance_km} km away` : ""}
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
