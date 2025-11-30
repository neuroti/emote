from typing import List, Sequence, Dict, Any
from backend.app.agents._base import Agent, Candidate

class RecommendationPipeline:
    def __init__(self, *agents: Agent):
        self.agents: List[Agent] = list(agents)

    async def run(self, *, user_input:str, user_ctx:Dict[str,Any],
                  initial:Sequence[Candidate]) -> Sequence[Candidate]:
        data = list(initial)
        for ag in self.agents:
            data = await ag.run(user_input=user_input,
                                user_ctx=user_ctx,
                                candidates=data)
        return data
