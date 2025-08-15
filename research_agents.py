# research_agents.py
# 1. SearchAgent - wraps Tavily and returns structured results (async-friendly)
# 2. ReflectionAgent - filters, dedups and ranks results
# 3. CitationsAgent - normalizes citation metadata
# 4. Exposes function_tool wrappers so the 'agents' framework can call them if desired

import asyncio
from tavily import TavilyClient
from typing import List, Dict, Any
from agents import function_tool, RunContextWrapper  # optional integration

class SearchAgent:
    def __init__(self, api_key: str):
        # Use Tavily client; keep synchronous client but call via to_thread
        self.client = TavilyClient(api_key=api_key)

    async def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Perform a Tavily search and return a list of normalized hit dicts:
            { title, snippet, url, published, source_type }
        """
        # Run blocking network call in a thread to avoid blocking the event loop
        loop = asyncio.get_running_loop()
        try:
            raw = await loop.run_in_executor(None, lambda: self.client.search(query, max_results=max_results))
        except Exception as exc:
            print(f"[SearchAgent] Tavily search failed for {query!r}: {exc}")
            return []

        hits = []
        results = raw.get("results") if isinstance(raw, dict) else None
        if not results:
            return hits

        for item in results:
            # defensively extract fields
            title = item.get("title") or item.get("headline") or "Untitled"
            content = item.get("content") or item.get("snippet") or ""
            url = item.get("url") or item.get("link") or ""
            published = item.get("published") or item.get("date") or None
            source_type = item.get("source_type") or item.get("domain") or None
            hits.append({
                "title": title,
                "snippet": content,
                "url": url,
                "published": published,
                "source_type": source_type
            })
        return hits

class ReflectionAgent:
    def __init__(self):
        pass

    async def reflect(self, all_search_results):
        """
        Simple reflection:
          - Flatten results
          - Deduplicate by URL
          - Keep top N per task
        """
        deduped_by_url = {}
        for entry in all_search_results:
            task = entry.get("task")
            for hit in entry.get("search_results", []):
                url = hit.get("url") or hit.get("title")
                if url in deduped_by_url:
                    # simple merge: append task reference
                    deduped_by_url[url]["tasks"].add(task)
                else:
                    deduped_by_url[url] = {**hit, "tasks": {task}}

        # convert back to list with tasks as list
        refined = []
        for url, payload in deduped_by_url.items():
            p = payload.copy()
            p["tasks"] = list(p.pop("tasks"))
            refined.append(p)

        # naive ranking: prefer those with 'published' or longer snippets
        refined.sort(key=lambda x: (bool(x.get("published")), len(x.get("snippet") or "")), reverse=True)
        return refined

class CitationsAgent:
    def __init__(self):
        pass

    async def add_citations(self, refined_results):
        """
        Attach normalized citation metadata for each item
        """
        out = []
        for item in refined_results:
            citation = {
                "title": item.get("title"),
                "url": item.get("url"),
                "source": item.get("source_type") or "Unknown",
                "published": item.get("published"),
                "excerpt": item.get("snippet")[:500] if item.get("snippet") else ""
            }
            out.append({"citation": citation, "raw": item})
        return out

# Optional: function_tool wrappers for the 'agents' framework if you want to register
# them as callable tools in the same style as your original script.

@function_tool
def search_tool(local_context: RunContextWrapper, query: str) -> str:
    """
    Synchronous wrapper used by the Agent framework; retains the same signature
    as your earlier search tool. This will run the SearchAgent synchronously.
    """
    # pick up Tavily API key from env
    import os, asyncio
    from .research_agents import SearchAgent as SA  # relative import when loaded as a module
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "No Tavily API key configured."

    agent = SA(api_key=api_key)
    loop = asyncio.new_event_loop()
    try:
        results = loop.run_until_complete(agent.search(query, max_results=3))
    finally:
        loop.close()

    if not results:
        return "No results found."

    lines = []
    for r in results:
        lines.append(f"{r.get('title')}: {r.get('snippet')[:200]} (Source: {r.get('url')})")
    return "Search results:\n" + "\n".join(lines)
