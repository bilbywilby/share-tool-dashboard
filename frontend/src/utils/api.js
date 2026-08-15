const BASE = '/api';

export async function fetchDiagnostics() {
  const r = await fetch(BASE + '/diagnostics');
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return await r.json();
}

export async function fetchLogs(limit = 100) {
  const r = await fetch(BASE + `/logs?limit=${limit}`);
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return await r.json();
}

export async function serviceAction(name, action) {
  const r = await fetch(BASE + `/services/${name}/${action}`, { method: 'POST' });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return await r.json();
}
