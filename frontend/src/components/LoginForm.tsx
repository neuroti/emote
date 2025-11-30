// src/components/LoginForm.tsx
import { useState } from "react";
import axios from "axios";

export default function LoginForm() {
  const [name, setName] = useState("");
  const [pw, setPw] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const login = async () => {
    const body = new URLSearchParams({ username: name, password: pw });
    const res = await axios.post("/api/auth/login", body, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
    setToken(res.data.access_token);
    localStorage.setItem("jwt", res.data.access_token);
  };
  return (
    <div className="flex flex-col gap-2">
      <input placeholder="이름" value={name} onChange={(e) => setName(e.target.value)} className="border p-2" />
      <input placeholder="비밀번호" type="password" value={pw} onChange={(e) => setPw(e.target.value)} className="border p-2" />
      <button onClick={login} className="bg-emerald-600 text-white p-2 rounded">로그인</button>
      {token && <p className="break-all text-xs">token: {token}</p>}
    </div>
  );
}
