# backend/scripts/generate_food_seed.py

import json
import re
from collections import OrderedDict
from deep_translator import GoogleTranslator
from backend.app.utils.openai_helper import chat_completion

# ① LLM 에게 한식 30가지 요청
prompt = (
    "한국의 대표적인 한식 30가지를 "
    "JSON 배열 형태로 한글로만 알려주세요.\n"
    "예시 포맷: [\"김치찌개\", \"불고기\", ...]\n"
    "배열 이외의 설명은 없이, 순수 JSON 배열만 출력해 주세요."
)
raw_resp = chat_completion(prompt, max_tokens=300, temperature=0)

# ② 응답 로그 출력 (디버깅용)
# // 디버깅 시 한 번만 켜고, 나중엔 주석 처리해도 좋습니다.
print("🧾 LLM raw_resp:", raw_resp)

# ③ JSON블록만 추출 & strip
s = raw_resp.strip()
# 배열이 바로 시작하지 않으면 내부에 JSON 부분을 regex 로 찾음
if not s.startswith("["):
    m = re.search(r"\[.*\]", s, flags=re.DOTALL)
    s = m.group(0) if m else s

# ④ 파싱 시도 & 예외 처리
try:
    kor_list = json.loads(s)
    if not isinstance(kor_list, list):
        raise ValueError("파싱 결과가 리스트가 아님")
except Exception as e:
    print("❌ JSON 파싱 실패:", e)
    kor_list = []  # 빈 배열로 대체

# ⑤ 중복 제거 (순서 보존)
kor_list = list(OrderedDict.fromkeys(kor_list))

# ⑥ 한국어 → 영어 번역
translator = GoogleTranslator(source='ko', target='en')
eng_map = {}
for name in kor_list:
    try:
        eng = translator.translate(name)
    except Exception:
        eng = name
    eng_map[name] = eng

# ⑦ 파일로 저장
with open("backend/data/korean_food_seed.json", "w", encoding="utf-8") as f:
    json.dump(kor_list, f, ensure_ascii=False, indent=2)
with open("backend/data/korean_food_eng_map.json", "w", encoding="utf-8") as f:
    json.dump(eng_map, f, ensure_ascii=False, indent=2)

print(f"✅ Generated {len(kor_list)} unique items")
print("→ backend/data/korean_food_seed.json")
print("→ backend/data/korean_food_eng_map.json")