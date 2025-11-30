from abc import ABC, abstractmethod
from typing import Sequence, Dict, Any

Candidate = Dict[str, Any]

class Agent(ABC):
    """모든 Agent가 따르는 최소 인터페이스"""
    name: str = "base"

    @abstractmethod
    async def run(self, *,
                  user_input: str,
                  user_ctx: Dict[str, Any],
                  candidates: Sequence[Candidate]) -> Sequence[Candidate]:
        ...
