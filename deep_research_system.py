# deep_research_system.py
# 1. Main orchestrator for the Deep Research Agentic System (nutrition-focused)
#    - Loads env, validates keys (fail-fast)
#    - Creates a nutrition-focused UserContext
#    - Initializes modular agents and runs an end-to-end research pipeline

import os
import asyncio
from dotenv import load_dotenv, find_dotenv
from typing import Optional

# 1. Load environment variables (fail fast if missing)
_ = load_dotenv(find_dotenv())

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
TAVILY_API_KEY = os.environ.get("TAVILY")

if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY in environment. Set it in your .env file.")
if not TAVILY_API_KEY:
    raise RuntimeError("Missing TAVILY_API_KEY in environment. Set it in your .env file.")

print("Gemini API Key Loaded:", bool(GEMINI_API_KEY))
print("Tavily API Key Loaded:", bool(TAVILY_API_KEY))

# 2. Local imports (these modules should exist in the same project)
from user_context import UserContext
from requirement_agent import RequirementGatheringAgent
from planning_agent import PlanningAgent
from research_agents import SearchAgent, ReflectionAgent, CitationsAgent
from synthesis_agent import SynthesisAgent
from report_writer import ReportWriter


# 3. Orchestration function
async def run_research(query: Optional[str] = None) -> str:
    """
    Run the full research pipeline:
      - Build nutrition-focused context
      - Gather/normalize requirements
      - Plan tasks
      - Run Search -> Reflection -> Citations
      - Synthesize and write final report
    Returns the final report text.
    """
    print("\n=== Starting Deep Research Run (Nutrition Context) ===")

    # 3.1 Instantiate a nutrition-focused context (example values; replace as needed)
    user_ctx = UserContext(
        user_id="user_001",
        session_id="sess_20250815_001",
        age=48,
        sex="male",
        weight_kg=86.0,
        height_cm=175.0,
        activity_level="moderate",
        dietary_preferences=["mixed", "low_sodium"],
        allergies=[],  # use [] to indicate none
        intolerances=["lactose"],
        medical_conditions=["type 2 diabetes"],
        medications=["metformin"],
        target_goal="improve glycemic control",
        target_timeline_weeks=12,
        preferred_citation_style="APA",
        response_format="report",
        metadata={"preferred_units": "metric"}
    )

    # 3.2 Diagnostic prints (keeps with your short, purposeful prints)
    print("Nutrition Context Summary:")
    print(" ", user_ctx.summary())
    print("  BMI:", user_ctx.bmi())
    print("  Prompt snippet:\n", user_ctx.to_prompt(max_chars=400))
    print("  Response format:", user_ctx.response_format, "| Citation style:", user_ctx.preferred_citation_style)

    # 3.3 Instantiate agents
    req_agent = RequirementGatheringAgent()
    planning_agent = PlanningAgent()
    search_agent = SearchAgent(api_key=TAVILY_API_KEY)
    reflection_agent = ReflectionAgent()
    citations_agent = CitationsAgent()
    synthesis_agent = SynthesisAgent()
    writer = ReportWriter()

    # 3.4 Gather explicit requirements if not provided
    if query is None:
        query = await req_agent.get_requirements(user_ctx)
    user_ctx.current_query = query  # ensure compatibility with modules expecting this field
    print(f"\nRequirement gathered: {query!r}")

    # 3.5 Planning: break the query into smaller tasks
    print("\n--- Planning phase ---")
    tasks = await planning_agent.plan(query, user_ctx)
    print(f"Planning produced {len(tasks)} task(s): {tasks}")

    # 3.6 Lead research orchestration: search each task (sequentially)
    #     (Note: can be parallelized with asyncio.gather if desired)
    print("\n--- Orchestrating specialist agents ---")
    all_search_results = []
    for i, task in enumerate(tasks, start=1):
        print(f"\n[Task {i}/{len(tasks)}] Searching for: {task!r}")
        results = await search_agent.search(task)
        print(f"[Task {i}] Search returned {len(results)} hits.")
        all_search_results.append({"task": task, "search_results": results})

    # 3.7 Reflection: deduplicate and refine
    print("\n--- Reflection phase ---")
    refined = await reflection_agent.reflect(all_search_results)
    print(f"Reflection produced {len(refined)} refined item(s).")

    # 3.8 Citations: attach normalized citation metadata
    print("\n--- Citations phase ---")
    cited = await citations_agent.add_citations(refined)
    print(f"Citations attached to {len(cited)} item(s).")

    # 3.9 Synthesis: combine into structured insights
    print("\n--- Synthesis phase ---")
    synthesized = await synthesis_agent.synthesize(cited, user_ctx)
    print("Synthesis completed. Summary length:", len(synthesized.get("summary", "")))

    # 3.10 Report writing: create professional report string
    print("\n--- Report Writer ---")
    report = await writer.write(synthesized, user_ctx)
    print("\n=== Final Professional Research Report (truncated preview) ===\n")
    print(report[:2000])  # show a preview to avoid huge console dumps

    return report


# 4. CLI entrypoint for easy local testing
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run deep research system (nutrition-focused).")
    parser.add_argument("--query", "-q", help="Top-level research query. If omitted, RequirementGatheringAgent will prompt.", default=None)
    args = parser.parse_args()

    # run the pipeline
    final_report = asyncio.run(run_research(args.query))
    # Optionally save to disk (uncomment if you want)
    # with open("research_report.txt", "w", encoding="utf-8") as fh:
    #     fh.write(final_report)
    print("\n=== Run complete ===")
