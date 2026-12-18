import { createContext, useContext, useEffect, useState } from "react";
import { ADMIN_TOKEN_KEY, api } from "../api/client";

const AdminAuthContext = createContext(null);

export function AdminAuthProvider({ children }) {
  const [admin, setAdmin] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem(ADMIN_TOKEN_KEY);
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get("/api/admin/me", "admin")
      .then((res) => setAdmin(res.admin))
      .catch(() => localStorage.removeItem(ADMIN_TOKEN_KEY))
      .finally(() => setLoading(false));
  }, []);

  const loginAdmin = async (email, password) => {
    const res = await api.post("/api/admin/login", { email, password });
    localStorage.setItem(ADMIN_TOKEN_KEY, res.token);
    setAdmin(res.admin);
    return res.admin;
  };

  const logoutAdmin = async () => {
    try {
      await api.post("/api/admin/logout", {}, "admin");
    } catch {
      // Clear session token locally
    }
    localStorage.removeItem(ADMIN_TOKEN_KEY);
    setAdmin(null);
  };

  const can = (permission) => {
    if (!admin) return false;
    const perms = admin.permissions || [];
    return perms.includes("*") || perms.includes(permission);
  };

  return (
    <AdminAuthContext.Provider value={{ admin, loading, loginAdmin, logoutAdmin, can }}>
      {children}
    </AdminAuthContext.Provider>
  );
}

export function useAdminAuth() {
  return useContext(AdminAuthContext);
}
