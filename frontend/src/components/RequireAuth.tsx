import { Navigate, useLocation } from "react-router-dom";
import {type ReactNode } from "react";

export default function RequireAuth({ children }: { children: ReactNode }) {
  const tok = localStorage.getItem("token");
  const loc = useLocation();
  if (!tok) return <Navigate to="/login" state={{ from: loc }} replace />;
  return <>{children}</>;
}
