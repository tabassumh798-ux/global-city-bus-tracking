import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Bell,
  Clock,
  Compass,
  Globe,
  Lock,
  Mail,
  MapPin,
  Navigation,
  Phone,
  Radio,
  Route as RouteIcon,
  ShieldCheck,
  Zap,
} from "lucide-react";
import { api } from "../api/client";
import BusMap from "../components/BusMap";

const BUS_TYPES = [
  {
    name: "City Public Transport Buses",
    tag: "Urban Core",
    desc: "High-frequency daily commuter buses connecting residential neighborhoods, transit hubs, and business districts.",
    img: "/images/buses/city-public-bus.jpg",
  },
  {
    name: "Electric Buses",
    tag: "Zero Emission",
    desc: "Quiet battery-electric urban fleets delivering clean, sustainable city transit with regenerative braking.",
    img: "/images/buses/electric-bus.jpg",
  },
  {
    name: "AC City Buses",
    tag: "Climate Controlled",
    desc: "Air-conditioned low-floor coaches with panoramic windows for comfortable all-weather metropolitan rides.",
    img: "/images/buses/ac-city-bus.svg",
  },
  {
    name: "Non-AC Public Buses",
    tag: "High Ventilation",
    desc: "Accessible high-capacity commuter buses with sliding windows serving dense urban corridors affordably.",
    img: "/images/buses/non-ac-bus.jpg",
  },
  {
    name: "Double-Decker Buses",
    tag: "Heritage & Metro",
    desc: "Two-level metropolitan transit icons maximizing passenger capacity along busy city avenues.",
    img: "/images/buses/double-decker-bus.svg",
  },
  {
    name: "School Buses",
    tag: "Student Safety",
    desc: "Safety-first student transport monitored with real-time GPS telemetry and dedicated route alerts.",
    img: "/images/buses/school-bus.jpg",
  },
  {
    name: "Luxury Coaches",
    tag: "Executive Travel",
    desc: "Premium reclining seating, luggage bays, and smooth highway cruising for airport and express corridors.",
    img: "/images/buses/luxury-coach.svg",
  },
  {
    name: "Intercity Buses",
    tag: "Regional Express",
    desc: "Fast point-to-point regional buses linking neighboring cities and metropolitan regions on schedule.",
    img: "/images/buses/intercity-bus.jpg",
  },
  {
    name: "Modern Electric Transportation Buses",
    tag: "Smart Fleet",
    desc: "Next-generation connected EV buses equipped with digital route signage and automated telemetry.",
    img: "/images/buses/modern-electric-bus.jpg",
  },
  {
    name: "Articulated City Buses",
    tag: "BRT Rapid",
    desc: "Extra-long articulated buses engineered for dedicated Bus Rapid Transit (BRT) lanes and peak demand.",
    img: "/images/buses/articulated-bus.svg",
  },
];

const HOW_IT_WORKS = [
  {
    step: "01",
    title: "Authenticated GPS Telemetry",
    desc: "Bus-mounted GPS trackers or official transit feeds transmit signed UTC coordinates to our ingestion API.",
    icon: Radio,
  },
  {
    step: "02",
    title: "Cloud DynamoDB Processing",
    desc: "Python Flask validates coordinates and timestamps, then persists live telemetry in Amazon DynamoDB.",
    icon: Zap,
  },
  {
    step: "03",
    title: "Interactive World Map",
    desc: "Passengers explore global cities on OpenStreetMap via Leaflet.js with clear REAL vs DEMO labels.",
    icon: Globe,
  },
  {
    step: "04",
    title: "Nearby Detection & SNS Alerts",
    desc: "Permission-based Geolocation calculates distance and ETA, while Amazon SNS emails service updates.",
    icon: Bell,
  },
];

export default function HomePage() {
  const [routes, setRoutes] = useState([]);
  const [previewBuses, setPreviewBuses] = useState([]);

  useEffect(() => {
    api
      .get("/api/routes")
      .then((res) => setRoutes((res.routes || []).slice(0, 6)))
      .catch(() => {});
    api
      .get("/api/tracking/live?mode=demo")
      .then((res) => setPreviewBuses(res.buses || []))
      .catch(() => {});
  }, []);

  return (
    <div>
      {/* HERO SECTION */}
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <span className="badge badge-info" style={{ marginBottom: 14 }}>
              <Globe size={14} /> Global Smart-City Transit Cloud
            </span>
            <h1 className="hero-title">CITY BUS</h1>
            <p className="hero-tagline">Your City. Your Bus. Your Journey.</p>
            <p className="hero-sub">
              Explore routes, track buses in real time, discover nearby transportation, and travel
              smarter with intelligent GPS technology.
            </p>

            <div className="hero-cta-row">
              <Link to="/track" className="btn btn-primary">
                <MapPin size={17} /> TRACK YOUR BUS
              </Link>
              <Link to="/nearby" className="btn btn-outline-light">
                <Navigation size={17} /> FIND NEARBY BUSES
              </Link>
              <Link to="/routes" className="btn btn-outline-light">
                <RouteIcon size={17} /> EXPLORE BUS ROUTES
              </Link>
              <Link to="/login" className="btn btn-outline-light">
                USER LOGIN
              </Link>
              <Link to="/admin/login" className="btn btn-outline-light">
                <ShieldCheck size={16} /> ADMIN LOGIN
              </Link>
            </div>

            <div
              style={{
                display: "flex",
                gap: 24,
                marginTop: 28,
                flexWrap: "wrap",
                color: "#CBD5E1",
                fontSize: "0.86rem",
              }}
            >
              <span><strong style={{ color: "#fff" }}>Worldwide</strong> OpenStreetMap Coverage</span>
              <span><strong style={{ color: "#fff" }}>AWS</strong> DynamoDB &amp; SNS Ready</span>
              <span><strong style={{ color: "#fff" }}>RBAC</strong> Isolated Admin Portal</span>
            </div>
          </div>

          <div className="hero-collage" aria-label="City Bus Fleet Showcase">
            <div className="hero-collage-tile tall">
              <img src="/images/buses/modern-electric-bus.jpg" alt="Modern Electric Smart-City Bus" />
              <span className="hero-tile-caption">Modern Electric Smart Transit</span>
            </div>
            <div className="hero-collage-tile">
              <img src="/images/buses/city-public-bus.jpg" alt="City Public Transport Bus" />
              <span className="hero-tile-caption">City Public Transport</span>
            </div>
            <div className="hero-collage-tile">
              <img src="/images/buses/double-decker-bus.svg" alt="Double-Decker City Bus" />
              <span className="hero-tile-caption">Double-Decker Metro</span>
            </div>
            <div className="hero-collage-tile">
              <img src="/images/buses/intercity-bus.jpg" alt="Intercity Express Bus" />
              <span className="hero-tile-caption">Intercity &amp; Luxury Coach</span>
            </div>
            <div className="hero-collage-tile">
              <img src="/images/buses/articulated-bus.svg" alt="Articulated BRT City Bus" />
              <span className="hero-tile-caption">Articulated BRT Corridor</span>
            </div>
          </div>
        </div>
      </section>

      {/* TYPES OF BUSES */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <span className="section-kicker">Global Fleet Diversity</span>
            <h2>Types of Buses Tracked on CITY BUS</h2>
            <p style={{ color: "var(--cb-muted)" }}>
              From zero-emission electric shuttles and double-deckers to school buses and regional
              luxury coaches, monitor every transit class in one unified platform.
            </p>
          </div>

          <div className="grid-5">
            {BUS_TYPES.map((bus) => (
              <article key={bus.name} className="bus-type-card">
                <img src={bus.img} alt={bus.name} className="bus-type-img" loading="lazy" />
                <div className="bus-type-body">
                  <span className="badge badge-info" style={{ marginBottom: 8 }}>{bus.tag}</span>
                  <h3 style={{ fontSize: "0.98rem", marginBottom: 6 }}>{bus.name}</h3>
                  <p style={{ fontSize: "0.82rem", color: "var(--cb-muted)", margin: 0 }}>
                    {bus.desc}
                  </p>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* HOW GPS TRACKING WORKS */}
      <section className="section" style={{ background: "#FFFFFF", borderTop: "1px solid var(--cb-border)", borderBottom: "1px solid var(--cb-border)" }}>
        <div className="container">
          <div className="section-header">
            <span className="section-kicker">Architecture &amp; Telemetry</span>
            <h2>How GPS Tracking Works</h2>
            <p style={{ color: "var(--cb-muted)" }}>
              Strict separation between authenticated real-world GPS devices and clearly marked
              demonstration simulations ensures complete operational trust.
            </p>
          </div>
          <div className="grid-4">
            {HOW_IT_WORKS.map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.step} className="card" style={{ position: "relative" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
                    <span
                      style={{
                        width: 42,
                        height: 42,
                        borderRadius: 10,
                        background: "#E0F2FE",
                        color: "var(--cb-secondary)",
                        display: "grid",
                        placeItems: "center",
                      }}
                    >
                      <Icon size={20} />
                    </span>
                    <span style={{ fontWeight: 800, color: "#CBD5E1", fontSize: "1.35rem" }}>
                      {item.step}
                    </span>
                  </div>
                  <h3 style={{ fontSize: "1.05rem", marginBottom: 8 }}>{item.title}</h3>
                  <p style={{ fontSize: "0.88rem", color: "var(--cb-muted)", margin: 0 }}>
                    {item.desc}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* LIVE BUS TRACKING PREVIEW */}
      <section className="section">
        <div className="container">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: 16, marginBottom: 22 }}>
            <div>
              <span className="section-kicker">Interactive World Map</span>
              <h2 style={{ marginBottom: 6 }}>Live Bus Tracking Preview</h2>
              <p style={{ margin: 0, color: "var(--cb-muted)" }}>
                Preview simulated global fleet telemetry (labelled DEMO DATA) or switch to authorized REAL GPS feeds.
              </p>
            </div>
            <Link to="/track" className="btn btn-primary">
              Open Full Global Map <ArrowRight size={16} />
            </Link>
          </div>

          <div className="card" style={{ padding: 14 }}>
            <div className="alert-banner demo" style={{ marginBottom: 12 }}>
              <span>
                <strong>DEMO DATA PREVIEW:</strong> Map markers below show simulated demonstration routes across global cities.
              </span>
              <Link to="/track" className="btn btn-navy btn-sm">Launch Live Tracker</Link>
            </div>
            <BusMap buses={previewBuses} height={380} center={[24, 15]} zoom={2} />
          </div>
        </div>
      </section>

      {/* POPULAR ROUTES */}
      <section className="section" style={{ background: "#FFFFFF", borderTop: "1px solid var(--cb-border)", borderBottom: "1px solid var(--cb-border)" }}>
        <div className="container">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: 16, marginBottom: 24 }}>
            <div>
              <span className="section-kicker">Global Transit Corridors</span>
              <h2 style={{ marginBottom: 6 }}>Popular Routes</h2>
              <p style={{ margin: 0, color: "var(--cb-muted)" }}>
                Browse active city routes, inspect stop sequences, and subscribe to email delay alerts.
              </p>
            </div>
            <Link to="/routes" className="btn btn-outline">
              Explore All Routes <ArrowRight size={16} />
            </Link>
          </div>

          <div className="grid-3">
            {routes.map((rt) => (
              <div key={rt.route_id} className="card">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
                  <span className="badge badge-info">{rt.route_id}</span>
                  <span style={{ fontSize: "0.8rem", color: "var(--cb-muted)", fontWeight: 600 }}>
                    {rt.city}, {rt.country}
                  </span>
                </div>
                <h3 style={{ fontSize: "1.05rem", marginBottom: 6 }}>{rt.route_name}</h3>
                <p style={{ fontSize: "0.88rem", color: "var(--cb-muted)", marginBottom: 12 }}>
                  {rt.origin} &rarr; {rt.destination}
                </p>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.82rem", color: "var(--cb-muted)", borderTop: "1px solid var(--cb-border)", paddingTop: 10 }}>
                  <span><Clock size={13} style={{ verticalAlign: "middle" }} /> ~{rt.estimated_duration_min} min</span>
                  <span>{rt.stops?.length || 0} Stops</span>
                  <Link to={`/track?route=${rt.route_id}`} style={{ color: "var(--cb-secondary)", fontWeight: 700 }}>
                    Track Route &rarr;
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* NEARBY BUS LOCATOR PREVIEW */}
      <section className="section">
        <div className="container">
          <div className="card" style={{ background: "linear-gradient(135deg, #142B4A, #1E4477)", color: "#fff", padding: 34 }}>
            <div className="grid-2" style={{ alignItems: "center" }}>
              <div>
                <span className="badge badge-info" style={{ marginBottom: 12 }}>
                  <Compass size={14} /> Permission-First Geolocation
                </span>
                <h2 style={{ color: "#fff", marginBottom: 10 }}>Nearby Bus Locator</h2>
                <p style={{ color: "#CBD5E1", marginBottom: 20 }}>
                  Click <strong>USE MY CURRENT LOCATION</strong> on our Nearby Buses page to detect
                  buses within <strong>1 km, 3 km, 5 km, or 10 km</strong> of you, with live distance
                  and estimated arrival times. We never access your GPS without explicit browser permission.
                </p>
                <Link to="/nearby" className="btn btn-primary">
                  <Navigation size={16} /> Find Nearby Buses Now
                </Link>
              </div>
              <div className="grid-2" style={{ gap: 12 }}>
                {["1 km Walkable", "3 km Neighborhood", "5 km District", "10 km Metro Radius"].map((label) => (
                  <div
                    key={label}
                    style={{
                      background: "rgba(255,255,255,0.1)",
                      border: "1px solid rgba(255,255,255,0.18)",
                      borderRadius: 12,
                      padding: 16,
                    }}
                  >
                    <div style={{ fontWeight: 700, fontSize: "1rem", marginBottom: 4 }}>{label}</div>
                    <div style={{ fontSize: "0.8rem", color: "#CBD5E1" }}>
                      Instant Haversine distance &amp; ETA ranking
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* WHY CHOOSE CITY BUS & FEATURES */}
      <section id="about" className="section" style={{ background: "#FFFFFF", borderTop: "1px solid var(--cb-border)" }}>
        <div className="container">
          <div className="section-header">
            <span className="section-kicker">Why Choose CITY BUS</span>
            <h2>Built for Commuters, Engineered for Transit Authorities</h2>
          </div>
          <div id="features" className="grid-3">
            <div className="card">
              <Globe size={24} color="#2697E8" />
              <h3 style={{ marginTop: 12 }}>Worldwide Multi-City Support</h3>
              <p style={{ color: "var(--cb-muted)", fontSize: "0.9rem", margin: 0 }}>
                Explore routes and vehicles across North America, Europe, Asia, and the Middle East
                using OpenStreetMap and UTC-normalized timestamps.
              </p>
            </div>
            <div className="card">
              <Lock size={24} color="#16A34A" />
              <h3 style={{ marginTop: 12 }}>Verified GPS &amp; Role-Based Security</h3>
              <p style={{ color: "var(--cb-muted)", fontSize: "0.9rem", margin: 0 }}>
                Device-key authentication prevents spoofed bus coordinates, while Super Admin,
                Transport Admin, and GPS Operator roles isolate control operations.
              </p>
            </div>
            <div className="card">
              <Bell size={24} color="#EA580C" />
              <h3 style={{ marginTop: 12 }}>Amazon SNS Email Notifications</h3>
              <p style={{ color: "var(--cb-muted)", fontSize: "0.9rem", margin: 0 }}>
                Passengers receive timely route change, bus delay, and service disruption alerts
                published directly via Amazon SNS.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CONTACT */}
      <section id="contact" className="section">
        <div className="container">
          <div className="card grid-2" style={{ alignItems: "center" }}>
            <div>
              <span className="section-kicker">Contact Transit Operations</span>
              <h2>Need Help or Want to Connect an Official GPS Fleet?</h2>
              <p style={{ color: "var(--cb-muted)" }}>
                Municipal transit agencies and fleet operators can provision hardware GPS trackers
                and integrate official GTFS-RT / OBD-II feeds through our Admin GPS Console.
              </p>
            </div>
            <div style={{ display: "grid", gap: 12 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <Mail size={18} color="#2697E8" />
                <span><strong>Operations Email:</strong> support@citybus-transit.example</span>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <Phone size={18} color="#2697E8" />
                <span><strong>24/7 Dispatch Desk:</strong> +1 (800) 555-BUS1</span>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <ShieldCheck size={18} color="#2697E8" />
                <span><strong>Admin Portal:</strong> <Link to="/admin/login" style={{ color: "var(--cb-secondary)", fontWeight: 700 }}>/admin/login</Link></span>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
