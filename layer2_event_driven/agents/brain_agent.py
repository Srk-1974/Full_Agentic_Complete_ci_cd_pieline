"""
Brain Agent (AI Diagnosis)
==========================
The "Brain" of the pipeline. Listens to ALL failure events from
every stage and uses the LLM to diagnose root causes and suggest fixes.
Now covers: Build, Test, Docker, Registry, Deploy, and Rollback failures.
"""
import asyncio
from event_bus import bus
from utils.llm_reasoning import diagnose_failure

async def handle_failure_event(payload: dict):
    stage = payload.get("stage", "Unknown")
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    error_log = payload.get("error_log", "No log provided.")
    
    print(f"\n[Brain Agent] [BRAIN] Analyzing {stage} failure for PR #{pr_number}...")
    
    # Send logs to LLM
    diagnosis = diagnose_failure(stage, error_log)
    
    print(f"[Brain Agent] [BRAIN] Diagnosis complete for {stage} failure:")
    print("-" * 40)
    print(diagnosis)
    print("-" * 40)
    
    # Publish the diagnosis back to the event bus so the dashboard can display it
    await bus.publish("BRAIN_DIAGNOSIS", {
        "repo_name": repo_name,
        "pr_number": pr_number,
        "stage": stage,
        "feedback": diagnosis
    })
    
def register():
    # Brain listens to ALL failure events across the full pipeline
    bus.subscribe("BUILD_FAILED", handle_failure_event)
    bus.subscribe("TEST_FAILED", handle_failure_event)
    bus.subscribe("DOCKER_BUILD_FAILED", handle_failure_event)
    bus.subscribe("REGISTRY_PUSH_FAILED", handle_failure_event)
    bus.subscribe("DEPLOY_FAILED", handle_failure_event)
    bus.subscribe("ROLLBACK_FAILED", handle_failure_event)
