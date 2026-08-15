import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { fetchDiagnostics } from '../src/utils/api';
import App from '../src/App';

vi.mock('../src/utils/api');

describe('App', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders title', () => {
    fetchDiagnostics.mockResolvedValue({ services: {} });
    render(<App />);
    expect(screen.getByText(/Share-Tool Dashboard/i)).toBeInTheDocument();
  });

  it('calls fetchDiagnostics on mount', async () => {
    fetchDiagnostics.mockResolvedValue({ services: {} });
    render(<App />);
    await vi.waitFor(() => {
      expect(fetchDiagnostics).toHaveBeenCalled();
    });
  });

  it('handles error state', async () => {
    fetchDiagnostics.mockRejectedValue(new Error('Network error'));
    render(<App />);
    await vi.waitFor(() => {
      expect(screen.getByText(/Error:/i)).toBeInTheDocument();
    });
  });
});
