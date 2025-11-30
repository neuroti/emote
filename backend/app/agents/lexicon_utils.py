# backend/app/agents/lexicon_utils.py
from __future__ import annotations

import json, re
from pathlib import Path
from typing import Dict, List, Pattern

# ────────────────────────────── 내부 헬퍼 ──────────────────────────────
def _compile(token: str) -> Pattern:
    """단어 경계(\b)까지 포함한 정규식 패턴 컴파일"""
    return re.compile(rf"\b{re.escape(token)}")

def _resolve_kw_path(base: Path) -> Path:
    """
    1) base 가 폴더Path라면 <base>/agent_keywords.json 를 찾고
    2) base 가 파일Path(…/agent_keywords.json)라면 그대로 사용
    3) 둘 다 못 찾으면 프로젝트 루트의 data/agent_keywords.json 로 Fallback
    """
    # case 1 ─ 폴더만 넘어온 경우
    if base.is_dir():
        cand = base / "agent_keywords.json"
        if cand.exists():
            return cand
    # case 2 ─ 파일 경로가 넘겨진 경우
    elif base.name == "agent_keywords.json" and base.exists():
        return base

    # case 3 ─ 최종 Fallback
    root   = Path(__file__).resolve().parents[2]        # emotion_food_recommender/
    fallback = root / "data" / "agent_keywords.json"
    if fallback.exists():
        return fallback

    raise FileNotFoundError(
        f"agent_keywords.json 찾을 수 없음\n"
        f"확인 경로 1) {cand if base.is_dir() else base}\n"
        f"확인 경로 2) {fallback}"
    )

# ────────────────────────────── 공개 함수 ──────────────────────────────
def load_emotion_patterns(base: Path) -> Dict[str, List[Pattern]]:
    """
    base:  폴더(`…/data/`) 또는 파일(`…/data/agent_keywords.json`) 중 아무거나 OK
    반환:  {label: [re.Pattern, …]} 딕셔너리
    """
    kw_path = _resolve_kw_path(base)

    # JSON 읽기
    with kw_path.open(encoding="utf-8") as f:
        raw = json.load(f).get("emotion", {})

    patterns: Dict[str, List[Pattern]] = {}

    if isinstance(raw, list):                      # ⒜ 레거시 리스트
        for token in raw:
            patterns.setdefault(token, []).append(_compile(token))
    else:                                          # ⒝ 일반화(라벨→동의어)
        for label, tokens in raw.items():
            for token in tokens:
                patterns.setdefault(label, []).append(_compile(token))

    return patterns