import asyncio
from fastapi import FastAPI, Request
from dotenv import load_dotenv

import os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load env variables
load_dotenv()

from event_bus import bus
from agents import build_agent, test_agent, brain_agent

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Event-Driven Agentic CI/CD Layer 2")

# Allow the React frontend on ANY port to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/stream")
async def event_stream():
    """Streams live events to the React Dashboard."""
    return StreamingResponse(bus.event_generator(), media_type="text/event-stream")

@app.on_event("startup")
async def startup_event():
    # Register all agents to the event bus
    build_agent.register()
    test_agent.register()
    brain_agent.register()
    
    # Start the event bus listening loop in the background
    asyncio.create_task(bus.start_listening())
    print("[Server] Started Event Bus Listener")



@app.post("/webhook")
async def github_webhook(request: Request):
    payload = await request.json()
    
    if "pull_request" in payload:
        action = payload.get("action")
        if action in ["opened", "synchronize"]:
            repo_name = payload["repository"]["full_name"]
            pr_number = payload["pull_request"]["number"]
            # To get SHA, we look at the pull request head
            commit_sha = payload["pull_request"]["head"]["sha"]
            
            # The Source Agent acts here by throwing the event on the Bus
            print(f"\n[Source Agent] 📥 Webhook received! Publishing COMMIT_RECEIVED event...")
            await bus.publish("COMMIT_RECEIVED", {
                "repo_name": repo_name,
                "pr_number": pr_number,
                "commit_sha": commit_sha
            })
            
            return {"status": "event_published", "event": "COMMIT_RECEIVED"}
            
    return {"status": "ignored"}

@app.get("/")
def root_endpoint():
    return {
        "status": "online",
        "message": "🧠 Agentic CI/CD Pipeline is Live!",
        "instructions": "This is a backend server. To trigger the pipeline, double-click the 2_trigger_simulation.bat file!"
    }

# Mount the compiled React Dashboard on the root path ALWAYS AT THE BOTTOM
dist_path = os.path.join(os.path.dirname(__file__), "..", "dashboard", "dist")
app.mount("/", StaticFiles(directory=dist_path, html=True), name="dashboard")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
