import React, { useState, useEffect, useCallback } from 'react';
import './App.css';

function App() {
  const [diag, setDiag] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const r = await fetch('/api/diagnostics');
      if (!r.ok) throw new Error('HTTP ' + r.status);
      setDiag(await r.json());
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 30000);
    return () => clearInterval(id);
  }, [refresh]);

  return (
    <div className="app">
      <header className="header">
        <h1>Share-Tool Dashboard</h1>
        <button onClick={refresh} disabled={loading}>
          {loading ? 'Syncing...' : 'Refresh'}
        </button>
      </header>
      <main className="main">
        {error && <div className="error">Error: {error}</div>}
        <div className="grid">
          <section className="panel">
            <h2>Services</h2>
            {diag && (
              <div className="services">
                {Object.entries(diag.services).map(([name, s]) => (
                  <div key={name} className={'service ' + s.status}>
                    <span>{name}</span>
                    <span>{s.port}</span>
                    <span>{s.status === 'running' ? '●' : '○'}</span>
                  </div>
                ))}
              </div>
            )}
          </section>
          <section className="panel">
            <h2>Logs</h2>
            <div className="logs">{diag ? diag.import_issues?.join('\n') || 'No issues' : 'Loading...'}</div>
          </section>
        </div>
      </main>
    </div>
  );
}

export default App;
