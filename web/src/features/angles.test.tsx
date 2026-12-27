// SYNTHETIC contact angles, invented to exercise the forms and the saved-run lookup. They are not measurements and say nothing about accuracy.
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { AppRoutes } from '../app/App';
import { nearestRun } from '../pages/Cfd';
import { fixtures, mockApi } from '../test/mockApi';

const open = async (path: string) => { render(<MemoryRouter initialEntries={[path]}><AppRoutes /></MemoryRouter>); await screen.findByRole('option', { name: 'Water' }, { timeout: 5000 }); };
const type = (label: RegExp, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const answer = (theta_adv: number) => ({ ...fixtures.predict, interval90: { lower: 2, upper: 3, q: 1, method: 'synthetic' }, descriptors: { theta_adv }, physics: { ...fixtures.predict.physics, beta_pasandideh_fard: 2.4 }, reliability: { status: 'within_validated_domain', reasons: [] } });

describe('synthetic contact angles', () => {
  it('wettability form sends angles from 0.1 to 180 and blocks impossible ones', async () => {
    const m = mockApi({ 'POST /wettability/predict': c => ({ json: answer(c.body.theta_adv) }) }); await open('/wettability');
    const form = screen.getByRole('form', { name: 'Wettability inputs' }), field = /^Advancing contact angle θ/; let n = 0;
    for (const a of ['0.1', '30', '90', '179.9', '180']) {
      type(field, a); expect(screen.getByRole('button', { name: /^Predict on a smooth/ })).toBeEnabled(); fireEvent.submit(form);
      n++; await waitFor(() => expect(m.posts('/wettability/predict')).toHaveLength(n)); expect(m.posts('/wettability/predict')[n - 1].body.theta_adv).toBe(+a);
      expect(await screen.findByTestId('beta')).toBeVisible(); await waitFor(() => expect(form.querySelector('.spinner')).toBeNull());
    }
    for (const a of ['0', '-10', '180.1', '']) {
      type(field, a); expect(screen.getByText('advancing angle must be above 0 and at most 180°')).toBeVisible(); fireEvent.submit(form); expect(m.posts('/wettability/predict')).toHaveLength(n);
    }
  });
  it('simulation form refuses a receding angle above the advancing one', async () => {
    mockApi(); await open('/cfd'); const msg = 'receding angle must be above 0 and not exceed the contact angle';
    type(/^Contact angle/, '120'); for (const [a, bad] of [['119.9', false], ['120', false], ['120.1', true], ['0', true], ['0.1', false]] as const) { type(/^Receding angle/, a); expect(!!screen.queryByText(msg), a).toBe(bad); }
    for (const [a, bad] of [['30', true], ['30.1', false], ['180', false], ['180.1', true]] as const) { type(/^Contact angle/, a); expect(!!screen.queryByText('contact angle must be above 30 and at most 180°'), a).toBe(bad); }
  });
  it('the saved-run lookup takes the closest angle at both ends and never leaves the grid', () => {
    const rows = [30, 90, 150].map(theta => ({ gly: 0, We: 20, theta, beta_cfd: 1 }));
    for (const [a, want] of [[1, 30], [59, 30], [61, 90], [121, 150], [180, 150]]) expect(nearestRun(rows, 0, 20, a)?.theta).toBe(want);
  });
});
