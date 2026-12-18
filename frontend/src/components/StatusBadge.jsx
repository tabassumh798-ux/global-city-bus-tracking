export function OperatingBadge({ status }) {
  const s = status || "Operating";
  const cls =
    s === "Operating"
      ? "badge-success"
      : s === "Delayed"
        ? "badge-warning"
        : "badge-error";
  return <span className={`badge ${cls}`}>{s}</span>;
}

export function SourceBadge({ source, isDemo }) {
  if (isDemo || source === "DEMO_DATA") {
    return <span className="badge badge-warning">DEMO DATA</span>;
  }
  if (source === "ADMIN_MANUAL") {
    return <span className="badge badge-info">ADMIN-MANUAL</span>;
  }
  if (source === "REAL_GPS") {
    return <span className="badge badge-success">REAL GPS</span>;
  }
  return <span className="badge badge-navy">NO SIGNAL</span>;
}

export function GpsHealthBadge({ health }) {
  const h = health || "Missing";
  const cls =
    h === "Connected"
      ? "badge-success"
      : h === "Simulated (DEMO)" || h === "Admin Manual"
        ? "badge-info"
        : h === "Outdated"
          ? "badge-warning"
          : "badge-error";
  return <span className={`badge ${cls}`}>{h}</span>;
}
