import { render, screen, fireEvent } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { api, ApiError } from '../api'
import { summary } from '../panels/Runs'
import Design from '../panels/Design'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

test('API validation errors become readable messages', async () => {
  globalThis.fetch = vi.fn(async () => json({ detail: [{ loc: ['body', 'V'], msg: 'Input should be greater than 0' }] }, 422)) as typeof fetch
  await expect(api.health()).rejects.toThrow(new ApiError('V: Input should be greater than 0'))
})

test('run summaries', () => {
  const base = { id: 'a', kind: 'predict', status: 'done', created: 0, params: {}, error: null }
  expect(summary({ ...base, result: { beta_max: 2.4921 } })).toBe('βmax 2.492')
  expect(summary({ ...base, result: { phi: 0.2951 } })).toBe('φ 0.295')
  expect(summary({ ...base, result: [1, 2, 3] })).toBe('3 rows')
  expect(summary({ ...base, result: null, error: 'solver failed' })).toBe('solver failed')
})

test('design panel switches between its three tools', () => {
  render(<QueryClientProvider client={new QueryClient()}><Design /></QueryClientProvider>)
  expect(screen.getByRole('button', { name: 'Rank surfaces' })).toBeTruthy()
  fireEvent.click(screen.getByRole('tab', { name: 'Next experiment' }))
  expect(screen.getByRole('button', { name: 'Suggest next surface' })).toBeTruthy()
  fireEvent.click(screen.getByRole('tab', { name: 'Design a texture' }))
  expect(screen.getByRole('button', { name: 'Search designs' })).toBeTruthy()
})
