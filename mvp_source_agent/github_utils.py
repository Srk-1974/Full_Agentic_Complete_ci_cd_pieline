import os
from github import Github
from github import Auth

def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    if not token or token == "ghp_your_github_personal_access_token_here":
        raise ValueError("Valid GITHUB_TOKEN not found in environment variables. Please update your .env file.")
    auth = Auth.Token(token)
    return Github(auth=auth)

def fetch_pull_request_diff(repo_name: str, pr_number: int) -> str:
    """Fetches the diff of a pull request. We get files manually as PyGithub diff handling can be tricky."""
    gh = get_github_client()
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    
    # Simple way to get file changes
    diff_text = f"Pull Request: {pr.title}\nDescription: {pr.body}\n\nChanged Files:\n"
    files = pr.get_files()
    for file in files:
        diff_text += f"---\nFile: {file.filename}\nStatus: {file.status}\nAdditions: {file.additions}, Deletions: {file.deletions}\n"
        if file.patch:
            # The patch contains the actual git diff syntax
            diff_text += f"Patch:\n```diff\n{file.patch}\n```\n\n"
        
    return diff_text

def post_pr_comment(repo_name: str, pr_number: int, comment: str):
    """Posts a comment to a given pull request."""
    gh = get_github_client()
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    pr.create_issue_comment(comment)
