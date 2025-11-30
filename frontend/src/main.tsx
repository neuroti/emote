// frontend/src/main.tsx
import React from "react";
import ReactDOM from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import App from "./App";
import "./index.css";              // 기존 글로벌 스타일

/* ────────────────── React-Query 클라이언트 ────────────────── */
const queryClient = new QueryClient();

/* ────────────────── React 엔트리 ──────────────────────────── */
ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />                     {/* BrowserRouter 는 App 내부에 포함됨 */}
    </QueryClientProvider>
  </React.StrictMode>,
);
