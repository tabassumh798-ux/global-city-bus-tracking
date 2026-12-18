import { createContext, useContext, useEffect, useState } from "react";
import { api, PASSENGER_TOKEN_KEY } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem(PASSENGER_TOKEN_KEY);
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get("/api/auth/me", "passenger")
      .then((res) => setUser(res.user))
      .catch(() => localStorage.removeItem(PASSENGER_TOKEN_KEY))
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const res = await api.post("/api/auth/login", { email, password });
    localStorage.setItem(PASSENGER_TOKEN_KEY, res.token);
    setUser(res.user);
    return res.user;
  };

  const register = async (payload) => {
    const res = await api.post("/api/auth/register", payload);
    localStorage.setItem(PASSENGER_TOKEN_KEY, res.token);
    setUser(res.user);
    return res.user;
  };

  const logout = async () => {
    try {
      await api.post("/api/auth/logout", {}, "passenger");
    } catch {
      // Clear local session regardless
    }
    localStorage.removeItem(PASSENGER_TOKEN_KEY);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function usePassengerAuth() {
  return useContext(AuthContext);
}
