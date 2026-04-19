"""
Kubernetes Deployment Agent
===========================
Listens for REGISTRY_PUSH_SUCCESS and simulates deploying the image
to a Kubernetes cluster (rolling update, health checks, etc).
On success, saves the new baseline.
On failure, triggers rollback to the baseline.
"""
import asyncio
import os
import sys
import random

# Ensure the agents directory is importable from both run contexts
sys.path.insert(0, os.path.dirname(__file__))

from event_bus import bus
from baseline_store import save_baseline


async def handle_registry_push_success(payload: dict):
    repo_name = payload.get("repo_name")
    pr_number = payload.get("pr_number")
    commit_sha = payload.get("commit_sha", "unknown")
    image_tag = payload.get("image_tag", "unknown:latest")
    registry_url = payload.get("registry_url", "unknown")

    namespace = "production"
    deployment_name = repo_name.split("/")[-1].lower()

    print(f"\n[K8s Agent] [K8S] Deploying {image_tag} to cluster/{namespace}/{deployment_name}")

    await bus.publish("DEPLOY_STARTED", {
        "repo_name": repo_name,
        "pr_number": pr_number,
        "commit_sha": commit_sha,
        "image_tag": image_tag,
        "namespace": namespace,
        "deployment": deployment_name,
        "stage": "Kubernetes Deploy"
    })

    # Simulate rolling update + health check time
    await asyncio.sleep(5)

    # Simulate 85% success rate (K8s deployments can fail due to many reasons)
    if random.random() > 0.15:
        detailed_logs = [
            f"deployment.apps/{deployment_name} image updated to {image_tag}",
            "Waiting for deployment spec update to be observed...",
            "Waiting for deployment 'rolling update' to finish: 0 of 3 updated replicas are available...",
            "New replica set d7b8a9c0 created. Scaling up pods...",
            f"Pod {deployment_name}-d7b8a9c0-x1y2: READY",
            f"Pod {deployment_name}-d7b8a9c0-x1y2: Liveness probe succeeded",
            "Old replica set scaling down...",
            "Deployment completed successfully."
        ]
        
        print(f"[K8s Agent] [OK] Deployment successful! Pods healthy in {namespace}/{deployment_name}")

        # [BASELINE] SAVE BASELINE - this is the new known-good state
        save_baseline(image_tag, repo_name, commit_sha)

        await bus.publish("DEPLOY_SUCCESS", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "commit_sha": commit_sha,
            "image_tag": image_tag,
            "namespace": namespace,
            "deployment": deployment_name,
            "baseline_saved": True,
            "steps": detailed_logs
        })
    else:
        print(f"[K8s Agent] [X] Deployment FAILED! Health check failed for {deployment_name}")
        error_log = (
            f"deployment.apps/{deployment_name} - Rolling update failed\n"
            "Reason: CrashLoopBackOff\n"
            "Container exited with code 137 (OOMKilled)\n"
            "Events:\n"
            "  Warning  Unhealthy  pod/app-7f8d9c-x4k2q  Readiness probe failed: connection refused\n"
            "  Warning  BackOff    pod/app-7f8d9c-x4k2q  Back-off restarting failed container"
        )
        await bus.publish("DEPLOY_FAILED", {
            "repo_name": repo_name,
            "pr_number": pr_number,
            "commit_sha": commit_sha,
            "image_tag": image_tag,
            "error_log": error_log,
            "stage": "Kubernetes Deploy"
        })


def register():
    bus.subscribe("REGISTRY_PUSH_SUCCESS", handle_registry_push_success)
