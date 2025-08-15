# Deep Research Agentic System

## Overview
This repository contains a small multi-agent research orchestration system:
- `deep_research_system.py` — main orchestrator (lead research agent).
- `research_agents.py` — SearchAgent, ReflectionAgent, CitationsAgent, plus a function-tool wrapper.
- `planning_agent.py` — breaks user questions into tasks.
- `synthesis_agent.py` — combines findings into structured insights.
- `report_writer.py` — generates a professional research report.
- `requirement_agent.py` — collects / normalizes user requirements.
- `user_context.py` — simple context dataclass.

By default the script runs a sample query. Edit the `if __name__ == "__main__":` block to change.

## Example research questions
- `latest research on protein intake for diabetes management`
- `efficacy of intermittent fasting for type 2 diabetes`
- `state-of-the-art on transformer interpretability 2024`

## What each agent does
- **RequirementGatheringAgent** — collects and sanitizes user intent.
- **PlanningAgent** — decomposes the question into tasks.
- **SearchAgent** — calls Tavily and returns normalized hits.
- **ReflectionAgent** — filters and deduplicates results.
- **CitationsAgent** — attaches and normalizes citation metadata.
- **SynthesisAgent** — produces summaries and key findings.
- **ReportWriter** — renders a polished research report.

## Notes & Extensions
- Replace the simple planners/synthesis with LLM-powered components for better quality.
- Add concurrency to search multiple tasks in parallel.
- Export reports to Markdown/PDF and include full citation formatting.
