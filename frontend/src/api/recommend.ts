import { api } from "../lib/axios";
import {type RecommendItem } from "../types/recommend";

export const getRecommend = (lat: number, lng: number, q: string) =>
  api.get<RecommendItem[]>("/recommend", { params: { lat, lng, q } })
     .then(r => r.data);

export const saveLocation = (lat: number, lng: number) =>
  api.post("/users/location", { lat, lng });
