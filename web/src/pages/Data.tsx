import { useMemo, useState } from 'react';
import { api } from '../api/client';
import type { DatasetName, Row } from '../api/types';
import { Legend, Parity, XYChart } from '../charts/charts';
import { Pager, DataTable, cell, type Col } from '../components/DataTable';
import { Icon } from '../components/Icon';
import { Alert, Badge, Empty, ErrorBox, Loading, PageHead, Panel, Provenance, SelectField } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { download, fmt, pct, toCsv } from '../utils/format';

const KIND_TONE: Record<string, 'ok' | 'info' | 'sim'> = { measured: 'ok', 'predicted (held out)': 'info', simulated: 'sim' };
const GLY = ['0', '20', '60', '78', '91'];
const glyLabel = (g: string | number) => String(g) === '0' ? 'Water' : `${g} wt%`;

const COLS: Record<DatasetName, Col[]> = {
  moze: [{ key: 'row_id', label: 'Row', num: true }, { key: 'surface', label: 'Surface' }, { key: 'glycerol', label: 'Glycerol', fmt: v => glyLabel(v as number) },
    { key: 'D', label: 'D₀ mm', num: true, fmt: v => fmt((v as number) * 1000, 3) }, { key: 'V', label: 'V m/s', num: true }, { key: 'Re', label: 'Re', num: true },
    { key: 'We', label: 'We', num: true }, { key: 'phi', label: 'φ', num: true }, { key: 'beta', label: 'β measured', num: true }, { key: 'split', label: 'Split' }],
  panjan: [{ key: 'surface', label: 'Substrate' }, { key: 'fluid', label: 'Fluid' }, { key: 'D', label: 'D₀ mm', num: true, fmt: v => fmt((v as number) * 1000, 3) },
    { key: 'V', label: 'V m/s', num: true }, { key: 'Re', label: 'Re', num: true }, { key: 'We', label: 'We', num: true },
    { key: 'theta', label: 'θ adv °', num: true }, { key: 'theta_static', label: 'θ static °', num: true }, { key: 'beta', label: 'β measured', num: true }],
  loso: [{ key: 'row_id', label: 'Row', num: true }, { key: 'surface', label: 'Held-out surface' }, { key: 'gly', label: 'Glycerol', fmt: v => glyLabel(v as number) },
    { key: 'beta', label: 'β measured', num: true }, { key: 'beta_pred', label: 'β predicted', num: true },
    { key: 'lower', label: '90% lower', num: true }, { key: 'upper', label: '90% upper', num: true },
    { key: 'inside', label: 'Inside', fmt: (_, r) => (r.beta as number) >= (r.lower as number) && (r.beta as number) <= (r.upper as number) ? 'yes' : 'no' }],
  cfd: [{ key: 'gly', label: 'Glycerol', fmt: v => glyLabel(v as number) }, { key: 'V', label: 'V m/s', num: true }, { key: 'Re', label: 'Re', num: true }, { key: 'We', label: 'We', num: true },
    { key: 'theta', label: 'θ °', num: true }, { key: 'beta_cfd', label: 'β simulated', num: true }, { key: 't_max', label: 't_max (D₀/V)', num: true }],
};

export default function Data() {
  const cat = useQuery('datasets', s => api.datasets({ signal: s }));
  const [tab, setTab] = useState<DatasetName>('moze');
  const info = cat.data?.[tab];
  return (
    <>
      <PageHead eyebrow="Data and evidence" title="Data explorer">
        Four datasets, each in its own table: measurements, held-out model predictions and simulations are never mixed. Filters run on the API or on
        the rows it returns; CSV export gives exactly the filtered rows.
      </PageHead>
      {cat.error && <ErrorBox error={cat.error} what="Dataset catalogue" onRetry={cat.reload} />}
      <div className="grid g4" style={{ marginBottom: 16 }}>
        {(['moze', 'panjan', 'loso', 'cfd'] as DatasetName[]).map(k => {
          const d = cat.data?.[k];
          return (
            <button key={k} className="tile" style={{ textAlign: 'left', cursor: 'pointer', font: 'inherit', borderColor: tab === k ? 'var(--accent)' : undefined }} onClick={() => setTab(k)} aria-pressed={tab === k}>
              <h3>{{ moze: 'Može et al. 2025', panjan: 'Panjan et al. 2026', loso: 'Held-out predictions', cfd: 'CFD sweep' }[k]}</h3>
              {d ? <><Badge tone={KIND_TONE[d.kind] ?? 'muted'}>{d.kind}</Badge><p style={{ marginTop: 6 }}>{d.n_rows.toLocaleString('en-GB')} rows · {d.note}</p></> : cat.loading ? <Loading /> : null}
            </button>
          );
        })}
      </div>
      {info && <Alert tone={info.kind === 'simulated' ? 'sim' : 'info'} title={`${info.kind[0].toUpperCase()}${info.kind.slice(1)} data`}>
        <p>Source: {info.source}. {info.note}.</p>
        {info.settings && <p className="mono xs">Settings: {Object.entries(info.settings).map(([k, v]) => `${k} ${v}`).join(' · ')}</p>}
      </Alert>}
      <div style={{ marginTop: 16 }}>{tab === 'moze' ? <Moze /> : <Whole name={tab} />}</div>
    </>
  );
}

function Moze() {
  const surf = useQuery('surfaces', s => api.surfaces({ signal: s }));
  const [f, setF] = useState<{ surface: string; glycerol: string; split: string; sort: string; desc: boolean; page: number }>({ surface: '', glycerol: '', split: '', sort: 'row_id', desc: false, page: 1 });
  const per = 50;
  const q = { surface: f.surface || undefined, glycerol: f.glycerol === '' ? undefined : Number(f.glycerol), split: (f.split || undefined) as 'textured' | 'REF-H' | undefined, sort: f.sort, desc: f.desc, page: f.page, per_page: per };
  const d = useQuery(`data:${JSON.stringify(q)}`, s => api.data(q, { signal: s }));
  const [exporting, setExporting] = useState<string | null>(null);
  const set = (p: Partial<typeof f>) => setF(x => ({ ...x, page: 1, ...p }));
  const exportAll = async () => {
    setExporting('Exporting…');
    try {
      const all: Row[] = []; let page = 1;
      for (;;) { const r = await api.data({ ...q, page, per_page: 500 }); all.push(...r.data.rows); if (all.length >= r.data.total || !r.data.rows.length) break; page++ }
      download('moze2025_filtered.csv', toCsv(all)); setExporting(null);
    } catch (e) { setExporting(`Export failed: ${(e as Error).message}`) }
  };
  const total = d.data?.total ?? 0;
  return (
    <Panel title="Može et al. (2025) impacts" sub="GET /api/data · filtered, sorted and paged on the API"
      actions={<button className="btn sm" onClick={exportAll} disabled={!total || exporting === 'Exporting…'}><Icon name="download" size={14} />{exporting ?? `CSV (${total})`}</button>} flush>
      <div className="panel-b fields" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))' }}>
        <SelectField label="Surface" value={f.surface} onChange={surface => set({ surface })}><option value="">All surfaces</option>{Object.keys(surf.data ?? {}).map(n => <option key={n}>{n}</option>)}</SelectField>
        <SelectField label="Fluid" value={f.glycerol} onChange={glycerol => set({ glycerol })}><option value="">All fluids</option>{GLY.map(g => <option key={g} value={g}>{glyLabel(g)}</option>)}</SelectField>
        <SelectField label="Split" value={f.split} onChange={split => set({ split })}><option value="">Both</option><option value="textured">Textured (training)</option><option value="REF-H">Smooth plate REF-H (never trained)</option></SelectField>
        <SelectField label="Sort by" value={`${f.sort}:${f.desc}`} onChange={v => { const [sort, desc] = v.split(':'); set({ sort, desc: desc === 'true' }) }}>
          <option value="row_id:false">Original order</option><option value="beta:true">β measured, high first</option><option value="beta:false">β measured, low first</option>
          <option value="We:true">We, high first</option><option value="Re:true">Re, high first</option><option value="V:true">V, high first</option><option value="phi:false">φ, low first</option>
        </SelectField>
      </div>
      {d.error && <div className="panel-b"><ErrorBox error={d.error} what="Data" onRetry={d.reload} /></div>}
      {d.loading && !d.data && <div className="panel-b"><Loading lines={6} /></div>}
      {d.data && <div style={{ opacity: d.loading ? .55 : 1 }}>
        <div className="table-wrap"><table className="tbl"><caption className="sr-only">Može et al. impacts</caption>
          <thead><tr>{COLS.moze.map(c => <th key={c.key} className={c.num ? 'num' : undefined}>{c.label}</th>)}</tr></thead>
          <tbody>{d.data.rows.map(r => <tr key={r.row_id as number}>{COLS.moze.map(c => <td key={c.key} className={c.num ? 'num' : undefined}>{cell(r[c.key], c, r)}</td>)}</tr>)}</tbody>
        </table></div>
        {!d.data.rows.length && <Empty>No impacts match these filters.</Empty>}
        <Pager page={f.page} pages={Math.max(1, Math.ceil(total / per))} total={total} pageSize={per} onPage={page => setF(x => ({ ...x, page }))} />
      </div>}
      <div className="panel-b"><Provenance>Measurements by Može et al., University of Ljubljana: Data in Brief 61 (2025) 111697. φ here is the v2.1 geometry descriptor.</Provenance></div>
    </Panel>
  );
}

function Whole({ name }: { name: Exclude<DatasetName, 'moze'> }) {
  const d = useQuery(`dataset:${name}`, s => api.dataset(name, {}, { signal: s }));
  const [surface, setSurface] = useState(''); const [gly, setGly] = useState(''); const [text, setText] = useState('');
  const rows = useMemo(() => (d.data?.rows ?? []).filter(r =>
    (!surface || r.surface === surface) && (gly === '' || String(r.gly) === gly) &&
    (!text || Object.values(r).some(v => String(v).toLowerCase().includes(text.toLowerCase())))), [d.data, surface, gly, text]);
  const surfaces = useMemo(() => [...new Set((d.data?.rows ?? []).map(r => r.surface).filter(Boolean) as string[])].sort(), [d.data]);
  const glys = useMemo(() => [...new Set((d.data?.rows ?? []).map(r => r.gly).filter(x => x !== null && x !== undefined).map(String))].sort((a, b) => +a - +b), [d.data]);
  const cover = name === 'loso' && rows.length ? rows.filter(r => (r.beta as number) >= (r.lower as number) && (r.beta as number) <= (r.upper as number)).length / rows.length : null;
  return (
    <div className="stack">
      <Panel title={d.data ? `${d.data.source}` : 'Loading'} sub={`GET /api/data/${name}`} flush
        actions={<button className="btn sm" disabled={!rows.length} onClick={() => download(`${name}_filtered.csv`, toCsv(rows))}><Icon name="download" size={14} />CSV ({rows.length})</button>}>
        <div className="panel-b fields" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))' }}>
          {surfaces.length > 0 && <SelectField label="Surface" value={surface} onChange={setSurface}><option value="">All</option>{surfaces.map(s => <option key={s}>{s}</option>)}</SelectField>}
          {glys.length > 0 && <SelectField label="Glycerol family" value={gly} onChange={setGly}><option value="">All</option>{glys.map(g => <option key={g} value={g}>{glyLabel(g)}</option>)}</SelectField>}
          <div className="field"><label htmlFor="q">Search</label><input id="q" className="input" value={text} onChange={e => setText(e.target.value)} placeholder="any value, e.g. ethanol" /></div>
        </div>
        {d.error && <div className="panel-b"><ErrorBox error={d.error} what="Dataset" onRetry={d.reload} /></div>}
        {d.loading && <div className="panel-b"><Loading lines={6} /></div>}
        {d.data && <DataTable key={name + surface + gly + text} rows={rows} cols={COLS[name]} caption={d.data.source} />}
      </Panel>
      {d.data && name === 'loso' && rows.length > 0 && (
        <Panel title="Measured against held-out prediction" sub={`${rows.length} impacts · ${pct(cover, 1)} inside their 90% interval (computed from these rows)`}>
          <Parity ariaLabel="Measured against predicted beta max on held-out surfaces" xLabel="β predicted (surface held out)" yLabel="β measured"
            pts={rows.map(r => ({ x: r.beta_pred as number, y: r.beta as number, color: r.surface === 'REF-H' ? 'var(--warn)' : 'var(--accent)' }))} />
          <Legend items={[{ label: 'Textured surfaces (leave one surface out)', color: 'var(--accent)' }, { label: 'REF-H smooth plate (stress test)', color: 'var(--warn)' }]} />
        </Panel>
      )}
      {d.data && name === 'cfd' && rows.length > 0 && (
        <Panel title="Simulated β_max against We" sub="Simulation only · never mixed with measurements">
          <XYChart ariaLabel="Simulated beta max against Weber number" xLabel="We" yLabel="β simulated" logX
            points={rows.map(r => ({ x: r.We as number, y: r.beta_cfd as number, r: 3.5, color: 'var(--sim)', label: `θ ${r.theta}°` }))} />
        </Panel>
      )}
    </div>
  );
}
