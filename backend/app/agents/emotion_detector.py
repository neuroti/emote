from __future__ import annotations

import re
import time
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Pattern, Tuple
import redis, os, re

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# ─────────────────────────── rule lexicon ────────────────────────────
from .lexicon_utils import load_emotion_patterns

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RULE_PATTERNS: Dict[str, List[Pattern]] = load_emotion_patterns(DATA_DIR / "agent_keywords.json")

# ─────────────────────────── 부정어 / 기타 패턴 ──────────────────────
NEG_RE = re.compile(r"(안|못|싫|전혀)\s*[가-힣]*({kw})")
QUESTION_RE = re.compile(r"[?]|주세요$")

# ─────────────────────────── BERT 설정 ───────────────────────────────
BERT_MODEL_NAME = "beomi/KcELECTRA-base"
BERT_THRESH = 0.45        # 확률 45% 미만 → neutral 취급
NEUTRAL_LABELS = {"neutral", "none"}

@lru_cache(maxsize=1)
def _load_bert():
    """Lazy‑load HuggingFace model & tokenizer once."""
    tokenizer = AutoTokenizer.from_pretrained(BERT_MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(BERT_MODEL_NAME)
    model.eval()
    return tokenizer, model

# ─────────────────────────── Helper ──────────────────────────────────
def _normalize(txt: str) -> str:
    return re.sub(r"[^\w가-힣]", "", txt.lower())

DUP_WINDOW = 30  # sec

def _dup_guard(session, label: str) -> bool:
    """True ▶︎ duplicate (skip) | False ▶︎ accept"""
    if not session:
        return False
    last, ts = session.get("last_emo"), session.get("last_emo_ts", 0)
    if label == last and (time.time() - ts) < DUP_WINDOW:
        return True
    session["last_emo"] = label
    session["last_emo_ts"] = time.time()
    return False

# ─────────────────────────── Rule Matching ──────────────────────────

def _rule_emotion(text: str) -> str | None:
    norm = _normalize(text)
    for label, patt_list in RULE_PATTERNS.items():
        if any(p.search(norm) for p in patt_list):
            # 부정어 검사
            if not any(re.compile(p.pattern.replace("\\b", "")).sub("", norm) for p in patt_list):
                # 제대로 매칭된 후 부정어 포함 여부 확인
                # 간단: "안 피곤" 형태는 NEG_RE 가 잡아냄
                for p in patt_list:
                    if p.search(norm):
                        if NEG_RE.pattern.format(kw=p.pattern.strip("\\b").strip("(").strip(")")) and re.search(
                                NEG_RE.pattern.format(kw=p.pattern.strip("\\b").strip("(").strip(")")), norm):
                            return None
                return label
    return None

# ─────────────────────────── BERT Inference ─────────────────────────

IDX2NAME = [
    "neutral",  # 0
    "tired",    # 1
    "sad",      # 2
    "joy",      # 3
    "angry",    # 4
    "stress"    # 5
]


def _bert_emotion(text: str) -> Tuple[str, float]:
    tokenizer, model = _load_bert()
    encoded = tokenizer(text, return_tensors="pt", truncation=True)
    encoded = {k: v.long() for k, v in encoded.items()}  # dtype 보정
    if encoded["input_ids"].shape[1] == 0:
        return "neutral", 0.0

    with torch.no_grad():
        logits = model(**encoded).logits  # (1, num_labels)

    probs = torch.softmax(logits, dim=-1).squeeze()
    prob_val, idx = torch.max(probs, dim=-1)  # idx: tensor(int)

    # ───── label 결정 ─────
    try:
        label = IDX2NAME[idx]  # 우선 사용자 테이블
    except IndexError:
        label = model.config.id2label.get(idx.item(), "neutral").lower()

    return label, float(prob_val)

# ─────────────────────────── Public API ─────────────────────────────
rds = redis.Redis.from_url(os.getenv("REDIS_URL","redis://localhost:6379/0"))

def detect_primary_emotion(sentence:str, session=None):
    # ① 규칙
    for tag, words in rds.hgetall("taste_kw").items():
        for w in words.decode().split():
            if re.search(w, sentence):
                return tag
