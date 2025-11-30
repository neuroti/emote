import { useState } from "react";
import {
  Container,
  Stack,
  Button,
  TextField,
  CircularProgress,
} from "@mui/material";
import { useQuery } from "@tanstack/react-query";
import { api } from "../lib/axios";
import {type RecommendItem } from "../types/recommend";
import ResultCard from "../components/ResultCard";
import { saveLocation } from "../api/recommend";

export default function RecommendPage() {
  const [query, setQuery] = useState("");
  const [loc, setLoc] = useState<{ lat: number; lng: number } | null>(null);

  // ─────────  React-Query ─────────
  const { data, refetch, isFetching, error } = useQuery({
    queryKey: ["recommend", loc, query],
    enabled: false,
    queryFn: () =>
      api
        .get<RecommendItem[]>("/recommend", {
          params: { lat: loc!.lat, lng: loc!.lng, q: query },
        })
        .then((r) => r.data),
  });

  // ─────────  이벤트 핸들러 ─────────
  const locate = () =>
  navigator.geolocation.getCurrentPosition(async (p) => {
    const coords = { lat: p.coords.latitude, lng: p.coords.longitude };
    setLoc(coords);
    try { await saveLocation(coords.lat, coords.lng); } catch {/* 무시 */}
  });

  const request = () => {
    if (!loc) return alert("📍 위치를 먼저 가져오세요!");
    if (!query.trim()) return alert("기분·키워드를 입력하세요!");
    refetch();
  };

  return (
    <Container sx={{ mt: 4 }}>
      {/* 입력 영역 */}
      <Stack direction="row" spacing={2}>
        <Button onClick={locate}>📍 위치</Button>
        <TextField
          fullWidth
          label="오늘 기분"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <Button variant="contained" onClick={request} disabled={isFetching}>
          {isFetching ? <CircularProgress size={20} /> : "추천"}
        </Button>
      </Stack>

      {/* 결과 영역 */}
      {error && (
        <p style={{ color: "red" }}>추천을 불러오지 못했습니다. {String(error)}</p>
      )}
      <Stack spacing={2} sx={{ mt: 4 }}>
        {data?.map((it, i) => <ResultCard key={i} item={it} />)}
      </Stack>
    </Container>
  );
}
