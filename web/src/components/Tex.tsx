import katex from 'katex';
import 'katex/dist/katex.min.css';
import { useEffect, useRef } from 'react';

/** Display equation. KaTeX writes into its own node; `children` is always a literal from this repository, never API text. */
export function Tex({ children, label }: { children: string; label: string }) {
  const el = useRef<HTMLDivElement>(null);
  useEffect(() => { if (el.current) katex.render(children, el.current, { displayMode: true, throwOnError: false }) }, [children]);
  return <div className="eq" ref={el} role="math" aria-label={label} tabIndex={0} />;
}
