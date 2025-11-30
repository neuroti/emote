// frontend/src/components/ResultCard.tsx
 import { Card, CardContent, Typography } from "@mui/material";
 import { type RecommendItem } from "../types/recommend";

 export default function ResultCard({ item }: { item: RecommendItem }) {
   return (
     <Card>
       <CardContent>
         {/* 1) 음식점 이름 */}
         <Typography variant="h6">{item.place_name}</Typography>


        {/* 2) 메뉴 리스트 */}
        {item.menus && item.menus.length > 0 && (
           <Typography variant="body2" color="text.secondary">
             메뉴: {item.menus.join(", ")}
           </Typography>
         )}

         {/* 3) 추천 메뉴 */}
         {item.dish_name && (
           <Typography variant="subtitle2" sx={{ mt: 1 }}>
             추천 메뉴: {item.dish_name}
             {item.dish_explanation && ` — ${item.dish_explanation}`}
           </Typography>
         )}

         {/* 4) 감정 기반 설명 */}
         <Typography color="text.secondary" sx={{ mt: 1 }}>
           {item.emotion_explanation || "추천 이유 준비 중"}
         </Typography>

         {/* 5) 거리·칼로리 */}
         <Typography sx={{ mt: 1 }}>
           🚶 {Math.round(item.distance)} m&nbsp;|&nbsp;🔥 {Math.round(item.calorie)} kcal
           {item.note && ` (${item.note})`}
         </Typography>
       </CardContent>
     </Card>
   );
 }