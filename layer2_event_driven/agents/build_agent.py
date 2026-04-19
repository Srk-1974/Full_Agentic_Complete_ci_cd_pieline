import asyncio
import random
from event_bus import bus

async def handle_commit_received(payload: dict):
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    commit_sha = payload.get("commit_sha", "unknown")
    
    print(f"\n[Build Agent] [BUILD] Starting build for PR #{pr_number} (Commit: {commit_sha})")
    
    # Simulate build time (e.g., compiling docker images)
    await asyncio.sleep(3) 
    
    # Simulate a 90% success rate
    if random.random() > 0.1:
        print(f"[Build Agent] [OK] Build Succeeded for {commit_sha}!")
        await bus.publish("BUILD_SUCCESS", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "commit_sha": commit_sha
        })
    else:
        print(f"[Build Agent] [X] Build Failed for {commit_sha}!")
        error_log = "Error: Out of memory during pip install step."
        await bus.publish("BUILD_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "error_log": error_log,
            "stage": "Build"
        })

def register():
    bus.subscribe("COMMIT_RECEIVED", handle_commit_received)
