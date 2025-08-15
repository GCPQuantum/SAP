import os
import re
import asyncio
from dotenv import load_dotenv, find_dotenv
from dataclasses import dataclass

from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, function_tool, RunContextWrapper, ItemHelpers
from openai.types.responses.response_code_interpreter_tool_call import Output
from openai.types.responses import ResponseTextDeltaEvent
from tavily import TavilyClient

# Load environment variables
_ = load_dotenv(find_dotenv())

gemini_api_key = os.environ.get("GEMINI_API_KEY")
tavily_api_key = os.environ.get("TAVILY")

print("Gemini API Key Loaded:", bool(gemini_api_key))
print("Tavily API Key Loaded:", bool(tavily_api_key))

# Disable tracing
set_tracing_disabled(disabled=True)

# 1. LLM Service
external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# 2. LLM Model
llm_model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=external_client
)

# 3. User context
@dataclass
class UserContext:
    username: str
    current_query: str = ""  # will be set dynamically at runtime

user_context = UserContext(username="abdullah")

# 4. Tavily client
tavily = TavilyClient(api_key=tavily_api_key)

# 5. Tavily-powered search tool
@function_tool
def search_tool(local_context: RunContextWrapper[UserContext], query: str) -> str:
    health_keywords = [
        "disease", "symptom", "treatment", "medicine", "drug",
        "diagnosis", "vaccine", "infection", "blood pressure",
        "heart rate", "latest research", "new study", "outbreak",
        "nutrition", "diet", "vitamin", "protein", "carbohydrate", "fat"
    ]

    if not any(re.search(rf"\b{k}\b", query.lower()) for k in health_keywords):
        return "No search performed – topic not detected as health-related."

    print("\033[93mSearching Tavily for up-to-date medical info...\033[0m")
    results = tavily.search(query, max_results=3)

    if not results or 'results' not in results:
        return "No relevant information found."

    lines = [
        f"{item['title']}: {item['content']} (Source: {item['url']})"
        for item in results['results']
    ]

    return "Here are the latest results from Tavily:\n" + "\n".join(lines)

# 6. Special prompt with query injection
def special_prompt(special_context: RunContextWrapper[UserContext], agent: Agent[UserContext]) -> str:
    user_query = getattr(special_context.context, "current_query", "")
    print("SPECIAL CONTEXT", special_context.usage, agent.name)

    return f"""You are a health & food nutrition expert.

User's query: {user_query}

Your role:
1) Explain specific macronutrients (e.g., carbohydrates, proteins, fats).
2) Discuss their impact on certain health conditions (e.g., weight loss, heart disease, diabetes).
3) Suggest optimal ratios or intake levels for different populations.
4) Share new scientific findings on their metabolism or function.

If needed, use the search tool to find the latest, evidence-based medical and nutritional information.
"""

# 7. Agent with Tavily search tool
nutrition_agent = Agent(
    name="TavilyHealthAgent",
    instructions=special_prompt,
    model=llm_model,
    tools=[search_tool]
)

# 8. Run the agent
async def call_agent():
    query = "latest research on protein intake for diabetes management"

    # Store query inside user_context for prompt access
    user_context.current_query = query

    output =  Runner.run_streamed(
        starting_agent=nutrition_agent,
        input=query,
        context=user_context
    )

    print("=== Run starting ===")
    async for event in output.stream_events():
        if event.type == "raw_response_event":
            continue
        elif event.type == "agent_updated_stream_event":
            print(f"Agent updated: {event.new_agent.name}")
        elif event.type == "run_item_stream_event":
            if event.item.type == "tool_call_item":
                print("-- Tool was called")
            elif event.item.type == "tool_call_output_item":
                print(f"-- Tool output: {event.item.output}")
            elif event.item.type == "message_output_item":
                print(f"-- Message output:\n {ItemHelpers.text_message_output(event.item)}")

asyncio.run(call_agent())
print("=== Run complete ===")
