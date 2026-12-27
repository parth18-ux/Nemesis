// Small stroke icon set (24 px grid), drawn for this app.
const P: Record<string, string> = {
  home: 'M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z',
  predict: 'M12 3s-6 7.5-6 11.5a6 6 0 0 0 12 0C18 10.5 12 3 12 3z',
  physics: 'M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM2 20h20M5 17c3-3 11-3 14 0M12 12v2',
  validation: 'M4 4v16h16M7 17L19 6M9 9h.01M12 15h.01M15 12h.01M16 7h.01',
  dashboard: 'M3 3h8v10H3zM13 3h8v6h-8zM13 11h8v10h-8zM3 15h8v6H3z',
  play: 'M7 4l13 8-13 8z',
  pause: 'M8 4v16M16 4v16',
  copy: 'M9 9h11v11H9zM5 15H4V4h11v1',
  compare: 'M4 20V10M10 20V4M16 20v-8M22 20H2',
  design: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 17h6M17 14v6',
  wet: 'M2 18h20M6 18a6 6 0 0 1 12 0M12 6v3',
  sem: 'M4 4h16v16H4zM4 9h16M9 4v16M14 14l3 3',
  data: 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3',
  research: 'M4 19V5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2zm0 0a2 2 0 0 0 2 2h12M8 7h6M8 11h6',
  phenomena: 'M12 2l9 5v10l-9 5-9-5V7zM12 22V12M21 7l-9 5-9-5',
  cfd: 'M3 12h4l3-8 4 16 3-8h4',
  runs: 'M12 7v5l3 2M21 12a9 9 0 1 1-3-6.7M21 4v5h-5',
  video: 'M3 6h12v12H3zM15 10l6-3v10l-6-3',
  info: 'M12 8h.01M11 12h1v5h1M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18z',
  warn: 'M12 9v4M12 17h.01M10.3 3.9L2.2 18a2 2 0 0 0 1.7 3h16.2a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z',
  bad: 'M12 8v5M12 16h.01M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18z',
  ok: 'M5 12l5 5L20 7',
  sim: 'M4 17l4-4 3 3 6-7 3 3M4 21h16',
  rail: 'M3 4h18v16H3zM9 4v16',
  replay: 'M3 12a9 9 0 1 0 3-6.7M3 4v5h5',
  arrow: 'M4 12h16M14 6l6 6-6 6',
  menu: 'M4 6h16M4 12h16M4 18h16',
  sun: 'M12 4V2M12 22v-2M4 12H2M22 12h-2M5.6 5.6L4.2 4.2M19.8 19.8l-1.4-1.4M5.6 18.4l-1.4 1.4M19.8 4.2l-1.4 1.4M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10z',
  moon: 'M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z',
  download: 'M12 3v12M7 10l5 5 5-5M4 21h16',
  refresh: 'M21 12a9 9 0 1 1-2.6-6.4M21 3v6h-6',
  upload: 'M12 21V9M7 14l5-5 5 5M4 3h16',
};

export function Icon({ name, size = 16, title }: { name: keyof typeof P | string; size?: number; title?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round"
      aria-hidden={title ? undefined : true} role={title ? 'img' : undefined} aria-label={title}>
      <path d={P[name] ?? P.info} />
    </svg>
  );
}

export function Logo({ size = 30 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <path d="M16 2.5s-7.4 8.6-7.4 13.4a7.4 7.4 0 0 0 14.8 0C23.4 11.1 16 2.5 16 2.5z" fill="var(--accent)" />
      <path d="M2 28.5h28" stroke="var(--electric)" strokeWidth="2.4" />
    </svg>
  );
}
