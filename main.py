import asyncio
import json
from typing import Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from sse_starlette.sse import EventSourceResponse

from agent.graph import create_agent

app = FastAPI(title="LangGraph Gemini API", version="0.1.0")

# Initialize agent
agent = create_agent()


class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    thread_id: str


@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "LangGraph Gemini API is running"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Create config with thread ID
        config = {"configurable": {"thread_id": request.thread_id}}

        # Create initial state
        initial_state = {
            "messages": [HumanMessage(content=request.message)]
        }

        # Invoke agent
        result = await asyncio.to_thread(
            agent.invoke,
            initial_state,
            config
        )

        # Get last message (AI response)
        last_message = result["messages"][-1]

        return ChatResponse(
            response=last_message.content,
            thread_id=request.thread_id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    async def event_generator():
        try:
            # Create config with thread ID
            config = {"configurable": {"thread_id": request.thread_id}}

            # Create initial state
            initial_state = {
                "messages": [HumanMessage(content=request.message)]
            }

            # Stream agent responses
            async for event in agent.astream(initial_state, config):
                if "messages" in event:
                    # Get the last message from the event
                    messages = event["messages"]
                    if messages:
                        last_message = messages[-1]
                        if hasattr(last_message, 'content'):
                            yield {
                                "event": "message",
                                "data": json.dumps({
                                    "content": last_message.content,
                                    "thread_id": request.thread_id
                                })
                            }

            # Send completion event
            yield {
                "event": "completed",
                "data": json.dumps({"status": "completed"})
            }

        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)})
            }

    return EventSourceResponse(event_generator())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
