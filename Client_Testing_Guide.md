# Agentic CI/CD Pipeline - Client Testing Guide

Welcome to the Agentic CI/CD demonstration. This platform automates the software lifecycle using Event-Driven AI Agents that can analyze, build, and debug Pull Requests in real-time.

This guide will walk you through safely testing the architecture.

## Phase 1: Open Mission Control
The visual dashboard streams the internal conversations of the backend AI agents in real-time.
1. Open your web browser and navigate to the live deployment: **[https://agentic-ci-cd.onrender.com/](https://agentic-ci-cd.onrender.com/)**
2. Keep this window visible on your screen. When the system is idle, it will display *"Waiting for GitHub events..."*.

---

## Phase 2: Trigger the Autonomous Pipeline

You have two ways to trigger the backend system to wake up and process data.

### Option A: The Authentic Developer Test (Real-World)
If the developers have granted you access to the GitHub repository, you can trigger the pipeline exactly how a software engineer would.
1. Go to the active repository: `https://github.com/Srk-1974/Agentic_ci_cd`
2. Open a safe file, such as the `README.md`.
3. Click the **pencil icon** to edit the file, and add a test sentence (e.g., *"Testing the Agentic Pipeline."*)
4. Click the green **Commit changes** button.
5. **Immediately look at your Mission Control Dashboard window!**
6. You will watch the GitHub Webhook strike the server, which wakes up the Build Agent, the QA Test Agent, and the AI Brain to analyze your new code autonomously.

### Option B: The Instant API Simulation (No GitHub Required)
If you do not have GitHub repository access, you can trigger the pipeline's Webhook API directly from your own computer.
1. Open your **Command Prompt** (on Windows) or **Terminal** (on Mac).
2. Copy the following automated command, paste it into the terminal, and press **Enter**:

```bash
curl -X POST "https://agentic-ci-cd.onrender.com/webhook" -H "Content-Type: application/json" -d "{\"action\": \"opened\", \"pull_request\": {\"number\": 99, \"head\": {\"sha\": \"demo-test-sha-1234\"}}, \"repository\": {\"full_name\": \"Client/Demo-Repo\"}}"
```

3. Look at your Mission Control Dashboard. The AI Agents will instantly begin processing your injected Pull Request.

---

## Phase 3: What to Watch For on the Dashboard
As the pipeline runs, observe the sequential asynchronous events:
* **COMMIT_RECEIVED** 🔵 : The webhook was successfully intercepted by the Source Agent.
* **BUILD_SUCCESS** 🟢 : The Build Agent compiled the code and handed it off for QA.
* **TEST_FAIL** 🔴 : The Test Agent located a severe logical bug/exception in the codebase.
* **ERROR_DIAGNOSIS** 🧠 : The core LLM AI (Grok) interprets the raw failure data, diagnoses the root cause, and streams a human-readable fix to the UI.

---

## Phase 4: Testing With Your Own Private Repository (Multi-Tenant)

This CI/CD platform operates as a multi-tenant, "open mailbox" architecture. **The Dashboard does not select a GitHub link; it acts as a passive receiver system completely in reverse.** 

If you want to test the Agentic Pipeline against your own private organization's repositories, no code changes are required!

### How to test your own code:
1. Go to your personal/private GitHub Repository.
2. Navigate to **Settings -> Webhooks** and click **Add Webhook**.
3. Paste the pipeline's listening URL: `https://agentic-ci-cd.onrender.com/webhook`
4. Set Content type to `application/json` and save.
5. When you edit or push code to your private repository, your GitHub securely fires the payload into the pipeline. Look at the Mission Control Dashboard: The AI Agents will dynamically parse the payload, extract *your* repository name, and evaluate the specific pull request instantly!

*System Architecture: React UI (Vite) / Python FastAPI / LiteLLM Orchestration / Event-Driven Asyncio PubSub Middleware*
