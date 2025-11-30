export interface RecommendItem {
  place_name:       string;
  distance:         number;
  calorie:          number;
  note?:            string;
  menus?:           string[];   // ← 메뉴 리스트
  dish_name?:       string;     // ← 추천 메뉴
  dish_explanation?: string;     // ← 메뉴 설명
  emotion?:         string;
  emotion_explanation: string;
}
