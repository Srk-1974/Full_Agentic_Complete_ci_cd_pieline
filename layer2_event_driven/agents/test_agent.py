import asyncio
import random
from event_bus import bus

async def handle_build_success(payload: dict):
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    commit_sha = payload.get("commit_sha")
    
    print(f"\n[Test Agent] [TEST] Running test suite for PR #{pr_number}...")
    
    # Simulate testing time (e.g., running pytest)
    await asyncio.sleep(4) 
    
    # Let's force a 50/50 failure rate so you can see the Brain Agent in action
    if random.random() > 0.5:
        print(f"[Test Agent] [OK] All Tests Passed for {commit_sha}!")
        await bus.publish("TEST_SUCCESS", payload)
    else:
        print(f"[Test Agent] [X] Tests Failed for {commit_sha}!")
        error_log = """
Traceback (most recent call last):
  File "tests/test_math.py", line 42, in test_addition
    assert sum([2, 5]) == 8
AssertionError: Expected 8 but got 7.
        """
        await bus.publish("TEST_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "error_log": error_log,
            "stage": "Test"
        })

def register():
    bus.subscribe("BUILD_SUCCESS", handle_build_success)
