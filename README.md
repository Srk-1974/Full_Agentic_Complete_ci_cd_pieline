# 🚀 Full Agentic CI/CD Mission Control

Welcome to the **Full Agentic CI/CD Pipeline**. This is a completely autonomous, event-driven CI/CD platform powered by 7 specialized AI agents. It intercepts code commits, builds, tests, creates Docker images, pushes to a registry, deploys to Kubernetes, and handles completely automated AI-driven rollbacks and diagnoses upon failure.

## 🧠 The 7-Agent Architecture

1. **Source/Commit Agent**: Listens for code pushes and initializes the pipeline.
2. **Build Agent**: Compiles the code and resolves dependencies.
3. **Test Agent**: Runs the testing suites.
4. **Docker Agent**: Packages the built application into a container.
5. **Registry Agent**: Uploads the container to the Docker/GitHub Registry.
6. **K8s Deploy Agent**: Orchestrates a rolling deployment to your Kubernetes cluster. Saves a known-good "Baseline" upon success.
7. **Rollback (Guardian) Agent**: Detects deployment failures and instantly reverts the cluster to the last stable Baseline.
8. **Brain Agent**: Monitors ALL stages. If any stage fails, it uses an LLM (Gemini, OpenAI, or Grok) to read the error logs, diagnose the issue, and provide a root cause analysis!

---

## 🛠 Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Srk-1974/Full_Agentic_Complete_ci_cd_pieline.git
   cd Full_Agentic_Complete_ci_cd_pieline
   ```

2. **Start the Application**:
   Simply run the automated startup script from the root folder:
   ```bash
   5_start_layer3_pipeline.bat
   ```
   This will automatically:
   - Create a Python virtual environment.
   - Install all required dependencies (`fastapi`, `litellm`, etc.).
   - Start the backend server on port `8001`.
   - Open the **React Dashboard** in your default web browser.

---

## ⚙️ How to Use the Application

1. Open your browser to `http://localhost:8001`.
2. Click the **⚙️ Settings** button in the top right corner.
3. Select your preferred LLM Provider (**Google Gemini**, **OpenAI**, or **xAI Grok**).
4. Enter your API Key and click **Save Settings**. 
   *(Note: The Brain Agent uses this key to perform live diagnoses on failed pipelines!)*

---

## 🧪 How to Test the Pipeline

You don't need a live GitHub repository to test the agents. We have included a local webhook simulator.

### Running a Successful Simulation
1. Keep the dashboard open (`http://localhost:8001`).
2. Run the trigger script:
   ```bash
   layer2_event_driven\2_trigger_simulation.bat
   ```
3. Watch the dashboard! You will see the pipeline progress sequentially through every stage until a successful deployment creates a **Shielded Baseline**.

### Testing the AI Diagnosis & Auto-Rollback
The system uses randomized probabilities to simulate the unpredictable nature of deployments (e.g., K8s deployments have a 15% chance of failing). You can intentionally break the pipeline to test the AI.

**Test an AI Brain Diagnosis (e.g., Docker Build Failure):**
1. Open `layer2_event_driven/agents/docker_agent.py`.
2. Change line 35 from `if random.random() > 0.1:` to `if False:`.
3. Run `2_trigger_simulation.bat`.
4. The dashboard will show the Docker stage failing, and the **Brain Agent** will intercept the logs, consult your configured LLM (Gemini/Grok/OpenAI), and display a diagnosis.

**Test the Auto-Rollback Agent (Deploy Failure):**
*(Note: You must have at least one successful deployment first to establish a Baseline.)*
1. Open `layer2_event_driven/agents/k8s_deploy_agent.py`.
2. Change line 47 from `if random.random() > 0.15:` to `if False:`.
3. Run `2_trigger_simulation.bat`.
4. The K8s deployment will fail. You'll see the **Rollback Agent** catch the `DEPLOY_FAILED` event, pull the last known good image from your baseline, and instantly restore production!
