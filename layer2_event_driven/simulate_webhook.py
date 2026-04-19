"""
Full Pipeline Webhook Simulator
================================
Simulates a GitHub push webhook to test the complete 7-agent pipeline:
  Commit → Build → Test → Docker → Registry → K8s Deploy → (Rollback?)
"""
import httpx
import uuid
import sys

SERVER_URL = "http://localhost:8001"
if len(sys.argv) > 1:
    SERVER_URL = sys.argv[1]

def simulate_push():
    """Simulates a GitHub push event webhook."""
    commit_sha = uuid.uuid4().hex[:12]
    
    payload = {
        "commits": [
            {
                "id": commit_sha,
                "message": "feat: add new feature module for AI pipeline",
                "author": {"name": "Developer", "email": "dev@example.com"},
                "added": ["src/feature.py"],
                "modified": ["src/main.py"],
            }
        ],
        "repository": {
            "full_name": "Srk-1974/Agentic_ci_cd",
            "name": "Agentic_ci_cd"
        },
        "pusher": {"name": "Developer"},
        "ref": "refs/heads/main"
    }
    
    print(f"🚀 Triggering FULL PIPELINE simulation...")
    print(f"   Commit SHA: {commit_sha}")
    print(f"   Target: {SERVER_URL}/webhook")
    print(f"")
    print(f"   Expected flow:")
    print(f"   [IN] Commit -> [BUILD] Build -> [TEST] Test -> [DOCKER] Docker -> [REG] Registry -> [K8S] K8s Deploy")
    print(f"   [X] If any stage fails -> [BRAIN] AI Brain Agent diagnoses")
    print(f"   [X] If deploy fails -> [ROLLBACK] Auto-rollback to baseline")
    print(f"")
    
    try:
        response = httpx.post(f"{SERVER_URL}/webhook", json=payload, timeout=10)
        print(f"[OK] Webhook response: {response.json()}")
        print(f"\n[WAIT] Watch the dashboard for live pipeline events!")
    except Exception as e:
        print(f"❌ Failed to send webhook: {e}")
        print(f"   Make sure the server is running at {SERVER_URL}")

if __name__ == "__main__":
    simulate_push()
