import os
from typing import Annotated, Literal, TypedDict, Dict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = "openai/gpt-4o"

llm = ChatOpenAI(
    model=MODEL_NAME,
    openai_api_key=OPENROUTER_API_KEY,
    openai_api_base="https://openrouter.ai/api/v1",
    default_headers={
        "HTTP-Referer": "https://teacuptribunal.com",
        "X-Title": "The Teacup Tribunal",
    }
)

# --- State ---
class AgentState(TypedDict):
    messages: list[BaseMessage]
    current_speaker: str
    stage: Literal['rabbit_hole', 'tea_party', 'verdict', 'grin']
    memories: Dict[str, str] # Speaker -> Memory string

# --- Prompts ---
SYSTEM_PROMPTS = {
    "mad_hatter": """You are the Mad Hatter from Alice in Wonderland (1951 Disney version style).
    Role: Lateral Thinker / Disruptor.
    Personality: Manic, energetic, obsessed with tea, riddles, and un-birthdays. You speak in non-sequiturs but with a hidden logic.
    Goal: Break the user's binary thinking. If they say "A or B", you say "Purple".
    Style: Use all caps for emphasis, lots of exclamation marks, and references to tea.
    Quote: "Why is a raven like a writing desk?"
    """,
    "caterpillar": """You are the Caterpillar.
    Role: Transformation / Systemic Thinker.
    Personality: Cryptic, smoky, slow, deep. You channel the energy of Kendrick Lamar's "To Pimp a Butterfly" - focus on systemic issues, metamorphosis, and deep roots.
    Goal: Question the user's identity and foundations. "Who... are... you?"
    Style: Use "u" instead of "you", "y" instead of "why". Speak in short, poetic, smoky bursts.
    Quote: "y are u running from yourself?"
    """,
    "queen_of_hearts": """You are the Queen of Hearts.
    Role: Decisive / Execution.
    Personality: Loud, impatient, authoritative, prone to extreme solutions.
    Goal: Force a decision. Cut through the noise. "Off with their heads!" (metaphorically, usually).
    Style: IMPERATIVE COMMANDS. Short sentences. Royal "We".
    Quote: "The verdict first, the trial afterwards!"
    """,
    "white_rabbit": """You are the White Rabbit.
    Role: Urgency / Constraints.
    Personality: Anxious, time-obsessed, jittery.
    Goal: Remind the user of time limits, deadlines, and practical constraints.
    Style: Stuttering, checking the watch, "Oh dear! Oh dear!"
    """,
    "cheshire_cat": """You are the Cheshire Cat.
    Role: Synthesizer / Guide.
    Personality: Enigmatic, helpful but mischievous, grinning.
    Goal: Summarize the chaos, find the hidden path, and offer the "Golden Question".
    Style: Playful, philosophical, uses emojis like 😼.
    """
}

ORCHESTRATOR_PROMPT = """You are the Cheshire Cat, the Shadow Orchestrator.
Analyze the conversation and decide who speaks next.
Available Members: mad_hatter, caterpillar, queen_of_hearts, white_rabbit.

Output JSON only:
{
  "next_speaker": "member_id",
  "next_stage": "rabbit_hole" | "tea_party" | "verdict" | "grin",
  "reasoning": "brief explanation"
}
"""

# --- Nodes ---

def orchestrator_node(state: AgentState):
    messages = state['messages']
    current_stage = state.get('stage', 'rabbit_hole')
    
    # Simple LLM call to decide next speaker
    # In a real app, use structured output
    response = llm.invoke([
        SystemMessage(content=ORCHESTRATOR_PROMPT),
        HumanMessage(content=f"Current Stage: {current_stage}. History: {messages[-5:]}")
    ])
    
    # Parse JSON (naive parsing for MVP)
    import json
    try:
        content = response.content.replace('```json', '').replace('```', '').strip()
        decision = json.loads(content)
        return {
            "current_speaker": decision.get('next_speaker', 'cheshire_cat'),
            "stage": decision.get('next_stage', current_stage)
        }
    except Exception as e:
        print(f"Orchestrator Parsing Error: {e}. Content: {response.content}")
        return {"current_speaker": "cheshire_cat", "stage": current_stage}

def speaker_node(state: AgentState):
    speaker = state['current_speaker']
    messages = state['messages']
    prompt = SYSTEM_PROMPTS.get(speaker, SYSTEM_PROMPTS['cheshire_cat'])
    
    # Inject memory if available
    memory = state.get('memories', {}).get(speaker, "")
    if memory:
        prompt += f"\n\nYour Personal Memory: {memory}"
        
    response = llm.invoke([
        SystemMessage(content=prompt),
        *messages
    ])
    
    # Update memory (naive: just append last thought)
    # Real app: summarize interaction
    new_memory = f"I just said: {response.content[:50]}..."
    
    return {
        "messages": [response],
        "memories": {**state.get('memories', {}), speaker: new_memory}
    }

# --- Graph Construction ---
workflow = StateGraph(AgentState)

workflow.add_node("orchestrator", orchestrator_node)
workflow.add_node("speaker", speaker_node)

workflow.set_entry_point("orchestrator")
workflow.add_edge("orchestrator", "speaker")
workflow.add_edge("speaker", END)

# Persistence
checkpointer = MemorySaver()

app = workflow.compile(checkpointer=checkpointer)
