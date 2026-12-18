import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { Bus, Menu, ShieldCheck, X } from "lucide-react";
import { usePassengerAuth } from "../context/AuthContext";
import { useAdminAuth } from "../context/AdminAuthContext";

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const { user, logout } = usePassengerAuth();
  const { admin } = useAdminAuth();

  const closeMenu = () => setOpen(false);

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="brand" onClick={closeMenu}>
          <span className="brand-mark">
            <Bus size={20} />
          </span>
          <span>CITY BUS</span>
        </Link>

        <button
          type="button"
          className="nav-toggle"
          aria-label="Toggle navigation"
          onClick={() => setOpen((v) => !v)}
        >
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>

        <div
          className={`nav-menu ${open ? "open" : ""}`}
          style={{ display: open ? "flex" : undefined, alignItems: "center", gap: 18, flex: 1, justifyContent: "space-between" }}
        >
          <nav className="nav-links" aria-label="Main navigation">
            <NavLink to="/" className="nav-link" onClick={closeMenu} end>Home</NavLink>
            <a href="/#about" className="nav-link" onClick={closeMenu}>About</a>
            <NavLink to="/routes" className="nav-link" onClick={closeMenu}>Bus Routes</NavLink>
            <NavLink to="/track" className="nav-link" onClick={closeMenu}>Live Tracking</NavLink>
            <NavLink to="/nearby" className="nav-link" onClick={closeMenu}>Nearby Buses</NavLink>
            <a href="/#features" className="nav-link" onClick={closeMenu}>Features</a>
            <a href="/#contact" className="nav-link" onClick={closeMenu}>Contact</a>
          </nav>

          <div className="nav-actions">
            {user ? (
              <>
                <Link to="/alerts" className="btn btn-outline-light btn-sm" onClick={closeMenu}>
                  {user.full_name.split(" ")[0]} (Alerts)
                </Link>
                <button type="button" className="btn btn-outline-light btn-sm" onClick={logout}>
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="nav-link" onClick={closeMenu}>Login</Link>
                <Link to="/register" className="btn btn-primary btn-sm" onClick={closeMenu}>Register</Link>
              </>
            )}

            <Link
              to={admin ? "/admin/dashboard" : "/admin/login"}
              className="btn btn-outline-light btn-sm"
              onClick={closeMenu}
              title="Separate Administrator Portal"
            >
              <ShieldCheck size={15} />
              {admin ? "Admin Panel" : "Admin Login"}
            </Link>
          </div>
        </div>
      </div>
    </header>
  );
}
