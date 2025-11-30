# backend/scripts/test_menu_agent.py
import asyncio
from backend.app.services.kakao import search_restaurants
from backend.app.utils.kakao_adapt import kakao_to_candidate
from backend.app.agents.menu_agent import MenuAgent

async def main():
    # ① 샘플로 5개만 조회
    docs = await search_restaurants("음식점", 37.5675038430283, 126.98031824515, size=5)
    cands = [kakao_to_candidate(d) for d in docs]

    # ② MenuAgent 로 메뉴 긁어오기
    agent = MenuAgent()
    out = await agent.run(user_input="", user_ctx={}, candidates=cands)

    # ③ 결과 찍어보기
    for c in out:
        print(f"{c['place_name']} →", c.get("menus"))

if __name__ == "__main__":
    asyncio.run(main())
