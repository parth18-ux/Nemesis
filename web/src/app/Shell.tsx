import { Component, Suspense, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router';
import { api } from '../api/client';
import { Icon, Logo } from '../components/Icon';
import { Alert, Loading } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { NAV } from './nav';

const stored = (k: string) => { try { return localStorage.getItem(k) } catch { return null } };

/** Dark is the identity of the product, so it does not follow the system setting; light is there for whoever picks it. */
function useTheme() {
  const [t, set] = useState<'dark' | 'light'>(() => stored('di-theme') === 'light' ? 'light' : 'dark');
  useEffect(() => { document.documentElement.dataset.theme = t }, [t]);
  return [t, () => set(x => { const n = x === 'dark' ? 'light' : 'dark'; localStorage.setItem('di-theme', n); return n })] as const;
}

/** Asks the API how it is on load and every two minutes while the tab is visible, with the round trip time. */
export function ApiStatus() {
  const ms = useRef(0);
  const h = useQuery('health', async s => { const t = performance.now(), r = await api.health({ signal: s }); ms.current = Math.round(performance.now() - t); return r });
  const { reload } = h;
  useEffect(() => { const t = setInterval(() => { if (!document.hidden) reload() }, 120_000); return () => clearInterval(t) }, [reload]);
  if (h.error) return <button className="api bad btn ghost sm" title={h.error.message} onClick={reload}><i />API offline, retry</button>;
  if (!h.data) return <span className="api"><i />Connecting</span>;
  return <span className="api ok" title={`Models ${Object.entries(h.data.models).map(([k, v]) => `${k} ${v}`).join(', ')}`}><i /><span>API {h.data.version}</span>{ms.current > 0 && <span className="ms">{ms.current} ms</span>}</span>;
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

const ITEMS = NAV.flatMap(g => g.items);
const TABBAR: [string, string][] = [['/', 'Overview'], ['/physics', 'Physics'], ['/predict', 'Predict'], ['/validation', 'Validate'], ['/dashboard', 'Research']];

export function Shell() {
  const [theme, toggle] = useTheme();
  const [open, setOpen] = useState(false);
  const [rail, setRail] = useState(() => (stored('di-rail') ?? (innerWidth < 1240 ? '1' : '0')) === '1');
  const loc = useLocation(), links = useRef<HTMLDivElement>(null), ind = useRef<HTMLDivElement>(null);
  useEffect(() => { setOpen(false); document.getElementById('main')?.focus({ preventScroll: true }); window.scrollTo({ top: 0, behavior: 'instant' }) }, [loc.pathname]);
  // the marker slides to the page you are on
  useLayoutEffect(() => {
    const a = links.current?.querySelector<HTMLElement>('a.active'), i = ind.current; if (!i) return;
    i.style.opacity = a ? '1' : '0'; if (a) i.style.transform = `translateY(${a.offsetTop}px)`;
  }, [loc.pathname, rail, open]);
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false);
    addEventListener('keydown', esc); return () => removeEventListener('keydown', esc);
  }, [open]);
  const current = ITEMS.find(i => i.to === loc.pathname) ?? { label: 'Page not found', group: 'Droplet Intelligence' };
  useEffect(() => { document.title = `${current.label} · Droplet Intelligence` }, [current.label]);
  const flip = () => setRail(r => { localStorage.setItem('di-rail', r ? '0' : '1'); return !r });
  return (
    <div className={`shell${rail ? ' rail' : ''}`}>
      <a className="skip" href="#main">Skip to content</a>
      <nav className={`nav${open ? ' open' : ''}`} aria-label="Main">
        <NavLink to="/" className="brand" end aria-label="Droplet Intelligence 3.2, home"><Logo /><div><b>Droplet</b>{' '}<span>Intelligence 3.2</span></div></NavLink>
        <div className="nav-links" ref={links} onClick={e => (e.target as HTMLElement).closest('a') && setOpen(false)}>
          <div className="nav-ind" ref={ind} />
          {NAV.map(g => (
            <div className="nav-group" key={g.title}>
              <h2>{g.title}</h2>
              {g.items.map(i => <NavLink key={i.to} to={i.to} end={i.to === '/'} title={rail ? i.label : undefined} aria-label={i.label}><Icon name={i.icon} size={18} />{i.label}</NavLink>)}
            </div>
          ))}
        </div>
        <div className="nav-foot">
          <span>Data: Može et al., Data in Brief 61 (2025) 111697; Panjan et al. (2026).</span>
          <span>Parth Sharma · Thapar Institute</span>
        </div>
      </nav>
      {open && <div className="scrim" onClick={() => setOpen(false)} />}
      <div className="main">
        <header className="topbar">
          <button className="btn ghost icon menu-btn" aria-label="Open navigation" aria-expanded={open} onClick={() => setOpen(true)}><Icon name="menu" size={20} /></button>
          <button className="btn ghost icon rail-btn" aria-label={rail ? 'Expand the sidebar' : 'Collapse the sidebar'} aria-expanded={!rail} onClick={flip}><Icon name="rail" size={18} /></button>
          <span className="crumb"><span className="crumb-group">{current.group} / </span><strong>{current.label}</strong></span>
          <span className="spacer" />
          <ApiStatus />
          <button className="btn ghost icon" onClick={toggle} aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}><Icon name={theme === 'dark' ? 'sun' : 'moon'} size={17} /></button>
        </header>
        <main id="main" tabIndex={-1} className="content">
          <PageBoundary key={loc.pathname}><div className="page"><Suspense fallback={<div className="loading-page"><Loading label="Loading page" lines={5} /></div>}><Outlet /></Suspense></div></PageBoundary>
        </main>
        <footer className="foot">
          <span>Every number on these pages comes from the API, a result file or a model card.</span>
          <span>Measured, predicted and simulated values are labelled and never mixed.</span>
        </footer>
        <nav className="tabbar" aria-label="Quick">{TABBAR.map(([to, t]) => <NavLink key={to} to={to} end={to === '/'}><Icon name={ITEMS.find(i => i.to === to)!.icon} size={20} />{t}</NavLink>)}</nav>
      </div>
    </div>
  );
}

export function NotFound(): ReactNode {
  return <div className="empty"><h1>Page not found</h1><p><NavLink to="/">Back to the overview</NavLink></p></div>;
}
