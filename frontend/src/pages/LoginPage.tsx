import { useState } from "react";
import { TextField, Button, Container, Stack, Alert } from "@mui/material";
import { login } from "../api/auth";
import { useNavigate, useLocation } from "react-router-dom";

export default function LoginPage() {
  const nav = useNavigate();
  const loc = useLocation();
  const [form, setForm] = useState({ username: "", password: "" });
  const [err, setErr] = useState("");

  const onSubmit = async () => {
    try {
      const token = await login(form.username, form.password);
      localStorage.setItem("token", token);
      nav((loc.state as any)?.from?.pathname ?? "/recommend", { replace: true });
    } catch (e: any) {
      /* ───── FastAPI ValidationError → detail: [{loc,msg,type}] ───── */
      const d = e.response?.data?.detail;
      let msg = "로그인 실패";
      if (typeof d === "string") msg = d;
      else if (Array.isArray(d)) msg = d.map((x: any) => x.msg).join(", ");
      else msg = e.message;
      setErr(msg);
    }
  };

  return (
    <Container sx={{ mt: 8, maxWidth: 400 }}>
      <Stack spacing={2}>
        <TextField
          label="아이디"
          value={form.username}
          onChange={(e) => setForm({ ...form, username: e.target.value })}
        />
        <TextField
          label="비밀번호"
          type="password"
          value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })}
        />
        {err && <Alert severity="error">{err}</Alert>}
        <Button variant="contained" onClick={onSubmit}>
          로그인
        </Button>
      </Stack>
    </Container>
  );
}
