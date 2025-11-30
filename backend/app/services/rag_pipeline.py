"""
RAGRetriever  ─ Oracle emotion_food  ↔  FAISS 인덱스 관리
"""
from __future__ import annotations
import asyncio, os, pickle, threading
from pathlib import Path
from typing import List, Dict, Any

import faiss, numpy as np
from sqlalchemy import select
from backend.app.models.embedding_model import get_embedding_model
from backend.app.db.session import AsyncSessionLocal
from backend.app.models.emotion_food import EmotionFood

# ────────────────────────── 경로 · 모델 ─────────────────────────
DATA_DIR = Path("backend/data")
BIN  = DATA_DIR / "faiss_index.bin"
META = DATA_DIR / "faiss_meta.pkl"
model = get_embedding_model()               # SentenceTransformer

# ────────────────────────── 헬퍼 ────────────────────────────────
def _embed(text: str) -> np.ndarray:        # encode alias
    vec = model.encode(text, normalize_embeddings=True)
    return np.asarray(vec, dtype="float32")

# ────────────────────────── 메인 클래스 ─────────────────────────
class RAGRetriever:
    def __init__(self):
        if BIN.exists():                    # 인덱스·메타가 있으면 바로 로드
            self.index   = faiss.read_index(str(BIN))
            self.entries = pickle.load(open(META, "rb"))["entries"]
            return

        # 인덱스 없으면 DB → FAISS 빌드
        async def _build():
            async with AsyncSessionLocal() as db:
                rows = (await db.execute(select(EmotionFood))).scalars().all()

            if not rows:                    # 빈 코퍼스일 때
                dim = _embed("dummy").shape[0]
                self.index   = faiss.IndexFlatL2(dim)
                self.entries = []
                faiss.write_index(self.index, str(BIN))
                pickle.dump({"entries": []}, open(META, "wb"))
                return

            self.entries = [dict(r.__dict__) for r in rows]
            vecs = [_embed(f"{r.emotion} {r.explanation}") for r in rows]
            arr  = np.vstack(vecs).astype("float32")

            self.index = faiss.IndexFlatL2(arr.shape[1])
            self.index.add(arr)
            faiss.write_index(self.index, str(BIN))
            pickle.dump({"entries": self.entries}, open(META, "wb"))

        # 이벤트 루프 여부에 따라 실행
        try:
            asyncio.get_running_loop()
        except RuntimeError:                # 루프 없음
            asyncio.run(_build())
        else:                               # 루프 이미 실행 중
            threading.Thread(target=lambda: asyncio.run(_build()),
                             daemon=True).start()
            dim = _embed("dummy").shape[0]  # 임시 빈 인덱스
            self.index   = faiss.IndexFlatL2(dim)
            self.entries = []

    # ────────────────────── 퍼블릭 메서드 ──────────────────────
    def retrieve(self, query_vec: np.ndarray, k: int = 20
                 ) -> List[Dict[str, Any]]:
        """query_vec: float32[dim] / 반환: entries 리스트"""
        if self.index.ntotal == 0:
            return []
        _, idx = self.index.search(query_vec.reshape(1, -1), k)
        return [self.entries[i] for i in idx[0] if i < len(self.entries)]


# 싱글턴 인스턴스
retriever = RAGRetriever()

# # 편의 함수 (함수 방식이 필요한 모듈용)
# def retrieve_with_emotion(query: str, k: int = 20):
#     vec = _embed(query)
#     return retriever.retrieve(vec, k=k)