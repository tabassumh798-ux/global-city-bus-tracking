import { Link } from "react-router-dom";
import { Bus, Globe, Mail, MapPin, Phone, ShieldCheck } from "lucide-react";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="grid-4">
          <div>
            <div className="brand" style={{ marginBottom: 12 }}>
              <span className="brand-mark"><Bus size={18} /></span>
              <span>CITY BUS</span>
            </div>
            <p style={{ fontSize: "0.88rem", color: "#94A3B8", margin: 0 }}>
              Global Smart-City Transport Management &amp; Real-Time GPS Telemetry Platform powered
              by OpenStreetMap, Python Flask, Amazon DynamoDB, and Amazon SNS.
            </p>
          </div>

          <div>
            <h4>Passenger Services</h4>
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "grid", gap: 8, fontSize: "0.88rem" }}>
              <li><Link to="/track">Global Live Tracking</Link></li>
              <li><Link to="/nearby">Nearby Bus Locator</Link></li>
              <li><Link to="/routes">Explore Bus Routes</Link></li>
              <li><Link to="/login">Passenger Login &amp; Alerts</Link></li>
            </ul>
          </div>

          <div>
            <h4>Operations &amp; Admin</h4>
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "grid", gap: 8, fontSize: "0.88rem" }}>
              <li><Link to="/admin/login">Administrator Login</Link></li>
              <li><Link to="/admin/dashboard">Fleet Control Dashboard</Link></li>
              <li><Link to="/admin/gps">GPS Monitoring Center</Link></li>
              <li><Link to="/admin/notifications">SNS Service Alerts</Link></li>
            </ul>
          </div>

          <div>
            <h4>Global Transit Desk</h4>
            <div style={{ display: "grid", gap: 8, fontSize: "0.88rem", color: "#94A3B8" }}>
              <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <Globe size={15} /> Worldwide Multi-City Operations
              </span>
              <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <Mail size={15} /> support@citybus-transit.example
              </span>
              <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <Phone size={15} /> +1 (800) 555-BUS1
              </span>
              <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <MapPin size={15} /> Smart Mobility Cloud Control
              </span>
            </div>
          </div>
        </div>

        <div className="footer-bottom">
          <span>&copy; {new Date().getFullYear()} CITY BUS Smart Transport Platform. All rights reserved.</span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <ShieldCheck size={14} /> Role-Based Admin Access &amp; Authenticated GPS Ingestion
          </span>
        </div>
      </div>
    </footer>
  );
}
