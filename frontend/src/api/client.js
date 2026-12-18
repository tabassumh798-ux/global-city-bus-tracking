const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

export const PASSENGER_TOKEN_KEY = "cb_passenger_token";
export const ADMIN_TOKEN_KEY = "cb_admin_token";

async function request(path, { method = "GET", body, tokenType = "none" } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (tokenType === "passenger") {
    const token = localStorage.getItem(PASSENGER_TOKEN_KEY);
    if (token) headers.Authorization = `Bearer ${token}`;
  } else if (tokenType === "admin") {
    const token = localStorage.getItem(ADMIN_TOKEN_KEY);
    if (token) headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data.error || `Request failed (${res.status})`);
    err.status = res.status;
    err.payload = data;
    throw err;
  }
  return data;
}

export const api = {
  get: (path, tokenType = "none") => request(path, { method: "GET", tokenType }),
  post: (path, body, tokenType = "none") => request(path, { method: "POST", body, tokenType }),
  put: (path, body, tokenType = "none") => request(path, { method: "PUT", body, tokenType }),
  del: (path, tokenType = "none") => request(path, { method: "DELETE", tokenType }),
};
