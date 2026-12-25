import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach, beforeEach, vi } from 'vitest';

beforeEach(() => { sessionStorage.clear(); localStorage.clear(); window.scrollTo = vi.fn() as never; window.matchMedia ??= ((q: string) => ({ matches: false, media: q })) as never });
afterEach(() => { cleanup(); vi.unstubAllGlobals() });
