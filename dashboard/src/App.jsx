import React, { useState, useEffect, useRef } from 'react';
import './index.css';

// Pipeline stage definitions
const PIPELINE_STAGES = [
  { id: 'commit', name: 'Git Push', icon: '📥', color: '#38bdf8' },
  { id: 'build', name: 'Build', icon: '🏗️', color: '#f59e0b' },
  { id: 'test', name: 'Test', icon: '🧪', color: '#8b5cf6' },
  { id: 'docker', name: 'Docker', icon: '🐳', color: '#06b6d4' },
  { id: 'registry', name: 'Registry', icon: '📤', color: '#f97316' },
  { id: 'deploy', name: 'K8s Deploy', icon: '☸️', color: '#10b981' },
];

// Map events to their pipeline stage
const EVENT_STAGE_MAP = {
  'COMMIT_RECEIVED': 'commit',
  'BUILD_SUCCESS': 'build', 'BUILD_FAILED': 'build',
  'TEST_SUCCESS': 'test', 'TEST_FAILED': 'test',
  'DOCKER_BUILD_STARTED': 'docker', 'DOCKER_BUILD_SUCCESS': 'docker', 'DOCKER_BUILD_FAILED': 'docker',
  'REGISTRY_PUSH_STARTED': 'registry', 'REGISTRY_PUSH_SUCCESS': 'registry', 'REGISTRY_PUSH_FAILED': 'registry',
  'DEPLOY_STARTED': 'deploy', 'DEPLOY_SUCCESS': 'deploy', 'DEPLOY_FAILED': 'deploy',
};

// ── Log Console Component ──
const LogConsole = ({ logs, title }) => {
  if (!logs || logs.length === 0) return null;
  return (
    <div className="log-console">
      <div className="log-console-header">
        <span className="terminal-dot red"></span>
        <span className="terminal-dot yellow"></span>
        <span className="terminal-dot green"></span>
        <span className="console-title">{title || 'Technical Logs'}</span>
      </div>
      <div className="log-console-body">
        {logs.map((log, i) => (
          <div key={i} className="log-line">
            <span className="log-prompt">$</span> {log}
          </div>
        ))}
      </div>
    </div>
  );
};

// ── Help Modal Component ──
const HelpModal = ({ onClose }) => {
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="help-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>🚀 CI/CD Agentic Guide</h2>
          <button className="close-button" onClick={onClose}>&times;</button>
        </div>
        <div className="modal-body">
          <section>
            <h3>1️⃣ Initial Setup</h3>
            <p>Ensure your <code>.env</code> file in <code>/layer2_event_driven</code> has a valid <strong>LLM API key</strong> (Gemini, OpenAI, or SambaNova). This allows the Brain Agent to diagnose failures.</p>
          </section>
          <section>
            <h3>2️⃣ The "7-Agent" Pipeline</h3>
            <p>Once triggered, your code follows this autonomous chain:</p>
            <ul>
              <li><strong>Commit:</strong> Source Agent picks up the change.</li>
              <li><strong>Build/Test:</strong> Verifies logic and dependencies.</li>
              <li><strong>Docker/Registry:</strong> Packages and uploads your app as a container.</li>
              <li><strong>K8s Deploy:</strong> Deploys to production.</li>
              <li><strong>Rollback:</strong> If deployment fails, the Guardian agent reverts to the baseline.</li>
            </ul>
          </section>
          <section>
            <h3>3️⃣ Live GitHub Integration</h3>
            <p>To use real webhooks:</p>
            <ol>
              <li>Run <code>ngrok http 8001</code> to get a public URL.</li>
              <li>Add a webhook in your GitHub Repo: <code>https://[your-url].ngrok-free.app/webhook</code>.</li>
              <li>Select <code>application/json</code> and <code>Push</code> events.</li>
            </ol>
          </section>
          <section>
            <h3>4️⃣ Local Simulation (Internal Test)</h3>
            <p>Just run <code>2_trigger_simulation.bat</code> to see the agents process a fake commit through the entire pipeline.</p>
          </section>
          <section className="use-case-section">
            <h3>💡 Example Use Case: The "Mid-Night Crash"</h3>
            <div className="use-case-box">
              <p><strong>Scenario:</strong> You push code that passes local tests but crashes after 10 seconds in production due to a memory leak.</p>
              <ul>
                <li><strong>The Failure:</strong> Kubernetes starts deploying, but pods begin to <code>CrashLoopBackOff</code>.</li>
                <li><strong>The Rollback:</strong> The <strong>Guardian Agent</strong> detects the failure and instantly reverts the cluster to the last stable <strong>Baseline</strong>. Production is restored in seconds!</li>
                <li><strong>The Fix:</strong> The <strong>Brain Agent</strong> reads the crash logs and posts a diagnosis: <em>"Check your memory allocation; the app is hitting OOM limits."</em></li>
              </ul>
            </div>
          </section>
          <div className="modal-footer">
            <button className="got-it-btn" onClick={onClose}>Understood, Mission Control!</button>
          </div>
        </div>
      </div>
    </div>
  );
};

// ── Settings Modal Component ──
const SettingsModal = ({ onClose }) => {
  const [provider, setProvider] = useState('gemini');
  const [apiKey, setApiKey] = useState('');
  const [status, setStatus] = useState('');

  const handleSave = async () => {
    setStatus('Saving...');
    try {
      const res = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider, api_key: apiKey }),
      });
      const data = await res.json();
      setStatus(data.message || 'Saved successfully!');
      setTimeout(onClose, 2000);
    } catch (err) {
      setStatus('Failed to save settings.');
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="help-modal settings-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>⚙️ AI Brain Settings</h2>
          <button className="close-button" onClick={onClose}>&times;</button>
        </div>
        <div className="modal-body">
          <p style={{marginBottom: '16px'}}>Configure the LLM Provider used by the Brain Agent to diagnose failures. This instantly updates the running pipeline!</p>
          <div className="settings-form">
            <label>Provider:</label>
            <select value={provider} onChange={e => setProvider(e.target.value)}>
              <option value="gemini">Google Gemini</option>
              <option value="openai">OpenAI</option>
              <option value="grok">xAI (Grok)</option>
            </select>
            <label>API Key:</label>
            <input 
              type="password" 
              placeholder={`Enter your ${provider} API Key...`} 
              value={apiKey} 
              onChange={e => setApiKey(e.target.value)} 
            />
          </div>
          {status && <div className="settings-status">{status}</div>}
          <div className="modal-footer" style={{marginTop: '24px'}}>
            <button className="got-it-btn" onClick={handleSave}>Save Settings</button>
          </div>
        </div>
      </div>
    </div>
  );
};

// ── Pipeline Progress Bar ──
const PipelineProgress = ({ activeStages }) => {
  return (
    <div className="pipeline-progress">
      {PIPELINE_STAGES.map((stage, idx) => {
        const status = activeStages[stage.id] || 'idle';
        return (
          <React.Fragment key={stage.id}>
            <div className={`pipeline-node ${status}`} style={{ '--stage-color': stage.color }}>
              <div className="pipeline-node-icon">{stage.icon}</div>
              <div className="pipeline-node-label">{stage.name}</div>
              {status === 'running' && <div className="pipeline-spinner" />}
              {status === 'success' && <div className="pipeline-check">✓</div>}
              {status === 'failed' && <div className="pipeline-x">✕</div>}
            </div>
            {idx < PIPELINE_STAGES.length - 1 && (
              <div className={`pipeline-connector ${status === 'success' ? 'active' : ''}`} />
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};

// ── Baseline Banner ──
const BaselineBanner = ({ baseline }) => {
  if (!baseline || !baseline.image_tag) {
    return (
      <div className="baseline-banner no-baseline">
        <span className="baseline-icon">⚠️</span>
        <span>No baseline established yet. First successful deployment will set the baseline.</span>
      </div>
    );
  }
  return (
    <div className="baseline-banner has-baseline">
      <span className="baseline-icon">🛡️</span>
      <div className="baseline-info">
        <span className="baseline-label">Active Baseline</span>
        <span className="baseline-tag">{baseline.image_tag}</span>
        <span className="baseline-meta">
          SHA: {baseline.commit_sha?.slice(0, 8)} · Deployed: {new Date(baseline.deployed_at).toLocaleString()} · Deploys: {baseline.deploy_count} · Rollbacks: {baseline.rollback_count}
        </span>
      </div>
    </div>
  );
};

// ── Event Card ──
const EventCard = ({ event }) => {
  const isSuccess = event.type.includes('SUCCESS');
  const isFail = event.type.includes('FAIL') || event.type.includes('ERROR');
  const isBrain = event.type === 'BRAIN_DIAGNOSIS' || event.type === 'BRAIN_RESOLVED';
  const isRollback = event.type.includes('ROLLBACK');
  const isStarted = event.type.includes('STARTED');
  const isDeploy = event.type.includes('DEPLOY');
  const isDocker = event.type.includes('DOCKER');
  const isRegistry = event.type.includes('REGISTRY');

  let typeClass = '';
  if (isSuccess) typeClass = 'success';
  if (isFail) typeClass = 'fail';
  if (isBrain) typeClass = 'brain';
  if (isRollback && isSuccess) typeClass = 'rollback-success';
  if (isRollback && isFail) typeClass = 'rollback-fail';
  if (isStarted) typeClass = 'in-progress';

  // Get the appropriate icon
  let icon = '📋';
  if (event.type === 'COMMIT_RECEIVED') icon = '📥';
  if (event.type.startsWith('BUILD')) icon = '🏗️';
  if (event.type.startsWith('TEST')) icon = '🧪';
  if (isDocker) icon = '🐳';
  if (isRegistry) icon = '📤';
  if (isDeploy && !isRollback) icon = '☸️';
  if (isRollback) icon = '🔄';
  if (isBrain) icon = '🧠';
  if (isSuccess) icon = '✅';
  if (isFail && !isRollback) icon = '❌';

  // Format payload gracefully
  let payloadContent;
  if (event.payload && event.payload.feedback) {
    payloadContent = (
      <div className="brain-feedback">
        <h4>🧠 AI Brain Diagnosis — {event.payload.stage || 'Pipeline'} Failure</h4>
        <p>{event.payload.feedback}</p>
      </div>
    );
  } else if (isRollback && isSuccess) {
    payloadContent = (
      <div className="rollback-card">
        <h4>🔄 Automatic Rollback Completed</h4>
        <div className="rollback-details">
          <div className="rollback-row">
            <span className="rollback-label">Failed Image:</span>
            <span className="rollback-value fail-text">{event.payload.failed_image}</span>
          </div>
          <div className="rollback-row">
            <span className="rollback-label">Restored To:</span>
            <span className="rollback-value success-text">{event.payload.restored_image}</span>
          </div>
          <div className="rollback-row">
            <span className="rollback-label">Rollback #:</span>
            <span className="rollback-value">{event.payload.rollback_count}</span>
          </div>
        </div>
      </div>
    );
  } else if (event.type === 'DEPLOY_SUCCESS') {
    payloadContent = (
      <div className="deploy-success-card">
        <h4>☸️ Deployment Successful — Baseline Updated</h4>
        <div className="deploy-details">
          <div className="deploy-row">
            <span className="deploy-label">Image:</span>
            <span className="deploy-value">{event.payload.image_tag}</span>
          </div>
          <div className="deploy-row">
            <span className="deploy-label">Namespace:</span>
            <span className="deploy-value">{event.payload.namespace}</span>
          </div>
        </div>
        <LogConsole logs={event.payload.steps} title="Kubernetes Deployment Logs" />
        {event.payload.baseline_saved && (
          <div className="baseline-saved-badge">🛡️ New Baseline Saved</div>
        )}
      </div>
    );
  } else if (event.payload && event.payload.steps) {
    // Standard rendering for events with technical steps (Docker, Registry, etc.)
    payloadContent = (
      <div className="event-details">
        <div className="payload-meta">
          {event.payload.image_tag && <div><strong>Image:</strong> {event.payload.image_tag}</div>}
          {event.payload.registry_url && <div><strong>Registry:</strong> {event.payload.registry_url}</div>}
        </div>
        <LogConsole logs={event.payload.steps} title={`${event.type.split('_')[0]} Technical Steps`} />
      </div>
    );
  } else {
    payloadContent = (
      <div className="event-payload">
        {JSON.stringify(event.payload, null, 2)}
      </div>
    );
  }

  return (
    <div className={`event-card ${typeClass}`}>
      <div className="event-header">
        <span className={`event-type ${typeClass}`}>
          <span className="event-icon">{icon}</span>
          {event.type}
        </span>
        <span className="event-time">{event.timestamp}</span>
      </div>
      {payloadContent}
    </div>
  );
};

function App() {
  const [events, setEvents] = useState([]);
  const [baseline, setBaseline] = useState(null);
  const [activeStages, setActiveStages] = useState({});
  const [showHelp, setShowHelp] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const bottomRef = useRef(null);

  // Fetch baseline on mount
  useEffect(() => {
    fetch('/api/baseline')
      .then(res => res.json())
      .then(data => setBaseline(data.baseline))
      .catch(() => {});
  }, []);

  // Update pipeline stages based on events
  const updateStages = (eventType) => {
    const stageId = EVENT_STAGE_MAP[eventType];
    if (!stageId) return;

    setActiveStages(prev => {
      const updated = { ...prev };
      if (eventType.includes('SUCCESS')) {
        updated[stageId] = 'success';
      } else if (eventType.includes('FAILED')) {
        updated[stageId] = 'failed';
      } else if (eventType.includes('STARTED') || eventType === 'COMMIT_RECEIVED') {
        updated[stageId] = 'running';
      }
      return updated;
    });

    // Reset stages on new commit
    if (eventType === 'COMMIT_RECEIVED') {
      setActiveStages({ commit: 'running' });
    }

    // Refresh baseline on deploy success or rollback
    if (eventType === 'DEPLOY_SUCCESS' || eventType === 'ROLLBACK_SUCCESS') {
      fetch('/api/baseline')
        .then(res => res.json())
        .then(data => setBaseline(data.baseline))
        .catch(() => {});
    }
  };

  useEffect(() => {
    const eventSource = new EventSource('/stream');

    eventSource.onmessage = (e) => {
      const data = JSON.parse(e.data);
      const newEvent = {
        id: Date.now() + Math.random(),
        type: data.type,
        payload: data.payload,
        timestamp: new Date().toLocaleTimeString()
      };
      
      setEvents((prev) => [...prev, newEvent]);
      updateStages(data.type);
      
      setTimeout(() => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
      }, 100);
    };

    eventSource.onerror = (err) => {
      console.error("SSE Connection Error. Waiting for Event source...", err);
    };

    return () => {
      eventSource.close();
    };
  }, []);

  return (
    <div className="dashboard-container">
      <header className="header">
        <div className="header-top">
          <h1>Agentic CI/CD Mission Control</h1>
          <div className="header-actions">
            <button className="help-button" onClick={() => setShowSettings(true)}>
              <span className="help-icon">⚙️</span> Settings
            </button>
            <button className="help-button" onClick={() => setShowHelp(true)}>
              <span className="help-icon">❓</span> Help & Usage
            </button>
          </div>
        </div>
        <p className="header-subtitle">
          <span className="status-indicator"></span>
          Full Pipeline — Build · Test · Docker · Registry · K8s Deploy · Auto-Rollback
        </p>
      </header>

      {showHelp && <HelpModal onClose={() => setShowHelp(false)} />}
      {showSettings && <SettingsModal onClose={() => setShowSettings(false)} />}

      <BaselineBanner baseline={baseline} />
      <PipelineProgress activeStages={activeStages} />

      <main className="pipeline-view">
        {events.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">🤖</div>
            <div className="empty-title">Awaiting Pipeline Events...</div>
            <p>The Full Agentic CI/CD Engine is live with <strong>7 autonomous agents</strong>.</p>
            <p>Push a commit to trigger the complete pipeline.</p>
            <br/>
            <div className="pipeline-flow-diagram">
              <div className="flow-title">📋 Complete Pipeline Flow</div>
              <div className="flow-stages">
                <span className="flow-stage">📥 Git Push</span>
                <span className="flow-arrow">→</span>
                <span className="flow-stage">🏗️ Build</span>
                <span className="flow-arrow">→</span>
                <span className="flow-stage">🧪 Test</span>
                <span className="flow-arrow">→</span>
                <span className="flow-stage">🐳 Docker</span>
                <span className="flow-arrow">→</span>
                <span className="flow-stage">📤 Registry</span>
                <span className="flow-arrow">→</span>
                <span className="flow-stage">☸️ K8s Deploy</span>
              </div>
              <div className="flow-rollback">
                <span className="flow-rollback-label">❌ If Deploy Fails →</span>
                <span className="flow-stage rollback-stage">🔄 Auto-Rollback to Baseline</span>
              </div>
              <div className="flow-brain">
                <span className="flow-brain-label">🧠 AI Brain Agent monitors ALL stages for failures</span>
              </div>
            </div>
          </div>
        ) : (
          events.map((ev) => (
            <EventCard key={ev.id} event={ev} />
          ))
        )}
        <div ref={bottomRef} style={{ padding: '20px' }} />
      </main>
    </div>
  );
}

export default App;
