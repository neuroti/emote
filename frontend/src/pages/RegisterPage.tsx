import { useState } from "react";
import { TextField, Button, Container, Stack, Alert } from "@mui/material";
import { register } from "../api/auth";
import { useNavigate } from "react-router-dom";

export default function RegisterPage() {
  const nav = useNavigate();
  const [user, setUser] = useState({
    name: "", password: "", age: 25, gender: "male",
    height_cm: 170, weight_kg: 70, activity_level: "medium",
  });
  const [err, setErr] = useState("");

  const submit = async () => {
    try {
      await register(user);
      nav("/login");
    } catch (e: any) {
      const d = e.response?.data?.detail;
      let msg = "등록 실패";
      if (typeof d === "string") msg = d;
      else if (Array.isArray(d)) msg = d.map((x:any)=>x.msg).join(", ");
      else msg = e.message;
      setErr(msg);
    }
  };

  return (
    <Container sx={{ mt: 8, maxWidth: 400 }}>
      <Stack spacing={2}>
        <TextField label="아이디" value={user.name}
          onChange={e=>setUser({...user,name:e.target.value})}/>
        <TextField label="비밀번호" type="password" value={user.password}
          onChange={e=>setUser({...user,password:e.target.value})}/>
        {/* 필요한 추가 필드… */}
        {err && <Alert severity="error">{err}</Alert>}
        <Button variant="contained" onClick={submit}>회원가입</Button>
      </Stack>
    </Container>
  );
}
