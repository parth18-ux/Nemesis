import { render, screen, fireEvent } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from '../App'

test('shows API status and switches panels', async () => {
  globalThis.fetch = vi.fn(async () => new Response(JSON.stringify({ status: 'ok', version: '3.0.0', models: { unified: '3.0.0' } }))) as typeof fetch
  render(<QueryClientProvider client={new QueryClient()}><App /></QueryClientProvider>)
  expect(await screen.findByText(/API 3.0.0/)).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'SEM' }))
  expect(screen.getByRole('heading', { name: 'SEM' })).toBeTruthy()
})
