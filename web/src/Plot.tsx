import { useEffect, useRef } from 'react'
import Plotly from 'plotly.js-dist-min'

// Thin wrapper: one Plotly chart that redraws when data or layout change. Colours follow the CSS tokens.
export default function Plot({ data, layout, label }: { data: object[]; layout?: object; label: string }) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const el = ref.current; if (!el) return
    const css = getComputedStyle(document.documentElement)
    const ink = css.getPropertyValue('--muted').trim() || '#5b6676', line = css.getPropertyValue('--line').trim() || '#dfe3ea'
    const axis = { gridcolor: line, linecolor: line, zerolinecolor: line, tickfont: { color: ink }, title: { font: { color: ink } } }
    Plotly.react(el, data, {
      margin: { l: 56, r: 16, t: 16, b: 64 }, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
      font: { family: 'system-ui, sans-serif', size: 12, color: ink }, hovermode: 'x unified', showlegend: true,
      legend: { orientation: 'h', y: -0.3 }, ...layout,
      xaxis: { ...axis, ...(layout as { xaxis?: object })?.xaxis }, yaxis: { ...axis, ...(layout as { yaxis?: object })?.yaxis },
    }, { displayModeBar: false, responsive: true })
    return () => Plotly.purge(el)
  }, [data, layout])
  return <div ref={ref} role="img" aria-label={label} style={{ width: '100%', height: 320 }} />
}
