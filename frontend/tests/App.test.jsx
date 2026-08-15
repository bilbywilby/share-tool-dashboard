import { describe, test, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';
import App from '../src/App';

const mockDiagnostics = {
  services: {
    frontend: { name: 'frontend', status: 'running', port: 5173, uptime: 120, pid: 1234 },
    backend: { name: 'backend', status: 'running', port: 8000, uptime: 300, pid: 1235 },
    studio: { name: 'studio', status: 'stopped', port: 3333, uptime: 0, pid: null }
  },
  ports: { '5173': true, '8000': true, '3333': false },
  git_status: '1 modified',
  timestamp: new Date().toISOString(),
  workspace_dir: '/home/user/share-tool-dashboard'
};

const server = setupServer(
  http.get('/api/diagnostics', () => HttpResponse.json(mockDiagnostics)),
  http.get('/api/logs', () => HttpResponse.json({ logs: [], total: 0 })),
  http.post('/api/services/:name/:action', ({ params }) => HttpResponse.json({ success: true, message: `OK`, service_name: params.name }))
);

beforeEach(() => {
  server.listen();
  vi.useFakeTimers();
});

afterEach(() => {
  server.close();
  vi.useRealTimers();
});

describe('App', () => {
  test('renders header', () => {
    render(<App />);
    expect(screen.getByText('Share-Tool Dashboard')).toBeInTheDocument();
  });

  test('shows loading state initially', () => {
    render(<App />);
    expect(screen.getByText('Loading services...')).toBeInTheDocument();
  });

  test('displays services after load', async () => {
    render(<App />);
    await waitFor(() => expect(screen.queryByText('Loading services...')).not.toBeInTheDocument());
    expect(screen.getByText('frontend')).toBeInTheDocument();
    expect(screen.getByText('backend')).toBeInTheDocument();
  });

  test('shows start/stop buttons based on status', async () => {
    render(<App />);
    await waitFor(() => expect(screen.queryByText('Loading services...')).not.toBeInTheDocument());
    expect(screen.getByText('Stop')).toBeInTheDocument();
    expect(screen.getByText('Start')).toBeInTheDocument();
  });

  test('displays port status badges', async () => {
    render(<App />);
    await waitFor(() => expect(screen.queryByText('Loading services...')).not.toBeInTheDocument());
    expect(screen.getByText(/5173 ✓/)).toBeInTheDocument();
    expect(screen.getByText(/8000 ✓/)).toBeInTheDocument();
  });
});
