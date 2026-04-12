import React, { useState, useEffect, useRef } from 'react';
import './index.css';

const EventCard = ({ event }) => {
  const isSuccess = event.type.includes('SUCCESS');
  const isFail = event.type.includes('FAIL') || event.type.includes('ERROR');
  const isBrain = event.type === 'BRAIN_RESOLVED' || event.type === 'ERROR_DIAGNOSIS';

  let typeClass = '';
  if (isSuccess) typeClass = 'success';
  if (isFail) typeClass = 'fail';
  if (isBrain) typeClass = 'brain';

  // Format payload gracefully
  let payloadContent;
  if (event.payload && event.payload.feedback) {
     payloadContent = (
         <div className="brain-feedback">
            <h4>🧠 AI Brain Diagnosis Completed</h4>
            <p>{event.payload.feedback}</p>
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
        <span className={`event-type ${typeClass}`}>{event.type}</span>
        <span className="event-time">{event.timestamp}</span>
      </div>
      {payloadContent}
    </div>
  );
};

function App() {
  const [events, setEvents] = useState([]);
  const bottomRef = useRef(null);

  useEffect(() => {
    // Connect to the Python FastAPI EventStream using a relative path
    // This allows it to work over public Ngrok URLs!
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
      
      // Auto scroll to bottom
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
        <h1>Agentic CI/CD Mission Control</h1>
        <p><span className="status-indicator"></span> Autonomous Pipeline Monitoring Server Live</p>
      </header>

      <main className="pipeline-view">
        {events.length === 0 ? (
          <div style={{textAlign: 'center', color: 'var(--text-dim)', marginTop: '80px', lineHeight: '2'}}>
            <div style={{fontSize: '3rem', marginBottom: '20px'}}>🤖</div>
            <div style={{fontSize: '1.3rem', fontWeight: '600', color: 'var(--text-main)', marginBottom: '10px'}}>
              Awaiting Pipeline Events...
            </div>
            <p>The Agentic CI/CD Engine is live and listening.</p>
            <p>Push a commit to any monitored GitHub repository to trigger the AI agents.</p>
            <br/>
            <div style={{background: 'rgba(56,189,248,0.08)', border: '1px solid rgba(56,189,248,0.2)', borderRadius: '8px', padding: '24px', textAlign: 'left', maxWidth: '580px', margin: '0 auto'}}>
              <p style={{color: 'var(--accent)', fontWeight: '600', marginBottom: '14px', fontSize: '1rem'}}>📋 Quick Test Steps</p>
              <p style={{marginBottom:'8px'}}>1️⃣ &nbsp;Go to <b>any GitHub repository</b> you own.</p>
              <p style={{marginBottom:'8px'}}>2️⃣ &nbsp;Click <b>Settings</b> (top menu) → then <b>Webhooks</b> (left sidebar).</p>
              <p style={{marginBottom:'8px'}}>3️⃣ &nbsp;Click the green <b>"Add webhook"</b> button.</p>
              <p style={{marginBottom:'4px'}}>4️⃣ &nbsp;Fill in the form:</p>
              <ul style={{marginLeft:'20px', marginBottom:'8px', lineHeight:'1.9'}}>
                <li><b>Payload URL:</b> <code style={{color:'var(--accent)', wordBreak:'break-all'}}>https://agentic-ci-cd.onrender.com/webhook</code></li>
                <li><b>Content type:</b> Select <code style={{color:'var(--accent)'}}>application/json</code></li>
                <li><b>Secret:</b> Leave empty</li>
                <li><b>Events:</b> Choose <code style={{color:'var(--accent)'}}>Just the push event</code></li>
              </ul>
              <p style={{marginBottom:'8px'}}>5️⃣ &nbsp;Click <b>"Add webhook"</b> to save.</p>
              <p style={{marginBottom:'8px'}}>6️⃣ &nbsp;Edit any file in that GitHub repo (e.g. README.md) and click <b>"Commit changes"</b>.</p>
              <p style={{color:'var(--success)', fontWeight:'600'}}>7️⃣ &nbsp;🎉 Watch this dashboard light up with live AI agent events!</p>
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
