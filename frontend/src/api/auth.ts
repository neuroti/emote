import { api } from "../lib/axios";

export const login = (username: string, password: string) => {
  // FastAPI `OAuth2PasswordRequestForm` 형식
  const body = new URLSearchParams({ username, password });

  return api
    .post<{ access_token: string }>("/auth/login", body, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    })
    .then((r) => r.data.access_token);
};

export const register = (user: {
  name: string;
  password: string;
  age: number;
  gender: string;
  height_cm: number;
  weight_kg: number;
  activity_level: string;
}) => api.post("/users/register", user);

export const getMe = () => api.get("/users/me").then(r => r.data);