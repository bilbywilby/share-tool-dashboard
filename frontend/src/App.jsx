import React, { useState, useEffect, useRef, useCallback } from 'react';
import { fetchDiagnostics, serviceAction, fetchLogs } from './utils/api';
import './App.css';

function App() {
  const [diag, setDiag] = useState(null);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionPending, setActionPending] = useState(null);
  const wsRef = useRef(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setDiag(await fetchDiagnostics());
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 10000);
    return () => clearInterval(id);
  }, [refresh]);

  // WebSocket for real-time logs
  useEffect(() => {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    const ws = new WebSocket(`${proto}://${location.host}/ws/logs`);
    wsRef.current = ws;

    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.type === 'logs') {
          setLogs(msg.data);
        }
      } catch (_) {}
    };

    ws.onerror = () => {
      const pollId = setInterval(async () => {
        try {
          const data = await fetchLogs(50);
          setLogs(data.logs || []);
        } catch (_) {}
      }, 10000);
      return () => clearInterval(pollId);
    };

    return () => ws.close();
  }, []);

  const handleServiceAction = async (name, action) => {
    setActionPending(`${name}:${action}`);
    try {
      await serviceAction(name, action);
      await refresh();
    } catch (e) {
      setError(`Failed to ${action} ${name}: ${e.message}`);
    } finally {
      setActionPending(null);
    }
  };

  const fmtUptime = (sec) => {
    if (!sec) return '--';
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    if (m >= 60) return `${Math.floor(m / 60)}h ${m % 60}m`;
    return `${m}m ${s}s`;
  };

  return (
    <div className="app">
      <header className="header">
        <h1>Share-Tool Dashboard</h1>
        <button onClick={refresh} disabled={loading} className="refresh-btn">
          {loading ? 'Syncing...' : '↻ Refresh'}
        </button>
      </header>

      <main className="main">
        {error && <div className="error">⚠ {error}</div>}

        <div className="grid">
          {/* Services Panel */}
          <section className="panel">
            <h2>Services</h2>
            {diag ? (
              <div className="services">
                {Object.entries(diag.services).map(([name, s]) => (
                  <div key={name} className={`service ${s.status}`}>
                    <div className="svc-info">
                      <span className="svc-dot">{s.status === 'running' ? '🟢' : '🔴'}</span>
                      <span className="svc-name">{name}</span>
                      <span className="svc-port">:{s.port}</span>
                    </div>
                    <div className="svc-meta">
                      {s.status === 'running' && (
                        <>
                          <span className="svc-uptime">⏱ {fmtUptime(s.uptime)}</span>
                          <span className="svc-pid">PID {s.pid}</span>
                        </>
                      )}
                    </div>
                    <div className="svc-actions">
                      {s.status === 'running' ? (
                        <button
                          className="btn-stop"
                          disabled={actionPending === `${name}:stop`}
                          onClick={() => handleServiceAction(name, 'stop')}
                        >
                          {actionPending === `${name}:stop` ? '...' : 'Stop'}
                        </button>
                      ) : (
                        <button
                          className="btn-start"
                          disabled={actionPending === `${name}:start`}
                          onClick={() => handleServiceAction(name, 'start')}
                        >
                          {actionPending === `${name}:start` ? '...' : 'Start'}
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p>Loading services...</p>
            )}

            {/* Ports & Git */}
            {diag && (
              <div className="diag-extra">
                <div className="diag-row">
                  <strong>Ports:</strong>
                  {Object.entries(diag.ports).map(([port, open]) => (
                    <span key={port} className={`port-badge ${open ? 'open' : 'closed'}`}>
                      {port} {open ? '✓' : '✗'}
                    </span>
                  ))}
                </div>
                <div className="diag-row">
                  <strong>Git:</strong> {diag.git_status}
                </div>
              </div>
            )}
          </section>

          {/* Logs Panel */}
          <section className="panel">
            <h2>Live Logs <span className="ws-indicator">⚡ WS</span></h2>
            <div className="logs">
              {logs.length === 0 ? (
                <span className="log-empty">No log entries yet.</span>
              ) : (
                logs.map((entry, i) => (
                  <div key={i} className={`log-entry log-${(entry.level || 'info').toLowerCase()}`}>
                    <span className="log-ts">{new Date(entry.timestamp).toLocaleTimeString()}</span>
                    <span className="log-lvl">{(entry.level || 'INFO').toUpperCase()}</span>
                    {entry.source && <span className="log-src">[{entry.source}]</span>}
                    <span className="log-msg">{entry.message}</span>
                  </div>
                ))
              )}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

export default App;
