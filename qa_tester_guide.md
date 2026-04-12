# QA Tester Guide: Agentic CI/CD 

This document is designed for QA and Testing personnel. You do not need to configure servers or webhooks. This guide assumes the development team has already deployed the AI Agent and configured it to monitor a specific GitHub repository.

---

## 🎯 Test Objective
The goal is to verify that the Agentic CI/CD "Brain" correctly triggers when a developer makes a Pull Request, accurately analyzes the code changes, and provides a meaningful summary and bug prediction as a PR comment.

---

## 🛠️ Step-by-Step Execution

### Test Case 1: Basic Pull Request Analysis
**Objective:** Ensure the AI agent triggers and comments on a standard PR.

1. **Log in to GitHub.**
2. Navigate to the assigned test repository (provided by your dev team).
3. Switch off the `main` branch and create a new branch (e.g., `qa-test-1`).
4. Modify an existing file or create a simple file. 
    * *Example:* Add a python function `def sum(a,b): return a - b` (intentionally buggy).
5. Commit the changes to your branch.
6. Open a new **Pull Request (PR)** targeting the `main` branch.
7. **Expected Result:** Within 15-30 seconds of opening the PR, an automated comment should appear in the "Conversation" tab. The comment should summarize the changes and (ideally) point out the logical flaw (e.g., subtracting instead of adding).

### Test Case 2: Code Syntax Error Detection
**Objective:** Verify the AI can detect compilation/syntax issues.

1. On a new branch, add a file with a deliberate syntax error (e.g., missing a parenthesis, forgetting a semicolon).
2. Open a Pull Request.
3. **Expected Result:** The AI comment should flag the syntax error in its response.

### Test Case 3: Empty or Trivial Pull Request
**Objective:** Verify how the AI handles PRs with almost zero changes (e.g., only fixing a typo in a comment).

1. On a new branch, only change a single letter in a documentation file (markdown) or a code comment.
2. Open a Pull Request.
3. **Expected Result:** The AI should correctly state that the change is trivial and predict no issues.

### Test Case 4: Pluggable AI Model Verification (If Applicable)
**Objective:** If the devs ask you to test different AI brains (e.g., switching from OpenAI to Gemini).

1. Before opening your PR, ask the dev team to switch the AI model on the backend.
2. Open your Pull Request.
3. **Expected Result:** The bot should still comment successfully, though the "tone" or formatting of the comment might slightly change based on the underlying AI provider.

---

## 🐛 Bug Reporting Format
If the AI agent fails to comment, or comments with wildly inaccurate information (hallucinations), please file a bug report with your development team using the following template:

**Bug Title:** [Short description of the problem]

**Steps to Reproduce:**
1. Link to the Pull Request.
2. What time did you open the PR?
3. What changes were made?

**Expected Behavior:** (e.g., AI should have commented within 30 seconds)
**Actual Behavior:** (e.g., No comment appeared after 5 minutes / AI suggested deleting everything)

**Notes for Developers:** (Mention if you tested Test Case 1, 2, or 3)
