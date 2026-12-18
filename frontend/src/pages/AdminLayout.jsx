import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Bell,
  Bus,
  CalendarClock,
  Cpu,
  LayoutDashboard,
  LogOut,
  MapPin,
  Route as RouteIcon,
  ShieldCheck,
} from "lucide-react";
import { useAdminAuth } from "../context/AdminAuthContext";

export default function AdminLayout() {
  const { admin, logoutAdmin, can } = useAdminAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logoutAdmin();
    navigate("/admin/login");
  };

  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <div style={{ padding: "8px 10px 16px", borderBottom: "1px solid rgba(255,255,255,0.12)", marginBottom: 8 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 800, fontSize: "1rem" }}>
            <ShieldCheck size={18} color="#38BDF8" />
            <span>ADMIN CONTROL</span>
          </div>
          <div style={{ fontSize: "0.8rem", color: "#94A3B8", marginTop: 4 }}>
            {admin?.full_name}
          </div>
          <span className="badge badge-info" style={{ marginTop: 6 }}>{admin?.role}</span>
        </div>

        <NavLink to="/admin/dashboard" className="admin-nav-item">
          <LayoutDashboard size={17} /> Dashboard
        </NavLink>
        {can("buses:read") && (
          <NavLink to="/admin/buses" className="admin-nav-item">
            <Bus size={17} /> Bus Management
          </NavLink>
        )}
        {can("routes:read") && (
          <NavLink to="/admin/routes" className="admin-nav-item">
            <RouteIcon size={17} /> Route Management
          </NavLink>
        )}
        {can("schedules:read") && (
          <NavLink to="/admin/schedules" className="admin-nav-item">
            <CalendarClock size={17} /> Schedule Management
          </NavLink>
        )}
        {can("gps:read") && (
          <NavLink to="/admin/gps" className="admin-nav-item">
            <MapPin size={17} /> GPS Monitoring
          </NavLink>
        )}
        {(can("devices:read") || can("gps:read")) && (
          <NavLink to="/admin/devices" className="admin-nav-item">
            <Cpu size={17} /> GPS Devices
          </NavLink>
        )}
        {can("notifications:read") && (
          <NavLink to="/admin/notifications" className="admin-nav-item">
            <Bell size={17} /> Notifications (SNS)
          </NavLink>
        )}

        <button
          type="button"
          onClick={handleLogout}
          className="admin-nav-item"
          style={{ marginTop: "auto", background: "rgba(220, 38, 38, 0.16)", border: "none", cursor: "pointer", color: "#FCA5A5" }}
        >
          <LogOut size={17} /> Sign Out Admin
        </button>
      </aside>

      <main className="admin-main">
        <Outlet />
      </main>
    </div>
  );
}
