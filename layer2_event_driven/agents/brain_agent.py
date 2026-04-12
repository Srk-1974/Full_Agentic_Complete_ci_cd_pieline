import asyncio
from event_bus import bus
from utils.llm_reasoning import diagnose_failure

async def handle_failure_event(payload: dict):
    stage = payload.get("stage", "Unknown")
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    error_log = payload.get("error_log", "No log provided.")
    
    print(f"\n[Brain Agent] 🧠 Analyzing {stage} failure for PR #{pr_number}...")
    
    # Send logs to LLM
    diagnosis = diagnose_failure(stage, error_log)
    
    print(f"[Brain Agent] 🧠 Diagnosis complete. Printing to console (would post to PR #{pr_number} in real life):")
    print("-" * 40)
    print(diagnosis)
    print("-" * 40)
    
def register():
    # Brain listens to ANY failure from the specialized agents
    bus.subscribe("BUILD_FAILED", handle_failure_event)
    bus.subscribe("TEST_FAILED", handle_failure_event)
