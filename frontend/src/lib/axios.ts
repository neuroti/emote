import axios from "axios";

export const api = axios.create({ baseURL: "/api" });

/* ── 토큰 첨부 ───────────────────────────── */
api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem("token");
 if (token) cfg.headers.Authorization = `Bearer ${token}`;
  return cfg;
});
