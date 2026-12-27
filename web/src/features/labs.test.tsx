import { fireEvent, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { AppRoutes } from '../app/App';
import { nearest } from '../pages/Physics';
import { histogram } from '../pages/Validation';
import { fixtures, mockApi } from '../test/mockApi';
import { phaseAt, PHASES, pose } from './DropScene';

const open = (path: string) => render(<MemoryRouter initialEntries={[path]}><AppRoutes /></MemoryRouter>);

describe('drop drawing', () => {
  it('is widest, and exactly as wide as the model says, at maximum spread', () => {
    const at = PHASES.find(p => p.k === 'maximum')!.at; expect(pose(at, 2.5)).toEqual({ w: 2.5, lift: 0 });
    for (let t = 0; t <= 1; t += .01) { const p = pose(t, 2.5); expect(p.w).toBeLessThanOrEqual(2.5); expect(p.lift).toBeGreaterThanOrEqual(0) }
  });
  it('moves without jumps between phases', () => { for (let t = 0; t < 1; t += .005) expect(Math.abs(pose(t + .005, 2.5).w - pose(t, 2.5).w)).toBeLessThan(.1) });
  it('names the phase at any clock position', () => { expect(phaseAt(0).k).toBe('approach'); expect(phaseAt(.55).k).toBe('maximum'); expect(phaseAt(1).k).toBe('rebound') });
});

it('puts every error in exactly one bin, also the largest', () => { const v = [-.2, -.1, 0, .05, .2]; expect(histogram(v, 7).reduce((a, b) => a + b.n, 0)).toBe(5); expect(histogram([0, 0]).reduce((a, b) => a + b.n, 0)).toBe(2) });
it('finds the closest measured impacts in relative distance', () => {
  const r = [[2.5, 1], [2.5, 1.2], [2.3, 1.2]].map(([D, V], i) => ({ row_id: i, D: D / 1000, V, beta: 2, tc: .01, eta: .1 }));
  expect(nearest(r, 2.5, 1.19, 2).map(x => x.row_id)).toEqual([1, 2]);
});

describe('physics laboratory', () => {
  it('runs the scenario on the API and shows its answer as the only model number', async () => {
    const m = mockApi(); open('/physics'); await screen.findByRole('option', { name: 'Water' }, { timeout: 5000 });
    expect(screen.queryByTestId('scenario-beta')).toBeNull(); await userEvent.click(screen.getByRole('button', { name: 'Run scenario' }));
    expect(await screen.findByTestId('scenario-beta')).toHaveTextContent(fixtures.predict.beta_max.toFixed(3)); expect(m.posts('/predict')).toHaveLength(1); expect(screen.getByText('Schematic motion')).toBeVisible();
  });
  it('refuses a fluid the registry has no model for', async () => {
    const m = mockApi({ 'GET /route': c => c.query.get('rheology') === 'newtonian' ? { json: fixtures.route } : { json: { ok: false, phenomenon: 'spreading', rheology: 'viscoelastic', status: 5, status_text: 'not implemented', reason: 'no model for viscoelastic' } } });
    open('/physics'); await screen.findByRole('option', { name: 'Water' }, { timeout: 5000 }); await userEvent.selectOptions(screen.getByLabelText('Fluid behaviour'), 'viscoelastic');
    expect(await screen.findByText('No supported model for this fluid')).toBeVisible(); fireEvent.submit(screen.getByRole('form', { name: 'Scenario' })); expect(m.posts('/predict')).toHaveLength(0);
  });
});

it('validation shows the metrics, the record and the split it was asked for', async () => {
  mockApi(); open('/validation?split=lofo'); const v = fixtures.validation;
  expect(await screen.findByTestId('v-rmse', undefined, { timeout: 5000 })).toHaveTextContent(v.metrics.rmse.toFixed(4)); expect(screen.getByRole('tab', { name: 'Unseen fluid' })).toHaveAttribute('aria-selected', 'true');
  expect(screen.getByText(v.record.file)).toBeVisible(); expect(screen.getByRole('img', { name: /identity line/ })).toBeVisible();
});

it('dashboard shows open checks as open and names blocked work', async () => {
  mockApi(); open('/dashboard'); const box = await screen.findByRole('region', { name: 'Reproducibility checklist' }, { timeout: 5000 });
  expect(within(box).getAllByRole('img', { name: 'Open' })).toHaveLength(fixtures.programme.checks.filter(c => !c.ok).length);
  expect(within(screen.getByRole('region', { name: 'Research roadmap' })).getByText('Independent laboratory test')).toBeVisible();
});
