import { render, screen, waitFor } from '@testing-library/react';
import { expect, it } from 'vitest';
import { Num } from '../components/ui';
import { useGlide } from './useMotion';

const Probe = ({ v }: { v: number[] }) => <p>{useGlide(v, 40).join()}</p>;

it('ends exactly on the new values and never keeps a list of the wrong length', async () => {
  const { container, rerender } = render(<Probe v={[1, 2]} />);
  rerender(<Probe v={[3, 0.1 + 0.2]} />);
  await waitFor(() => expect(container.textContent).toBe(`3,${0.1 + 0.2}`));
  rerender(<Probe v={[5]} />); expect(container.textContent).toBe('5');
});

it('gives screen readers and tests the real value from the first frame', () => {
  render(<Num v={2.4876} testid="n" />);
  expect(screen.getByTestId('n')).toHaveTextContent('2.488');
});
