# Testing Guide: Agentic CI/CD MVP

This document outlines the exact steps needed to test the "Source Agent" and "Brain Agent" locally, validating that the setup works End-to-End before deploying to production Kubernetes.

---

## Prerequisites
Before you begin testing, ensure you have the following:
1. **API Keys**: Make sure your `.env` file is populated with your GitHub PAT (`GITHUB_TOKEN`) and at least one LLM key (e.g., `GEMINI_API_KEY`, `OPENAI_API_KEY`, `SAMBANOVA_API_KEY`).
2. **Ngrok Installed**: Ngrok is required to expose your local FastAPI server to the internet so GitHub can send webhooks to it. You can download it from [ngrok.com](https://ngrok.com/).
3. **A Test GitHub Repository**: A repository where you have `Admin` privileges to configure webhooks.

---

## Step 1: Start the Local FastAPI Server
Open a terminal in your project directory, activate your virtual environment, and run the server using Uvicorn:

```bash
cd e:\Anti_gravity\Test_ci_cd_atonomus\mvp_source_agent
.\venv\Scripts\activate
uvicorn main:app --reload --port 8000
```
*Your application is now listening locally on `http://127.0.0.1:8000`.*

---

## Step 2: Expose the Server using Ngrok
GitHub cannot communicate with `127.0.0.1`. We need a public URL. Open a **new** terminal window and run:

```bash
ngrok http 8000
```
*This will output a `Forwarding` address that looks something like `https://abc1-23-45-67.ngrok-free.app`.*

---

## Step 3: Configure the GitHub Webhook
1. Go to your test repository on GitHub.
2. Navigate to **Settings** > **Webhooks** > **Add webhook**.
3. **Payload URL**: Enter the Ngrok forwarding address you got from Step 2, appended with our endpoint path:
   `https://abc1-23-45-67.ngrok-free.app/webhook`
4. **Content type**: Select `application/json`.
5. **Which events would you like to trigger this webhook?**: 
   - Select **Let me select individual events.**
   - Uncheck `Pushes`.
   - Check `Pull requests`.
6. Click **Add webhook**.

*Note: GitHub will send a test ping immediately. If it turns green (HTTP 200), your connection is successful!*

---

## Step 4: Execute the End-to-End Test
Now we simulate a developer pushing code.

1. In your test repository, create a new branch (e.g., `feature/test-break`).
2. Deliberately introduce a change. For example, add a function with a typo, or add a poorly written loop to a file.
3. Commit the change and push the branch to GitHub.
4. Open a **Pull Request (PR)** against the `main` branch.

---

## Step 5: Verify the AI Agent's Response
1. **Check the Local Logs**: Look at the terminal running `uvicorn`. You should see the incoming POST request from GitHub. You should also see logs indicating that the code diff was fetched and the LLM was invoked.
2. **Check the GitHub Pull Request**: Navigate to the "Conversation" tab of the Pull Request you just opened. 
3. **The AI Comment**: Within 10-30 seconds, you should see a new comment created by the agent, summarizing your changes, identifying the logical flaw, and suggesting if the testing phase would pass or fail.

If you see the AI comment on the PR window, **Phase 1 of the architecture is successful!**
