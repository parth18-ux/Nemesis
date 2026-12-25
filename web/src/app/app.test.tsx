import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { fixtures, mockApi } from '../test/mockApi';
import { AppRoutes } from './App';
import { NAV } from './nav';

const open = (path: string) => render(<MemoryRouter initialEntries={[path]}><AppRoutes /></MemoryRouter>);
const ready = () => screen.findByRole('option', { name: 'Water' }, { timeout: 5000 });

describe('routing', () => {
  it.each(NAV.flatMap(g => g.items).map(i => [i.to, i.label]))('%s opens with one heading and marks its link', async (to, label) => {
    mockApi(); open(to);
    expect(await screen.findByRole('heading', { level: 1 }, { timeout: 5000 })).toBeVisible();
    expect(within(screen.getByRole('navigation', { name: 'Main' })).getByRole('link', { name: label })).toHaveAttribute('aria-current', 'page');
  });
  it('says so when a page does not exist', async () => { mockApi(); open('/nope'); expect(await screen.findByText('Page not found', { selector: 'h1' })).toBeVisible(); expect(document.title).toContain('not found') });
});

describe('prediction lab', () => {
  it('sends SI units once and shows exactly what the API answered', async () => {
    const m = mockApi({ 'POST /predict': async () => { await new Promise(r => setTimeout(r, 30)); return { json: fixtures.predict, headers: { 'x-run-id': 'run1' } } } });
    open('/predict'); await ready();
    const b = screen.getByRole('button', { name: /^Predict β/ }); fireEvent.click(b); fireEvent.click(b); fireEvent.submit(b.closest('form')!);
    expect(await screen.findByTestId('beta')).toHaveTextContent(fixtures.predict.beta_max.toFixed(3));
    expect(screen.getByTestId('interval')).toHaveTextContent(`${fixtures.predict.interval.lower.toFixed(3)} to ${fixtures.predict.interval.upper.toFixed(3)}`);
    expect(m.posts('/predict')).toHaveLength(1);
    expect(m.posts('/predict')[0].body).toMatchObject({ D_mm: 2.4, V: 1.2, surface: 'D200', model: 'baseline', sigma: 0.07246 });
    expect(m.posts('/predict')[0].body.mu).toBeCloseTo(0.000943923, 9);
    expect(screen.getByRole('link', { name: 'run1' })).toHaveAttribute('href', '/runs?open=run1');
  });

  it('blocks invalid input before it reaches the API and explains it', async () => {
    const m = mockApi(); open('/predict'); await ready();
    const d = screen.getByLabelText(/^D₀/); await userEvent.clear(d); await userEvent.type(d, '-1');
    expect(d).toBeInvalid(); expect(screen.getByRole('button', { name: /^Predict β/ })).toBeDisabled();
    expect(screen.getByText(/Drop diameter D₀ must be above 0 mm/)).toBeVisible(); expect(m.posts('/predict')).toHaveLength(0);
  });

  it('uses the chosen model and the fields that model needs for a custom surface', async () => {
    const m = mockApi(); open('/predict'); await ready();
    await userEvent.selectOptions(screen.getByLabelText('Model'), 'unified_laan'); await userEvent.selectOptions(screen.getByLabelText('Surface'), 'custom');
    await userEvent.click(screen.getByRole('button', { name: /^Predict β/ })); await screen.findByTestId('beta');
    const b = m.posts('/predict')[0].body; expect(b).toMatchObject({ model: 'unified_laan', surface: 'custom', phi: 0.45, depth_um: 25 }); expect(b).not.toHaveProperty('texvol');
  });

  it('shows a failed request without a number, and the validation detail', async () => {
    mockApi({ 'POST /predict': () => ({ status: 422, json: { error: 'invalid input', detail: [{ loc: ['body', 'V'], msg: 'too fast' }] } }) });
    open('/predict'); await ready(); await userEvent.click(screen.getByRole('button', { name: /^Predict β/ }));
    expect(await screen.findByText('Prediction failed')).toBeVisible(); expect(screen.getByText(/V: too fast/)).toBeVisible(); expect(screen.queryByTestId('beta')).toBeNull();
  });

  it('marks a result as out of date when the inputs change', async () => {
    mockApi(); open('/predict'); await ready(); await userEvent.click(screen.getByRole('button', { name: /^Predict β/ })); await screen.findByTestId('beta');
    fireEvent.change(screen.getByLabelText(/^Impact velocity V/), { target: { value: '0.8' } });
    expect(screen.getByText(/Inputs changed since this result/)).toBeVisible();
  });
});

it('compares the ticked models only', async () => {
  const m = mockApi(); open('/compare'); await ready();
  for (const n of [/Structured/, /Laan \+ residual/, /SEM CNN/]) await userEvent.click(screen.getByRole('checkbox', { name: n }));
  await userEvent.click(screen.getByRole('button', { name: 'Compare 3 models' }));
  const t = await screen.findByRole('table'); expect(within(t).getAllByRole('row')).toHaveLength(4);
  expect(m.posts('/compare')[0].body.models).toEqual(['baseline', 'matern52', 'unified_laan']);
});

it('filters and pages the data on the server and goes back to page 1 on a new filter', async () => {
  const m = mockApi(); open('/data'); await screen.findByRole('table', {}, { timeout: 5000 });
  await userEvent.click(screen.getByRole('button', { name: /next/i }));
  await waitFor(() => expect(m.calls.at(-1)!.query.get('page')).toBe('2'));
  await userEvent.selectOptions(await screen.findByLabelText('Fluid'), '60');
  await waitFor(() => { const q = m.calls.at(-1)!.query; expect([q.get('glycerol'), q.get('page')]).toEqual(['60', '1']) });
});

it('refuses a wrong file type and an oversized SEM image before uploading', async () => {
  const m = mockApi(); open('/sem');
  const input = await screen.findByLabelText('SEM image file', {}, { timeout: 5000 }) as HTMLInputElement; await screen.findByText(/MB on this server/);
  fireEvent.change(input, { target: { files: [new File(['x'], 'evil.svg', { type: 'image/svg+xml' })] } });
  expect(await screen.findByText(/Only TIFF, PNG or JPEG/)).toBeVisible();
  const big = new File(['x'], 'big.png', { type: 'image/png' }); Object.defineProperty(big, 'size', { value: fixtures.health.services.uploads.max_bytes + 1 });
  fireEvent.change(input, { target: { files: [big] } }); expect(await screen.findByText(/this server accepts up to 30.0 MB/)).toBeVisible();
  expect(m.posts('/sem/measure')).toHaveLength(0);
});

it('explains a missing solver and keeps the submit button off', async () => {
  mockApi(); open('/cfd');
  expect(await screen.findByText('Live simulation is not available on this server', {}, { timeout: 5000 })).toBeVisible();
  expect(screen.getByRole('button', { name: 'Solver not installed here' })).toBeDisabled();
});

it('shows an empty run history, and a run that no longer exists', async () => {
  mockApi(); open('/runs?open=gone');
  expect(await screen.findByText('This run is no longer stored', {}, { timeout: 5000 })).toBeVisible();
  expect(screen.getByText(/No runs stored yet/)).toBeVisible();
});

it('keeps a design result on the objective it was computed for', async () => {
  const row = (g: string, spacing_um: number, score: number) => ({ depth_family: g, depth_um: 25, spacing_um, phi_interpolated: 0.3, beta_per_fluid: [score], mean_interval_width: 0.1, score, outside_validated_domain: false, note: 'fabricated spacing' });
  mockApi({ 'POST /design': () => ({ json: [row('D', 200, 2.1), row('D', 400, 2.3)] }) }); open('/design?tab=design');
  await screen.findByRole('button', { name: /Water/ }, { timeout: 5000 }); await userEvent.click(screen.getByRole('button', { name: 'Search designs' }));
  const chart = await screen.findByRole('img', { name: /Design score/ }); expect(chart).toHaveTextContent('2.1');
  const before = chart.textContent; await userEvent.click(screen.getByRole('button', { name: 'Maximise β' }));
  expect(screen.getByRole('img', { name: /Design score/ }).textContent).toBe(before);
});
