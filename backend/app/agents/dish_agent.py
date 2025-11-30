# backend/app/agents/dish_agent.py
import logging
from typing import Sequence, Dict, Any, List
from backend.app.utils.openai_helper import chat_completion
from backend.app.agents._base import Agent, Candidate

class DishAgent(Agent):
    name = "dish"

    async def run(
        self,
        *,
        user_input: str,
        user_ctx: Dict[str, Any],
        candidates: Sequence[Candidate],
    ) -> Sequence[Candidate]:

        logging.info("[MenuAgent] 실행됨 – 후보 %d개", len(candidates))

        results: List[Candidate] = []
        for c in candidates:
            place = c["place_name"]
            emotion = c.get("emotion", "")
            # GPT에게 “이 음식점에서 이 감정에 맞춰 이 메뉴를 추천해 달라”고 요청
            prompt = (
                f"사용자가 '{emotion}' 감정을 느낄 때, "
                f"'{place}' 음식점에서 가장 잘 어울리는 메뉴 하나를 추천하고, "
                "메뉴명과 15자 내외 간단 설명을 '메뉴:설명' 형식으로 알려주세요."
            )
            resp = chat_completion(prompt, max_tokens=32, temperature=0.7)
            # “김치찌개:얼큰하고 따뜻한…” → 분리
            if ":" in resp:
                dish, desc = resp.split(":", 1)
            else:
                # fallback
                dish, desc = resp, ""
            c["dish_name"]        = dish.strip()
            c["dish_explanation"] = desc.strip()
            results.append(c)
        return results
