import requests
import json
import time

url = "http://localhost:8001/webhook"

payload = {
    "action": "opened",
    "pull_request": {
        "number": 42,
        "head": {
            "sha": "abcd1234efgh5678"
        }
    },
    "repository": {
        "full_name": "anti-gravity/test-agent-repo"
    }
}

headers = {"Content-Type": "application/json"}

print(f"🚀 Triggering Simulated GitHub Webhook at {url}...")
try:
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print(f"Server Response HTTP: {response.status_code}")
    print(response.json())
    print("\n✅ Webhook sent! Check your uvicorn terminal to watch the Agents process the pipeline autonomously!")
except requests.exceptions.ConnectionError:
    print("❌ Error: Could not connect to the server.")
    print("Make sure you have started the server in another terminal using:")
    print("uvicorn main:app --reload --port 8001")
