# requirement_agent.py
# 1. RequirementGatheringAgent - collects and normalizes the user's request
#    (here kept simple and synchronous-friendly; extend to LLM-driven clarifying Qs)

class RequirementGatheringAgent:
    def __init__(self):
        pass

    async def get_requirements(self, user_context):
        """
        In a production system this could:
          - Ask clarifying questions (via LLM)
          - Validate & normalize scope (dates, geography, depth)
        For this example we prompt the caller or return a default.
        """
        # If caller already provided a query in context, use it
        if getattr(user_context, "current_query", None):
            return user_context.current_query

        # Fallback: ask user on CLI (simple)
        print("Enter a research question (or hit enter for sample): ", end="")
        q = input().strip()
        return q or "latest research on protein intake for diabetes management"
