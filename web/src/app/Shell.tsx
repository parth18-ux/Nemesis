import { Component, Suspense, useEffect, useState, type ReactNode } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router';
import { api } from '../api/client';
import { Icon, Logo } from '../components/Icon';
import { Alert, Badge, Loading } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { NAV } from './nav';

function useTheme() {
  const [t, set] = useState<'dark' | 'light'>(() => (localStorage.getItem('theme') as 'dark' | 'light' | null) ?? (matchMedia?.('(prefers-color-scheme: light)').matches ? 'light' : 'dark'));
  useEffect(() => { document.documentElement.dataset.theme = t; localStorage.setItem('theme', t) }, [t]);
  return [t, () => set(x => x === 'dark' ? 'light' : 'dark')] as const;
}

export function ApiStatus() {
  const h = useQuery('health', s => api.health({ signal: s }));
  if (h.loading) return <Badge tone="muted">API: checking</Badge>;
  if (h.error) return <Badge tone="bad" title={h.error.message}>API offline</Badge>;
  return <Badge tone="ok" title={`Models ${Object.entries(h.data?.models ?? {}).map(([k, v]) => `${k} ${v}`).join(', ')}`}>API {h.data?.version}</Badge>;
}

/** One broken page (or a page file replaced by a new deployment) must not blank the whole app. */
class PageBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true } }
  render() {
    return this.state.failed
      ? <Alert tone="bad" title="This page could not be shown"><p>A new version may have been published. <button className="btn sm" onClick={() => location.reload()}>Reload</button></p></Alert>
      : this.props.children;
  }
}

export function Shell() {
  const [theme, toggle] = useTheme();
  const [open, setOpen] = useState(false);
  const loc = useLocation();
  useEffect(() => { setOpen(false); document.getElementById('main')?.focus({ preventScroll: true }); window.scrollTo(0, 0) }, [loc.pathname]);
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false);
    addEventListener('keydown', esc); return () => removeEventListener('keydown', esc);
  }, [open]);
  const current = NAV.flatMap(g => g.items).find(i => i.to === loc.pathname) ?? { label: 'Page not found', group: 'Nemesis' };
  useEffect(() => { document.title = `${current.label} · Nemesis` }, [current.label]);
  return (
    <div className="shell">
      <a className="skip" href="#main">Skip to content</a>
      <nav className={`nav${open ? ' open' : ''}`} aria-label="Main" onClick={() => setOpen(false)}>
        <NavLink to="/" className="brand" end><Logo /><div><b>Nemesis</b><span>Droplet Intelligence 3.0</span></div></NavLink>
        {NAV.map(g => (
          <div className="nav-group" key={g.title}>
            <h2>{g.title}</h2>
            {g.items.map(i => <NavLink key={i.to} to={i.to} end={i.to === '/'}><Icon name={i.icon} />{i.label}</NavLink>)}
          </div>
        ))}
        <div className="nav-foot">
          <ApiStatus />
          <span>Data: Može et al., Data in Brief 61 (2025) 111697; Panjan et al. (2026).</span>
          <span>Parth Sharma · Thapar Institute</span>
        </div>
      </nav>
      {open && <div className="scrim" onClick={() => setOpen(false)} />}
      <div className="main">
        <header className="topbar">
          <button className="btn ghost menu-btn" aria-label="Open navigation" aria-expanded={open} onClick={() => setOpen(true)}><Icon name="menu" size={18} /></button>
          <span className="crumb"><span className="crumb-group">{current.group} / </span><strong style={{ color: 'var(--fg)' }}>{current.label}</strong></span>
          <span className="spacer" />
          <button className="btn ghost sm" onClick={toggle} aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}><Icon name={theme === 'dark' ? 'sun' : 'moon'} /></button>
        </header>
        <main id="main" tabIndex={-1} className="content">
          <PageBoundary key={loc.pathname}><Suspense fallback={<Loading label="Loading page" />}><Outlet /></Suspense></PageBoundary>
        </main>
        <footer className="foot">
          <span>Nemesis · Droplet Intelligence. Every number on these pages comes from the API, a result file or a model card.</span>
          <span>Measured, predicted and simulated values are labelled and never mixed.</span>
        </footer>
      </div>
    </div>
  );
}

export function NotFound(): ReactNode {
  return <div className="empty"><h1>Page not found</h1><p><NavLink to="/">Back to the overview</NavLink></p></div>;
}
