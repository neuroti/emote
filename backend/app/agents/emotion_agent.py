# backend/app/agents/emotion_agent.py
import logging
from typing import Sequence, Dict, Any, List
import asyncio

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from openai import OpenAI
import cohere

from backend.app.agents._base import Agent, Candidate
from backend.app.agents.emotion_detector import detect_primary_emotion
from backend.app.db.session import AsyncSessionLocal
from backend.app.models.food import Food
from backend.app.services.rag_pipeline import retriever, model
from backend.app.core.config import settings
from backend.app.utils.openai_helper import chat_completion

# ───────────────── DB-driven 감정 매핑 ─────────────────
async def _load_emotion_map() -> Dict[str, str]:
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(text("SELECT raw_label, std_label FROM emotion_map"))).all()
    return {r.raw_label: r.std_label for r in rows}

EMO_MAP: Dict[str, str] = {}

def _init_emotion_map():
    async def _loader():
        global EMO_MAP
        EMO_MAP = await _load_emotion_map()

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        asyncio.run(_loader())
    else:
        loop.create_task(_loader())

_init_emotion_map()

def normalize_emotion(label: str) -> str:
    return EMO_MAP.get(label, label)

# ───────────────── LLM 클라이언트 초기화 ───────────────
openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
co_client    = cohere.Client(settings.COHERE_API_KEY)

# ───────────────── 단일 라벨 추출 & 재질문 ───────────────
def _llm_single_label(sentence: str) -> str:
    prompt = (
        "다음 문장에서 핵심 감정을 하나만 고르세요 (기쁨|슬픔|불안|화남|설렘|지루). "
        f"문장: {sentence!r}\n감정:"
    )
    rsp = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1,
        temperature=0,
    )
    return rsp.choices[0].message.content.strip()

def _llm_rephrase_request() -> str:
    prompt = "사용자에게 기분을 묻는 한-줄 질문을 존댓말로, 매번 다르게 작성해줘."
    rsp = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=40,
        temperature=0.9,
    )
    return rsp.choices[0].message.content.strip()

# ───────────────── 감정 추출 다중 라벨 ─────────────────
def _detect_primary_emotions(text: str) -> List[str]:
    first = detect_primary_emotion(text, None)
    if not first:
        first = _llm_single_label(text)
    words = text.split()
    second = None
    if len(words) > 2:
        mid = len(words) // 2
        second = detect_primary_emotion(" ".join(words[mid:]), None)
    labels = [lbl for lbl in ({first, second} - {None})]
    return labels[:2]

# ───────────────── RAG 다중 필터 ───────────────────────
def mm_rerank(query: str, docs: List[Dict[str, Any]], k: int = 5) -> List[Dict]:
    if len(docs) <= k:
        return docs
    ranked = co_client.rerank(
        model="rerank-multilingual-v3.0",
        query=query,
        documents=[d.get("explanation") or d["food"] for d in docs],
        top_n=k,
    ).results
    return [docs[r.index] for r in ranked]

def diversity_buckets(
    docs: List[Dict[str, Any]],
    k: int = 5,                    # ← 기본값 5로 추가
) -> List[Dict[str, Any]]:
    seen, res = set(), []
    for d in docs:
        tag = d.get("food_tag") or d["food"][:2]
        if tag in seen:
            continue
        seen.add(tag)
        res.append(d)
        if len(res) >= k:
            break
    return res

# ───────────────── EmotionAgent 정의 ────────────────────
class EmotionAgent(Agent):
    name = "emotion"

    def __init__(self, db: AsyncSession):
        self.db = db

    async def run(self, *, user_input, user_ctx, candidates):
        # 1) 감정 추출, RAG → final_recs (List[Dict], 각 rec["food"], rec["explanation"] 포함)
        emotions = _detect_primary_emotions(user_input)
        std_labels = [normalize_emotion(e) for e in emotions]
        merged_q   = " ".join(std_labels)

        raw_recs   = retriever.retrieve(model.encode(merged_q), k=20)
        reranked   = mm_rerank(merged_q, raw_recs, k=7)
        final_recs = diversity_buckets(reranked, k=7)

        # 2) DB에서 칼로리 보강 (기존대로)
        if self.db:
            for r in final_recs:
                row = await self.db.scalar(
                    select(Food).where(Food.name.ilike(f"%{r['food']}%"))
                )
                if row:
                    r["calorie"] = row.calories

        # 3) final_recs에 기반해 candidates 재구성
        out = []
        for rec in final_recs:
            want_food = rec["food"]        # 예: "김치찌개"
            for c in candidates:
                menus = c.get("menus", [])
                # 해당 음식점이 이 메뉴를 제공한다면
                if want_food in menus:
                    # 감정 정보와 설명 붙이고
                    c["emotion"] = std_labels[0]
                    c["emotion_explanation"] = rec.get("explanation", "")
                    out.append(c)
                    break
        # 4) 만약 matched < k개라면, 나머지는 거리순 candidates로 채우기
        if len(out) < len(final_recs):
            for c in candidates:
                if c not in out:
                    c["emotion"] = std_labels[0]
                    c["emotion_explanation"] = "추천 이유 준비 중"
                    out.append(c)
                if len(out) >= len(final_recs):
                    break

        return out