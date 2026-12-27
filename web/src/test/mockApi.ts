// A stand-in for the API in component tests. The JSON files in ./fixtures were recorded from the real FastAPI
// backend; e2e/run.mjs runs the same journeys against the real one.
import { vi } from 'vitest';
import compare from './fixtures/compare.json';
import curve from './fixtures/curve.json';
import data from './fixtures/data.json';
import datasets from './fixtures/datasets.json';
import health from './fixtures/health.json';
import leaderboard from './fixtures/leaderboard.json';
import metadata from './fixtures/metadata.json';
import models from './fixtures/models.json';
import phenomena from './fixtures/phenomena.json';
import predict from './fixtures/predict.json';
import programme from './fixtures/programme.json';
import route from './fixtures/route.json';
import surfaces from './fixtures/surfaces.json';
import validation from './fixtures/validation.json';
import validationIndex from './fixtures/validation_index.json';

export const fixtures = { compare, curve, data, datasets, health, metadata, models, phenomena, predict, surfaces, leaderboard, programme, route, validation, validationIndex };

export interface Call { method: string; path: string; query: URLSearchParams; body: any }
type Answer = { status?: number; json: unknown; headers?: Record<string, string> };
type Handler = (c: Call) => Answer | Promise<Answer>;

const ROUTES: Record<string, Handler> = {
  'GET /health': () => ({ json: health }), 'GET /metadata': () => ({ json: metadata }), 'GET /models': () => ({ json: models }),
  'GET /surfaces': () => ({ json: surfaces }), 'GET /phenomena': () => ({ json: phenomena }), 'GET /datasets': () => ({ json: datasets }),
  'GET /data': () => ({ json: data }), 'GET /runs': () => ({ json: [] }),
  'GET /leaderboard': () => ({ json: leaderboard }), 'GET /programme': () => ({ json: programme }), 'GET /route': () => ({ json: route }), 'GET /validation': () => ({ json: validationIndex }),
  // one recorded split stands in for all of them
  ...Object.fromEntries(['loso', 'lofo', 'losfo', 'refh', 'external'].map(s => [`GET /validation/${s}`, (c: Call) => ({ json: { ...validation, split: s, model: c.query.get('model') } })])),
  'POST /predict': () => ({ json: predict, headers: { 'x-run-id': 'run1' } }),
  'POST /predict/curve': () => ({ json: curve, headers: { 'x-run-id': 'run2' } }),
  'POST /compare': () => ({ json: compare, headers: { 'x-run-id': 'run3' } }),
};

export function mockApi(over: Record<string, Handler> = {}) {
  const calls: Call[] = [], routes = { ...ROUTES, ...over };
  vi.stubGlobal('fetch', vi.fn(async (input: string, init: RequestInit = {}) => {
    const u = new URL(input, 'http://localhost'), method = init.method ?? 'GET', path = u.pathname.replace(/^\/api/, '');
    const c: Call = { method, path, query: u.searchParams, body: typeof init.body === 'string' ? JSON.parse(init.body) : init.body };
    calls.push(c);
    const h = routes[`${method} ${path}`];
    const a = h ? await Promise.race([Promise.resolve(h(c)), new Promise<never>((_, no) => init.signal?.addEventListener('abort', () => no(init.signal!.reason)))]) : { status: 404, json: { detail: 'Not Found' } };
    return new Response(JSON.stringify(a.json), { status: a.status ?? 200, headers: a.headers });
  }));
  return { calls, posts: (p: string) => calls.filter(c => c.method === 'POST' && c.path === p) };
}
