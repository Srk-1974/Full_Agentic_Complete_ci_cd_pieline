import os
from fastapi import FastAPI, Request, BackgroundTasks
from dotenv import load_dotenv

# Load env variables heavily used by the rest of the application
load_dotenv()

from github_utils import fetch_pull_request_diff, post_pr_comment
from llm_reasoning import analyze_code_diff

app = FastAPI(title="Agentic CI/CD Source Agent MVP", description="Listens for Github Webhooks and triggers LLM Code Analysis")

def process_pull_request(repo_name: str, pr_number: int):
    """Background task to fully process the PR: fetch diff, analyze, and comment.
    We run this in the background so the webhook responds to GitHub quickly to prevent timeouts.
    """
    print(f"Processing PR #{pr_number} for repo {repo_name}...")
    
    try:
        # 1. Fetch Diff
        print("Fetching PR Diff from GitHub...")
        diff_text = fetch_pull_request_diff(repo_name, pr_number)
        
        # 2. Analyze with Agentic Brain (LLM)
        print("Sending to Reasoning Brain...")
        analysis_comment = analyze_code_diff(diff_text)
        
        # 3. Post back to GitHub
        print("Posting comment to GitHub...")
        post_pr_comment(repo_name, pr_number, analysis_comment)
        
        print("Successfully processed PR!")
    except Exception as e:
        print(f"Failed to process PR: {str(e)}")


@app.post("/webhook")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    """Listens for GitHub Webhook events. This URL should be placed in GitHub Repo -> Webhooks"""
    
    # Parse payload
    payload = await request.json()
    
    # We only care about pull_request events for this MVP
    # Specifically when they are opened or synchronized (meaning new code was pushed to an open PR)
    if "pull_request" in payload:
        action = payload.get("action")
        if action in ["opened", "synchronize"]:
            repo_name = payload["repository"]["full_name"]
            pr_number = payload["pull_request"]["number"]
            
            print(f"Received PR Event: {repo_name}#{pr_number} action={action}")
            
            # Send to background task so we don't block the GitHub webhook response
            background_tasks.add_task(process_pull_request, repo_name, pr_number)
            
            return {"status": "accepted", "message": f"Processing PR #{pr_number}"}
        else:
            return {"status": "ignored", "message": f"Ignored pull_request action: {action}"}
            
    return {"status": "ignored", "message": "Not a pull request event"}

@app.get("/")
def health_check():
    return {
        "status": "healthy", 
        "service": "Agentic CI/CD Webhook Agent",
        "documentation": "Ready to receive GitHub Webhooks at /webhook via POST"
    }

if __name__ == "__main__":
    import uvicorn
    # Make sure to run this via 'uvicorn main:app --reload' in dev
    uvicorn.run(app, host="0.0.0.0", port=8000)
