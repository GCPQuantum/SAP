import os
import asyncio
from dotenv import load_dotenv, find_dotenv
from dataclasses import dataclass

from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, function_tool, RunContextWrapper, ItemHelpers
from openai.types.responses.response_code_interpreter_tool_call import Output
from openai.types.responses import ResponseTextDeltaEvent
from tavily import TavilyClient

_ = load_dotenv(find_dotenv())

gemini_api_key: str | None = os.environ.get("GEMINI_API_KEY")
tavily_api_key = os.environ.get("TAVILY")

print("Gemini API Key Loaded:", bool(gemini_api_key))
print("Tavily API Key Loaded:", bool(tavily_api_key))

# 4. Tavily client
tavily = TavilyClient(api_key=tavily_api_key)

# Tracing disabled
set_tracing_disabled(disabled=True)

# 1. Which LLM Service?
external_client: AsyncOpenAI = AsyncOpenAI(api_key=gemini_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

# 2. Which LLM Model?
llm_model: OpenAIChatCompletionsModel = OpenAIChatCompletionsModel(model="gemini-2.5-flash", openai_client=external_client)

@dataclass
class UserContext:
    username: str

user_context = UserContext(username="latest research")

@function_tool
def search_tavily(local_context: RunContextWrapper[UserContext], query: str) -> str:
    health_keywords = [
        "disease", "symptom", "treatment", "medicine", "drug",
        "diagnosis", "vaccine", "infection", "blood pressure",
        "heart rate", "latest research", "new study", "outbreak"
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



@function_tool()
async def search(local_context: RunContextWrapper[UserContext], query: str) -> str:
    print("SOME DATA", local_context.context.username)
    return "No results found."

def special_prompt(special_context: RunContextWrapper[UserContext], agent: Agent[UserContext]) -> str:
    print("SPECIAL CONTEXT", special_context.context.username, agent.name)
    return "You are a math expert. You are a genius."

math_agent: Agent = Agent(name="Genius", instructions=search_tavily, model=llm_model, tools=[search])

async def call_agent():
    output =  Runner.run_streamed(starting_agent=math_agent, 
    input="general search for well-known mathematicians in the UK.",
     context=user_context
    )
   
    print("=== Run starting ===")
    async for event in output.stream_events():
        # We'll ignore the raw responses event deltas
        if event.type == "raw_response_event":
            continue
        elif event.type == "agent_updated_stream_event":
            print(f"Agent updated: {event.new_agent.name}")
            continue
        elif event.type == "run_item_stream_event":
            if event.item.type == "tool_call_item":
                print("-- Tool was called")
            elif event.item.type == "tool_call_output_item":
                print(f"-- Tool output: {event.item.output}")
            elif event.item.type == "message_output_item":
                print(f"-- Message output:\n {ItemHelpers.text_message_output(event.item)}")
            else:
                pass  # Ignore other event types


    #print(output.final_output)

asyncio.run(call_agent())
print("=== Run complete ===")