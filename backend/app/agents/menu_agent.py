# backend/app/agents/menu_agent.py
import logging
import re
from typing import Sequence, Dict, Any
import httpx
from bs4 import BeautifulSoup

from backend.app.agents._base import Agent, Candidate
from backend.app.utils.openai_helper import chat_completion

class MenuAgent(Agent):
    name = "menu"

    async def run(
        self,
        *,
        user_input: str,
        user_ctx: Dict[str, Any],
        candidates: Sequence[Candidate],
    ) -> Sequence[Candidate]:
        logging.info("[MenuAgent] 실행됨 – 후보 %d개", len(candidates))

        results = []
        async with httpx.AsyncClient() as client:
            for c in candidates:
                url = c["raw"]["place_url"]
                menus = await self._scrape_menus(client, url)
                if not menus:
                    # GPT fallback: 한두 개만 뽑아달라고 요청
                    prompt = (
                        f"한식당 '{c['place_name']}'의 대표 메뉴 3가지를 "
                        "한글로 쉼표(,)로만 구분해서 알려주세요."
                    )
                    text = chat_completion(prompt, max_tokens=32, temperature=0.7)
                    menus = [m.strip() for m in text.split(",") if m.strip()]
                c["menus"] = menus
                results.append(c)
        return results

    async def _scrape_menus(self, client: httpx.AsyncClient, url: str) -> list[str]:
        try:
            res = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            html = res.text
            soup = BeautifulSoup(html, "html.parser")
            # 예: <span class="menu_txt">갈비탕</span> 같은 구조
            items = [el.get_text(strip=True)
                     for el in soup.select("span.menu_txt")]
            # 중복 제거
            return list(dict.fromkeys(items))
        except Exception:
            return []
