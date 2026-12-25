import { expect, it } from 'vitest';
import { extent, logTicks, ticks } from '../charts/charts';
import { nearestRun } from '../pages/Cfd';
import { sci, sig, signed, toCsv } from './format';

it('formats numbers without inventing precision or a sign for zero', () => {
  expect(sig(0.0022654)).toBe('0.00227'); expect(sig(null)).toBe('–'); expect(sig(NaN)).toBe('–');
  expect(signed(-0.0001)).toBe('0.000'); expect(signed(0.0123)).toBe('+0.012'); expect(signed(-0.0123)).toBe('−0.012');
});

it('shows API code names as symbols but leaves file names alone', () => {
  expect(sci('beta_max at theta_adv 130, 25 um deep')).toBe('βmax at θadv 130, 25 µm deep');
  expect(sci('see g1_fluid_transfer')).toBe('see g1_fluid_transfer');
});

it('escapes CSV cells', () => expect(toCsv([{ a: 'x,"y"', b: null }])).toBe('a,b\n"x,""y""",'));

it('gives readable axis ticks', () => {
  expect(ticks(0, 1, 5)).toEqual([0, 0.2, 0.4, 0.6, 0.8, 1]);
  expect(logTicks(Math.log10(50), Math.log10(800))).toEqual([50, 100, 200, 500]);
  expect(extent([])).toEqual([0, 1]);
});

it('picks the nearest saved simulation and never interpolates', () => {
  const rows = [8, 50].flatMap(We => [117.8, 160].map(theta => ({ gly: 0, We, theta, beta_cfd: We + theta })));
  expect(nearestRun(rows, 0, 45, 150)).toBe(rows[3]); expect(nearestRun(rows, 60, 45, 150)).toBeUndefined();
});
