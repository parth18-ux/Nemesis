import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { expect, it } from 'vitest';
import { AppRoutes } from '../app/App';
import { fixtures, mockApi } from '../test/mockApi';

it('leaves the moving contact line to the server unless a value is typed', async () => {   // own file: health is cached per file, and here a solver is installed
  const m = mockApi({
    'GET /health': () => ({ json: { ...fixtures.health, services: { ...fixtures.health.services, cfd: { available: true, reason: null } } } }),
    'POST /cfd/jobs': () => ({ json: { id: 'x', status: 'queued' } }),
  });
  render(<MemoryRouter initialEntries={['/cfd']}><AppRoutes /></MemoryRouter>);
  const button = await screen.findByRole('button', { name: 'Submit simulation' }, { timeout: 5000 }), form = screen.getByRole('form', { name: 'Simulation inputs' });
  await waitFor(() => expect(button).toBeEnabled()); fireEvent.submit(form);
  await waitFor(() => expect(m.posts('/cfd/jobs')).toHaveLength(1)); expect(m.posts('/cfd/jobs')[0].body).not.toHaveProperty('ln_ratio');
  await waitFor(() => expect(button).toBeEnabled()); fireEvent.change(screen.getByLabelText(/^Cox-Voinov/), { target: { value: '0' } }); fireEvent.submit(form);
  await waitFor(() => expect(m.posts('/cfd/jobs')).toHaveLength(2)); expect(m.posts('/cfd/jobs')[1].body.ln_ratio).toBe(0);
});
