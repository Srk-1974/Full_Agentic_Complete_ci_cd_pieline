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
          <div style={{textAlign: 'center', color: 'var(--text-dim)', marginTop: '50px'}}>
            Waiting for GitHub events in the pipeline...
            <br/><br/>
            <i>Run <b>2_trigger_simulation.bat</b> in a new terminal to start the visual pipeline flow!</i>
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
