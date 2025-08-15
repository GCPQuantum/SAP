# synthesis_agent.py
# 1. SynthesisAgent - combines cited results into structured insights
#    This implementation is deterministic; replace with LLM summarizer if desired

from typing import List, Dict, Any

class SynthesisAgent:
    def __init__(self):
        pass

    async def synthesize(self, cited_results: List[Dict[str, Any]], user_context):
        """
        Combine citation items into:
          - Short summary
          - Key findings (bulleted)
          - Open questions / confidence notes
        """
        if not cited_results:
            return {
                "summary": "No evidence found for the given query.",
                "findings": [],
                "confidence": "low",
                "raw": cited_results
            }

        # Build a short summary by concatenating the top snippets
        top_snippets = [c["citation"]["excerpt"] for c in cited_results[:5] if c["citation"]["excerpt"]]
        summary = " ".join(top_snippets)[:2000].strip()
        findings = []
        for c in cited_results[:10]:
            t = c["citation"]["title"]
            u = c["citation"]["url"]
            excerpt = c["citation"]["excerpt"]
            findings.append({"title": t, "url": u, "excerpt": excerpt})

        confidence = "medium"  # placeholder; could be derived from source types/dates
        return {
            "summary": summary,
            "findings": findings,
            "confidence": confidence,
            "raw": cited_results
        }
