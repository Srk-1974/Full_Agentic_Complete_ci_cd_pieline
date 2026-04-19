"""
Docker Build Agent
==================
Listens for TEST_SUCCESS events and simulates building a Docker image.
On success, publishes DOCKER_BUILD_SUCCESS with the image tag.
On failure, publishes DOCKER_BUILD_FAILED for Brain Agent diagnosis.
"""
import asyncio
import random
from event_bus import bus


async def handle_test_success(payload: dict):
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    commit_sha = payload.get("commit_sha", "unknown")

    image_tag = f"{repo_name.split('/')[-1].lower()}:{commit_sha[:8]}"

    print(f"\n[Docker Agent] [DOCKER] Building Docker image: {image_tag}")

    # Broadcast the "in-progress" status to dashboard
    await bus.publish("DOCKER_BUILD_STARTED", {
        "repo_name": repo_name,
        "pr_number": pr_number,
        "commit_sha": commit_sha,
        "image_tag": image_tag,
        "stage": "Docker Build"
    })

    # Simulate Docker build time (layer caching, multi-stage build, etc.)
    await asyncio.sleep(4)

    # Simulate 90% success rate
    if random.random() > 0.1:
        detailed_logs = [
            "Step 1/10 : FROM python:3.9-slim",
            " ---> 4e0f6b3e2a1b",
            "Step 2/10 : WORKDIR /app",
            " ---> Using cache",
            "Step 3/10 : COPY requirements.txt .",
            "Step 4/10 : RUN pip install --no-cache-dir -r requirements.txt",
            " ---> Collecting fastapi==0.100.0...",
            " ---> Installing collected packages...",
            " ---> Done",
            "Step 5/10 : COPY . .",
            "Step 6/10 : ENV PORT=8001",
            "Step 7/10 : EXPOSE 8001",
            "Step 8/10 : LABEL agent_id=docker_build_agent",
            "Step 9/10 : RUN python -m compileall .",
            "Step 10/10 : CMD ['uvicorn', 'main:app', '--host', '0.0.0.0']",
            "Successfully built d3a4f5e6b7c8",
            f"Successfully tagged {image_tag}"
        ]
        
        print(f"[Docker Agent] [OK] Docker image built successfully: {image_tag}")
        await bus.publish("DOCKER_BUILD_SUCCESS", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "commit_sha": commit_sha,
            "image_tag": image_tag,
            "steps": detailed_logs
        })
    else:
        print(f"[Docker Agent] [X] Docker build failed for {image_tag}!")
        error_log = (
            "Step 5/12: RUN pip install -r requirements.txt\n"
            "ERROR: Could not find a version that satisfies the requirement torch==99.0.0\n"
            "ERROR: No matching distribution found for torch==99.0.0\n"
            "The command '/bin/sh -c pip install -r requirements.txt' returned a non-zero code: 1"
        )
        await bus.publish("DOCKER_BUILD_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "error_log": error_log,
            "stage": "Docker Build"
        })


def register():
    bus.subscribe("TEST_SUCCESS", handle_test_success)
