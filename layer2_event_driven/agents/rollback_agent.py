"""
Rollback Agent
==============
Listens for DEPLOY_FAILED events and automatically rolls back
to the last known-good baseline deployment.
If no baseline exists, publishes ROLLBACK_FAILED.
"""
import asyncio
import os
import sys
import random

# Ensure the agents directory is importable from both run contexts
sys.path.insert(0, os.path.dirname(__file__))

from event_bus import bus
from baseline_store import get_baseline, increment_rollback_count


async def handle_deploy_failed(payload: dict):
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    commit_sha = payload.get("commit_sha", "unknown")
    failed_image = payload.get("image_tag", "unknown")
    error_log = payload.get("error_log", "No error log available")

    print(f"\n[Rollback Agent] [ROLLBACK] Deploy failed! Initiating rollback for {repo_name}...")

    # Get the last known-good baseline
    baseline = get_baseline()

    if baseline.get("image_tag") is None:
        print("[Rollback Agent] [WARN] No baseline found! Cannot rollback - this was the first deployment.")
        await bus.publish("ROLLBACK_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "commit_sha": commit_sha,
            "failed_image": failed_image,
            "reason": "No baseline exists. This was the first deployment attempt.",
            "error_log": error_log,
            "stage": "Rollback"
        })
        return

    baseline_image = baseline["image_tag"]
    baseline_sha = baseline["commit_sha"]
    baseline_time = baseline["deployed_at"]

    print(f"[Rollback Agent] [RESTORE] Rolling back to baseline: {baseline_image} (deployed at {baseline_time})")

    await bus.publish("ROLLBACK_STARTED", {
        "repo_name": repo_name,
        "pr_number": pr_number,
        "failed_image": failed_image,
        "failed_sha": commit_sha,
        "baseline_image": baseline_image,
        "baseline_sha": baseline_sha,
        "baseline_deployed_at": baseline_time,
        "stage": "Rollback"
    })

    # Simulate rollback deployment time
    await asyncio.sleep(3)

    # Rollbacks to known-good images should almost always succeed (98%)
    if random.random() > 0.02:
        increment_rollback_count()
        print(f"[Rollback Agent] [OK] Successfully rolled back to baseline: {baseline_image}")
        await bus.publish("ROLLBACK_SUCCESS", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "failed_image": failed_image,
            "failed_sha": commit_sha,
            "restored_image": baseline_image,
            "restored_sha": baseline_sha,
            "rollback_count": baseline["rollback_count"] + 1
        })
    else:
        print(f"[Rollback Agent] [X] CRITICAL: Rollback also failed!")
        await bus.publish("ROLLBACK_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "failed_image": failed_image,
            "baseline_image": baseline_image,
            "reason": "Rollback deployment failed. Manual intervention required.",
            "stage": "Rollback"
        })


def register():
    bus.subscribe("DEPLOY_FAILED", handle_deploy_failed)
