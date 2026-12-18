import { useEffect, useRef } from "react";
import L from "leaflet";

function formatLocalTime(iso) {
  if (!iso) return "No GPS timestamp";
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return iso;
  return `${dt.toLocaleString()} (UTC: ${iso})`;
}

export default function BusMap({
  buses = [],
  passengerLocation = null,
  radiusKm = null,
  selectedBusId = null,
  selectedRoute = null,
  onSelectBus = null,
  height = 500,
  center = [25.0, 10.0],
  zoom = 2,
  autoFit = false,
}) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const layersRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const map = L.map(containerRef.current, {
      center,
      zoom,
      worldCopyJump: true,
    });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 19,
    }).addTo(map);
    layersRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layersRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const group = layersRef.current;
    if (!map || !group) return;

    group.clearLayers();
    const bounds = [];

    if (passengerLocation?.latitude != null && passengerLocation?.longitude != null) {
      const pLatLng = [passengerLocation.latitude, passengerLocation.longitude];
      bounds.push(pLatLng);

      if (radiusKm) {
        L.circle(pLatLng, {
          radius: radiusKm * 1000,
          color: "#2697E8",
          fillColor: "#2697E8",
          fillOpacity: 0.08,
          weight: 1.5,
          dashArray: "6 6",
        }).addTo(group);
      }

      const passengerIcon = L.divIcon({
        className: "passenger-pin",
        html: `<div style="width:18px;height:18px;border-radius:50%;background:#2697E8;border:3px solid #ffffff;box-shadow:0 0 0 4px rgba(38,151,232,0.35);"></div>`,
        iconSize: [18, 18],
        iconAnchor: [9, 9],
      });

      L.marker(pLatLng, { icon: passengerIcon })
        .bindPopup(
          `<strong>Your Current Location</strong><br/>Lat: ${passengerLocation.latitude.toFixed(5)}, Lon: ${passengerLocation.longitude.toFixed(5)}`
        )
        .addTo(group);
    }

    if (selectedRoute?.stops?.length >= 2) {
      const latlngs = selectedRoute.stops.map((s) => [s.lat, s.lon]);
      L.polyline(latlngs, {
        color: "#142B4A",
        weight: 4,
        opacity: 0.85,
        dashArray: "8 6",
      }).addTo(group);

      selectedRoute.stops.forEach((s, idx) => {
        L.circleMarker([s.lat, s.lon], {
          radius: 5,
          color: "#142B4A",
          fillColor: "#FFFFFF",
          fillOpacity: 1,
          weight: 2,
        })
          .bindTooltip(`${idx + 1}. ${s.name}`)
          .addTo(group);
        bounds.push([s.lat, s.lon]);
      });
    }

    buses.forEach((bus) => {
      const lat = bus.latitude ?? bus.latest_location?.latitude;
      const lon = bus.longitude ?? bus.latest_location?.longitude;
      if (lat == null || lon == null) return;

      const isSelected = selectedBusId === bus.bus_id;
      const status = bus.operating_status || "Operating";
      const bg =
        status === "Inactive"
          ? "#DC2626"
          : status === "Delayed"
            ? "#EA580C"
            : bus.is_demo
              ? "#0284C7"
              : "#16A34A";

      const icon = L.divIcon({
        className: "bus-map-pin",
        html: `<div style="display:flex;align-items:center;gap:4px;padding:4px 8px;border-radius:999px;background:${bg};color:#fff;font-weight:700;font-size:11px;border:2px solid ${isSelected ? "#FACC15" : "#FFFFFF"};box-shadow:0 3px 10px rgba(0,0,0,0.3);white-space:nowrap;">${bus.bus_number || bus.bus_id}${bus.is_demo ? " (DEMO)" : ""}</div>`,
        iconSize: [90, 24],
        iconAnchor: [45, 12],
      });

      const marker = L.marker([lat, lon], { icon });
      const distLine =
        bus.distance_km != null ? `<br/><strong>Distance:</strong> ${bus.distance_km} km` : "";
      const etaLine =
        bus.estimated_arrival_minutes != null
          ? `<br/><strong>ETA:</strong> ~${bus.estimated_arrival_minutes} min`
          : "";

      marker.bindPopup(
        `<div style="min-width:210px;font-family:Inter,sans-serif;">
          <div style="font-weight:800;color:#142B4A;font-size:14px;">Bus ${bus.bus_number}</div>
          <div style="font-size:12px;color:#52637A;margin-bottom:6px;">${bus.city || ""} ${bus.country ? `(${bus.country})` : ""}</div>
          <div><strong>Route:</strong> ${bus.route_id || "Unassigned"} ${bus.route_name ? `- ${bus.route_name}` : ""}</div>
          <div><strong>Status:</strong> ${status}</div>
          <div><strong>Source:</strong> ${bus.location_source || (bus.is_demo ? "DEMO_DATA" : "REAL_GPS")}</div>
          <div><strong>Speed:</strong> ${bus.speed ?? bus.latest_location?.speed ?? 0} km/h</div>
          ${distLine}${etaLine}
          <div style="margin-top:4px;font-size:11px;color:#64748B;"><strong>Updated:</strong> ${formatLocalTime(bus.gps_timestamp || bus.latest_location?.timestamp)}</div>
        </div>`
      );

      if (onSelectBus) {
        marker.on("click", () => onSelectBus(bus));
      }
      marker.addTo(group);
      bounds.push([lat, lon]);
    });

    if (autoFit && bounds.length > 0) {
      map.fitBounds(L.latLngBounds(bounds), { padding: [36, 36], maxZoom: 14 });
    }
  }, [buses, passengerLocation, radiusKm, selectedBusId, selectedRoute, autoFit]);

  useEffect(() => {
    if (!mapRef.current || !selectedBusId) return;
    const bus = buses.find((b) => b.bus_id === selectedBusId);
    const lat = bus?.latitude ?? bus?.latest_location?.latitude;
    const lon = bus?.longitude ?? bus?.latest_location?.longitude;
    if (lat != null && lon != null) {
      mapRef.current.flyTo([lat, lon], Math.max(mapRef.current.getZoom(), 13), { duration: 0.6 });
    }
  }, [selectedBusId]);

  return (
    <div
      ref={containerRef}
      style={{ width: "100%", height, borderRadius: 14, border: "1px solid var(--cb-border)" }}
    />
  );
}
