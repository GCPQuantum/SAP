# planning_agent.py
# 1. PlanningAgent - breaks a complex question into smaller research tasks
#    Keep it simple; you can later swap to an LLM-based planner for more nuance.

import re
from typing import List

class PlanningAgent:
    def __init__(self):
        pass

    async def plan(self, query: str, user_context) -> List[str]:
        """
        Naive planner:
         - If query contains 'and' / comma, split into sub-questions
         - Otherwise return the original query
        Replace with LLM breakdown for complex cases.
        """

        # Quick heuristic splitting
        separators = r"\band\b|,|\;|\bor\b"
        parts = [p.strip() for p in re.split(separators, query, flags=re.IGNORECASE) if p.strip()]
        # ensure each part ends with a question-style prompt
        tasks = [part if part.endswith("?") else part for part in parts]
        return tasks
