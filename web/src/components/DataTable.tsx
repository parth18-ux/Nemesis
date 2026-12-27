import { useMemo, useState, type ReactNode } from 'react';
import type { Row } from '../api/types';
import { sig } from '../utils/format';

export interface Col { key: string; label: string; num?: boolean; fmt?: (v: Row[string], r: Row) => ReactNode; wrap?: boolean }

export function cell(v: Row[string], c: Col, r: Row) {
  if (c.fmt) return c.fmt(v, r);
  if (v === null || v === undefined) return '–';
  return typeof v === 'number' ? sig(v, 4) : String(v);
}

/** Client-side sorted, paged table (the API returns whole datasets of at most a few thousand rows). */
export function DataTable({ rows, cols, pageSize = 25, caption }: { rows: Row[]; cols: Col[]; pageSize?: number; caption: string }) {
  const [sort, setSort] = useState<{ k: string; desc: boolean } | null>(null);
  const [page, setPage] = useState(1);
  const sorted = useMemo(() => {
    if (!sort) return rows;
    const s = [...rows].sort((a, b) => {
      const x = a[sort.k], y = b[sort.k];
      if (x === y) return 0; if (x === null) return 1; if (y === null) return -1;
      return (x < y ? -1 : 1) * (sort.desc ? -1 : 1);
    });
    return s;
  }, [rows, sort]);
  const pages = Math.max(1, Math.ceil(sorted.length / pageSize)), p = Math.min(page, pages);
  const view = sorted.slice((p - 1) * pageSize, p * pageSize);
  return (
    <>
      <div tabIndex={0} className="table-wrap">
        <table className="tbl">
          <caption className="sr-only">{caption}</caption>
          <thead><tr>{cols.map(c => (
            <th key={c.key} className={c.num ? 'num' : undefined} aria-sort={sort?.k === c.key ? (sort.desc ? 'descending' : 'ascending') : 'none'}>
              <button onClick={() => { setSort(s => s?.k === c.key ? { k: c.key, desc: !s.desc } : { k: c.key, desc: false }); setPage(1) }}>
                {c.label}{sort?.k === c.key ? (sort.desc ? ' ↓' : ' ↑') : ''}</button>
            </th>))}</tr></thead>
          <tbody>{view.map((r, i) => <tr key={i}>{cols.map(c => <td key={c.key} className={c.num ? 'num' : c.wrap ? 'wrap' : undefined}>{cell(r[c.key], c, r)}</td>)}</tr>)}</tbody>
        </table>
      </div>
      <Pager page={p} pages={pages} total={sorted.length} pageSize={pageSize} onPage={setPage} />
    </>
  );
}

export function Pager({ page, pages, total, pageSize, onPage }: { page: number; pages: number; total: number; pageSize: number; onPage: (p: number) => void }) {
  return (
    <div className="pager">
      <span>{total ? `${(page - 1) * pageSize + 1} to ${Math.min(page * pageSize, total)} of ${total.toLocaleString('en-GB')} rows` : 'No rows'}</span>
      <span className="row">
        <button className="btn sm" disabled={page <= 1} onClick={() => onPage(page - 1)}>Previous</button>
        <span className="mono xs">page {page} / {pages}</span>
        <button className="btn sm" disabled={page >= pages} onClick={() => onPage(page + 1)}>Next</button>
      </span>
    </div>
  );
}
