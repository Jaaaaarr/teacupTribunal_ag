from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.graph import app as graph_app
from langchain_core.messages import HumanMessage, AIMessage
import json
import asyncio

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Council-Member", "X-Council-Stage", "X-Council-Continue", "x-vercel-ai-data-stream"],
)

@app.post("/chat")
async def chat_endpoint(request: Request):
    data = await request.json()
    messages = data.get("messages", [])
    # Convert frontend messages to LangChain format
    lc_messages = []
    for m in messages:
        if m['role'] == 'user':
            lc_messages.append(HumanMessage(content=m['content']))
        elif m['role'] == 'assistant':
            lc_messages.append(AIMessage(content=m['content']))
            
    # Thread ID for persistence (hardcoded for MVP, should come from headers)
    thread_id = "session_1" 
    config = {"configurable": {"thread_id": thread_id}}
    
    # Thread ID for persistence (hardcoded for MVP, should come from headers)
    thread_id = "session_1" 
    config = {"configurable": {"thread_id": thread_id}}
    
    print(f"--- Processing Request for Thread {thread_id} ---")
    
    # Run the graph
    final_output = await graph_app.ainvoke({
        "messages": lc_messages
    }, config=config)
    
    # Debug logging
    print("Graph Output Keys:", final_output.keys())
    if 'messages' in final_output:
        print(f"Message Count: {len(final_output['messages'])}")
        print(f"Last Message Role: {final_output['messages'][-1].type}")
        print(f"Last Message Content: {final_output['messages'][-1].content[:50]}...")
    
    last_message = final_output['messages'][-1]
    content = last_message.content
    speaker = final_output.get('current_speaker', 'cheshire_cat')
    stage = final_output.get('stage', 'rabbit_hole')
    continue_debate = final_output.get('continue_debate', False)
    
    print(f"Speaker: {speaker}, Stage: {stage}, Continue: {continue_debate}")

    async def stream_generator():
        # Simulate streaming compatible with Vercel AI SDK Data Stream Protocol
        # Format: 0:"text_content"\n
        chunk_size = 10
        for i in range(0, len(content), chunk_size):
            chunk = content[i:i+chunk_size]
            # Escape newlines and quotes for the protocol
            safe_chunk = json.dumps(chunk)
            yield f'0:{safe_chunk}\n'
            await asyncio.sleep(0.02)

    return StreamingResponse(stream_generator(), media_type="text/plain", headers={
        "X-Council-Member": speaker,
        "X-Council-Stage": stage,
        "X-Council-Continue": "true" if continue_debate else "false",
        "x-vercel-ai-data-stream": "v1"
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
