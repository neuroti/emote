import logging
from typing import Sequence, Dict, Any
from backend.app.agents._base import Agent

class LocationAgent(Agent):
    name = "location"

    async def run(self, *, user_input:str,
                  user_ctx:Dict[str,Any], candidates:Sequence[Dict]):

        max_m = user_ctx.get("max_distance_m", 3000)
        return [c for c in candidates if int(c["distance"]) <= max_m]
