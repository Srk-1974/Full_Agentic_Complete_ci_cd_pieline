import asyncio
from fastapi import FastAPI, Request
from pydantic import BaseModel
from dotenv import load_dotenv, set_key

import os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load env variables
load_dotenv()

from event_bus import bus
from agents import build_agent, test_agent, brain_agent
from agents import docker_agent, registry_agent, k8s_deploy_agent, rollback_agent
from agents.baseline_store import get_baseline

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Event-Driven Agentic CI/CD - Full Pipeline")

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

@app.get("/api/baseline")
async def api_get_baseline():
    """Returns the current known-good baseline deployment info."""
    baseline = get_baseline()
    return {"status": "ok", "baseline": baseline}

@app.get("/api/pipeline-stages")
async def api_pipeline_stages():
    """Returns the pipeline stage definitions for the dashboard."""
    return {
        "stages": [
            {"id": "commit", "name": "Git Push", "icon": "📥", "events": ["COMMIT_RECEIVED"]},
            {"id": "build", "name": "Build", "icon": "🏗️", "events": ["BUILD_SUCCESS", "BUILD_FAILED"]},
            {"id": "test", "name": "Test", "icon": "🧪", "events": ["TEST_SUCCESS", "TEST_FAILED"]},
            {"id": "docker", "name": "Docker", "icon": "🐳", "events": ["DOCKER_BUILD_STARTED", "DOCKER_BUILD_SUCCESS", "DOCKER_BUILD_FAILED"]},
            {"id": "registry", "name": "Registry", "icon": "📤", "events": ["REGISTRY_PUSH_STARTED", "REGISTRY_PUSH_SUCCESS", "REGISTRY_PUSH_FAILED"]},
            {"id": "deploy", "name": "K8s Deploy", "icon": "☸️", "events": ["DEPLOY_STARTED", "DEPLOY_SUCCESS", "DEPLOY_FAILED"]},
            {"id": "rollback", "name": "Rollback", "icon": "🔄", "events": ["ROLLBACK_STARTED", "ROLLBACK_SUCCESS", "ROLLBACK_FAILED"]},
        ]
    }

class SettingsUpdate(BaseModel):
    provider: str
    api_key: str

@app.post("/api/settings")
async def update_settings(settings: SettingsUpdate):
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    
    if settings.provider == "gemini":
        os.environ["GEMINI_API_KEY"] = settings.api_key
        os.environ["DEFAULT_MODEL"] = "gemini/gemini-1.5-flash-latest"
        set_key(env_path, "GEMINI_API_KEY", settings.api_key)
        set_key(env_path, "DEFAULT_MODEL", "gemini/gemini-1.5-flash-latest")
    elif settings.provider == "openai":
        os.environ["OPENAI_API_KEY"] = settings.api_key
        os.environ["DEFAULT_MODEL"] = "openai/gpt-3.5-turbo"
        set_key(env_path, "OPENAI_API_KEY", settings.api_key)
        set_key(env_path, "DEFAULT_MODEL", "openai/gpt-3.5-turbo")
    elif settings.provider == "grok":
        os.environ["XAI_API_KEY"] = settings.api_key
        os.environ["DEFAULT_MODEL"] = "xai/grok-2-latest"
        set_key(env_path, "XAI_API_KEY", settings.api_key)
        set_key(env_path, "DEFAULT_MODEL", "xai/grok-2-latest")
        
    return {"status": "success", "message": f"Updated {settings.provider} API Key. Brain Agent will now use this."}

@app.on_event("startup")
async def startup_event():
    # Register ALL agents to the event bus
    # --- Existing agents ---
    build_agent.register()
    test_agent.register()
    brain_agent.register()
    # --- New Layer 3 agents ---
    docker_agent.register()
    registry_agent.register()
    k8s_deploy_agent.register()
    rollback_agent.register()
    
    # Start the event bus listening loop in the background
    asyncio.create_task(bus.start_listening())
    print("[Server] [OK] Started Event Bus Listener with Full Pipeline (7 agents)")
    print("[Server] Pipeline: Commit -> Build -> Test -> Docker -> Registry -> K8s Deploy -> (Rollback if needed)")



@app.post("/webhook")
async def github_webhook(request: Request):
    payload = await request.json()
    
    if "pull_request" in payload:
        action = payload.get("action")
        if action in ["opened", "synchronize"]:
            repo_name = payload["repository"]["full_name"]
            pr_number = payload["pull_request"]["number"]
            commit_sha = payload["pull_request"]["head"]["sha"]
            await bus.publish("COMMIT_RECEIVED", {
                "repo_name": repo_name,
                "pr_number": pr_number,
                "commit_sha": commit_sha
            })
            return {"status": "event_published", "event": "COMMIT_RECEIVED (PR)"}
            
    # Handle direct pushes to the repository (like editing README in GitHub UI directly)
    if "commits" in payload and len(payload["commits"]) > 0:
        repo_name = payload.get("repository", {}).get("full_name", "Unknown-Repo")
        commit_sha = payload["commits"][-1].get("id", "Manual-Commit")
        
        await bus.publish("COMMIT_RECEIVED", {
            "repo_name": repo_name,
            "pr_number": "Direct Push (No PR)",
            "commit_sha": commit_sha[:8]
        })
        return {"status": "event_published", "event": "COMMIT_RECEIVED (PUSH)"}

    return {"status": "ignored"}


# Mount the compiled React Dashboard on the root path ALWAYS AT THE BOTTOM
dist_path = os.path.join(os.path.dirname(__file__), "..", "dashboard", "dist")
app.mount("/", StaticFiles(directory=dist_path, html=True), name="dashboard")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
