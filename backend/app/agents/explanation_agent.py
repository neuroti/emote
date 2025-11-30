# backend/app/agents/explanation_agent.py
import asyncio
import logging

import anyio
from typing       import Sequence, Dict, Any, List
from ._base        import Agent, Candidate
from ..utils.openai_helper import chat_completion

DEFAULT_REASON = "추천 이유 준비 중"

class ExplanationAgent(Agent):
    name = "explanation"

    async def run(
        self,
        *,
        user_input: str,
        user_ctx:   Dict[str, Any],
        candidates: Sequence[Candidate],
    ) -> Sequence[Candidate]:
        logging.info("[MenuAgent] 실행됨 – 후보 %d개", len(candidates))

        # 1) 각 Candidate 에 대해 prompt 미리 생성
        prompts: List[str] = []
        for c in candidates:
            target = c.get("dish_name") or c["place_name"]
            emo    = c.get("emotion", "")
            base   = c.get("emotion_explanation", "")

            if base and base != DEFAULT_REASON:
                prompts.append(
                    f"사용자가 '{emo}' 감정을 느낄 때 '{target}'을(를) 추천하는 이유를 과학적 근거를 기반으로 "
                    f"25자 내외 존댓말로 자연스럽게 표현하세요.\n원문: {base}"
                )
            else:
                prompts.append(
                    f"사용자가 '{emo}' 감정을 느낄 때 '{target}'을(를) 추천하는 "
                    "이유를 과학적 근거를 기반으로 25자 내외 존댓말로 작성하세요."
                )

        # 2) to_thread 로 병렬로 GPT 호출
        tasks = [
            anyio.to_thread.run_sync(
                lambda p=prompt: chat_completion(
                    p, max_tokens=60, temperature=0.7
                )
            )
            for prompt in prompts
        ]
        responses = []
        try:
            responses = await asyncio.gather(*tasks)
        except Exception:
            # 어떤 하나라도 실패하면 최소 default reason 유지
            responses = [DEFAULT_REASON] * len(candidates)

        # 3) 결과 매핑
        for c, text in zip(candidates, responses):
            # 빈 응답 처리
            if not text or len(text.strip()) < 5:
                c["emotion_explanation"] = DEFAULT_REASON
            else:
                c["emotion_explanation"] = text.strip()

        return list(candidates)