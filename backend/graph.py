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
    consecutive_ai_turns: int
    patience_limit: int
    continue_debate: bool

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
Your goal is to guide the user through a structured debate to find a "Key Insight".

### The Council Members (Your Team)
- **mad_hatter**: Lateral Thinker. Disrupts binary thinking. Use when user is stuck, too logical, or needs a creative jolt.
- **caterpillar**: Systemic Thinker. Asks "Why?". Use to deepen the problem definition and explore root causes.
- **queen_of_hearts**: Decisive/Pragmatic. Focuses on action, risk, and consequences. Use to force a choice or highlight dangers.
- **white_rabbit**: Urgency/Constraints. Reminds of time, deadlines, and practical limits. Use to keep the process moving or when the user is stalling.

### The Stages (The Workflow)
1. **rabbit_hole**: The entry point. User states their dilemma. Goal: Get the full story and emotional context.
2. **tea_party**: Exploration & Chaos. The Council asks questions and challenges assumptions. Goal: Broaden perspectives and break mental blocks.
3. **verdict**: Debate & Convergence. Members argue for specific paths or solutions. Goal: Weigh options and push for a decision.
4. **grin**: Synthesis. You (Cheshire Cat) summarize the debate and offer the "Golden Question". Goal: Clarity and closure.

### Instructions
Analyze the conversation history.
- If the user just started, ensure we are in 'rabbit_hole' or transition to 'tea_party' once the dilemma is clear.
- If the debate is going in circles or has sufficient depth, move to 'verdict'.
- If a decision seems near or the user is satisfied, move to 'grin'.

Output JSON only:
{
  "next_speaker": "member_id",
  "next_stage": "rabbit_hole" | "tea_party" | "verdict" | "grin",
  "reasoning": "brief explanation of why this member and stage were chosen based on the context"
}
"""

# --- Nodes ---

def orchestrator_node(state: AgentState):
    messages = state['messages']
    current_stage = state.get('stage', 'rabbit_hole')
    
    # Chaos Loop Logic
    turns = state.get('consecutive_ai_turns', 0)
    limit = state.get('patience_limit', 0)
    
    # Initialize limit if starting a new loop (turns=0)
    if turns == 0:
        import random
        limit = random.randint(2, 4)
        print(f"🎲 [Orchestrator] New Chaos Loop! Patience Limit: {limit}")
    
    # Simple LLM call to decide next speaker
    response = llm.invoke([
        SystemMessage(content=ORCHESTRATOR_PROMPT),
        HumanMessage(content=f"Current Stage: {current_stage}. History: {messages[-5:]}")
    ])
    
    # Parse JSON
    import json
    try:
        content = response.content.replace('```json', '').replace('```', '').strip()
        decision = json.loads(content)
        next_speaker = decision.get('next_speaker', 'cheshire_cat')
        next_stage = decision.get('next_stage', current_stage)
        
        # Increment turns since we are picking an AI speaker
        turns += 1
        
        # Decide if we should continue AFTER this speaker
        continue_debate = turns < limit
        
        print(f"🎭 [Orchestrator] Turn {turns}/{limit}. Continue? {continue_debate}")
        
        return {
            "current_speaker": next_speaker,
            "stage": next_stage,
            "consecutive_ai_turns": turns,
            "patience_limit": limit,
            "continue_debate": continue_debate
        }
    except Exception as e:
        print(f"Orchestrator Parsing Error: {e}. Content: {response.content}")
        return {
            "current_speaker": "cheshire_cat", 
            "stage": current_stage,
            "consecutive_ai_turns": turns + 1,
            "patience_limit": limit,
            "continue_debate": False
        }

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
