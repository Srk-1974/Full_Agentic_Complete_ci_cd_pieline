"""
Registry Push Agent
===================
Listens for DOCKER_BUILD_SUCCESS and simulates pushing the image
to a container registry (Docker Hub, GCR, ECR, etc).
"""
import asyncio
import random
from event_bus import bus


async def handle_docker_build_success(payload: dict):
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    commit_sha = payload.get("commit_sha", "unknown")
    image_tag = payload.get("image_tag", "unknown:latest")

    registry_url = f"ghcr.io/{repo_name.lower()}"
    full_image = f"{registry_url}:{commit_sha[:8]}"

    print(f"\n[Registry Agent] [REGISTRY] Pushing image to registry: {full_image}")

    await bus.publish("REGISTRY_PUSH_STARTED", {
        "repo_name": repo_name,
        "pr_number": pr_number,
        "commit_sha": commit_sha,
        "image_tag": image_tag,
        "registry_url": full_image,
        "stage": "Registry Push"
    })

    # Simulate push time (uploading layers)
    await asyncio.sleep(3)

    # Simulate 95% success rate
    if random.random() > 0.05:
        detailed_logs = [
            f"The push refers to repository [{registry_url}]",
            "202c2e9b0e1a: Preparing",
            "5f70bf18a086: Preparing",
            "c53240e90c12: Pushing [=================>]  12.4MB/12.4MB",
            "202c2e9b0e1a: Pushed",
            "5f70bf18a086: Layer already exists",
            "c53240e90c12: Pushed",
            f"{commit_sha[:8]}: digest: sha256:7f8e9d0c1b2a3d4e5f6g7h8i9j0k1l2m size: 1572",
            "Signing manifest with cosign...",
            "Image verification enabled: SUCCESS"
        ]
        
        print(f"[Registry Agent] [OK] Image pushed successfully: {full_image}")
        await bus.publish("REGISTRY_PUSH_SUCCESS", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "commit_sha": commit_sha,
            "registry_url": full_image,
            "steps": detailed_logs
        })
    else:
        print(f"[Registry Agent] [X] Failed to push image: {full_image}")
        error_log = (
            "denied: requested access to the resource is denied\n"
            "unauthorized: authentication required\n"
            "Error: failed to push image ghcr.io/...: 403 Forbidden"
        )
        await bus.publish("REGISTRY_PUSH_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "error_log": error_log,
            "stage": "Registry Push"
        })


def register():
    bus.subscribe("DOCKER_BUILD_SUCCESS", handle_docker_build_success)
