# Agentic CI/CD System - MVP Implementation Design

This document outlines the step-by-step implementation phases for the "Hello World" version of our autonomous CI/CD Agentic system. It specifically details how we will build the Source Agent and seamlessly integrate a model-agnostic LLM reasoning layer.

---

## 1. Core Objectives
1. **Event-Triggered**: Act dynamically on GitHub `push` or `pull_request` events.
2. **Pluggable LLM Brain**: Support any LLM provider (OpenAI, Google Gemini, Grok, SambaNova, open-source Llama, etc.) via a unified interface without rewriting code.
3. **Autonomous Feedback**: Have the "Brain" analyze the diffs and predict test outcomes or suggest fixes directly as a comment on the GitHub PR.

---

## 2. Technology Stack (MVP)
*   **Web Framework**: **FastAPI** (Python 3.10+) for high-performance, asynchronous webhook listening.
*   **VCS Integration**: **PyGithub** to securely interact with the GitHub API (fetching diffs, writing PR comments).
*   **LLM Orchestration**: **LiteLLM** library. This is crucial—it standardizes the API calls so you can switch between `gpt-4o`, `gemini-1.5-pro`, or `grok-1` just by changing the model name string and environment variable.
*   **Local Testing Environment**: **Ngrok** to route public GitHub webhooks to our local development server.

---

## 3. The "Pluggable LLM" Strategy (LiteLLM)
Instead of writing native code for every single provider, we will use a unified approach.

**How it works:**
The system uses `.env` files to store whichever keys you have available:
```env
OPENAI_API_KEY="sk-..."
GEMINI_API_KEY="AIza..."
XAI_API_KEY="xai-..."      # For Grok
SAMBANOVA_API_KEY="..."    # For SambaNova
```

In the code, you simply pass the target model name to the orchestration layer:
```python
# Our code doesn't change, we just pass the desired model!
response = generate_review(model="gpt-4o", prompt=diff_text)
# OR
response = generate_review(model="gemini/gemini-1.5-pro", prompt=diff_text)
# OR
response = generate_review(model="xai/grok-beta", prompt=diff_text)
```

---

## 4. Phase-by-Phase Implementation Steps

### Phase 1: Project Scaffolding
*   Create project directory structure (`source_agent/`).
*   Set up a Python virtual environment (`venv`).
*   Install dependencies (`fastapi`, `uvicorn`, `litellm`, `pygithub`, `python-dotenv`).
*   Create `.env` template file for easy key management.

### Phase 2: Building the Webhook Listener (Source Agent)
*   Initialize the FastAPI application.
*   Create a POST endpoint (`/webhook`) designed to receive GitHub payload schemas.
*   Add payload parsing logic to extract the `repository name`, `pull_request number`, and `commit_sha`.

### Phase 3: GitHub API Integration
*   Implement a `github_utils.py` module.
*   Authenticate using a classic Personal Access Token (PAT).
*   Create functions to **fetch the `diff`** of the changed code.
*   Create functions to **post a comment** back to the PR window.

### Phase 4: Constructing the "Brain" (Reasoning Layer)
*   Implement an `llm_reasoning.py` module.
*   Draft the System Prompt: *"You are an expert DevOps AI Agent. Review the following code diff. Provide a brief summary of the changes and predict any potential issues or test failures."*
*   Integrate LiteLLM to send the prompt + code diff to the selected model.
*   Format the LLM's response into neat Markdown.

### Phase 5: The Event Loop Integration
Wire all the components together:
1. Webhook hits `/webhook`.
2. App extracts PR details.
3. App calls GitHub to get the code diff.
4. App sends diff to LLM Reasoner.
5. App parses LLM reply and posts it back to GitHub as a PR comment.

### Phase 6: Testing & Validation
*   Run the local server via Uvicorn.
*   Use `ngrok` to expose the server.
*   Configure the webhook in a test GitHub repository.
*   Make a test PR and watch the AI agent analyze and comment autonomously!
