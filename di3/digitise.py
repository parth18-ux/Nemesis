"""Digitise scatter markers from a VECTOR figure (PDF) without image processing: every marker is a drawing path, so its
centre, shape, fill and colour are read exactly; axes are calibrated from the tick marks. The values are still DIGITISED
(they come from a figure, not from the authors' data files) and are labelled so wherever they are stored.

Uncertainty of a position: the marker centre is the centre of its bounding box. For triangles the plotted point may be the
centroid instead, an offset of at most 1/6 of the marker height (about 0.6 pt here); reported per figure as an error in log10.
Needs pymupdf (pip install pymupdf), only to re-run the extraction; the stored CSV does not need it."""
import numpy as np

GREY = (0.15, 0.15, 0.15)   # axis and tick colour of MATLAB exports

def _points(d):
    return np.array([(p.x, p.y) for i in d['items'] for p in (i[1:] if i[0] != 're' else (i[1].tl, i[1].br)) if hasattr(p, 'x')])

def _shape(kind, pts, w, h):
    if kind == 'll':
        return '+' if abs(pts[0, 0] - pts[1, 0]) < .01 or abs(pts[0, 1] - pts[1, 1]) < .01 else 'x'
    if kind == 'lll':
        u = np.unique(pts.round(2), axis=0); xs, ys = u[:, 0], u[:, 1]
        if np.ptp(ys) < np.ptp(xs): return 'tri_down' if (ys == ys.max()).sum() == 1 else 'tri_up'
        return 'tri_right' if (xs == xs.max()).sum() == 1 else 'tri_left'
    return {'cccc': 'circle', 'cccccccc': 'circle_open', 're': 'square', 'llllllllllll': 'star12',
            'llllllllll': 'star10'}.get(kind, 'square' if kind == 'llll' and abs(w - h) < .05 else 'diamond' if kind == 'llll' else None)

def markers(pdf):
    """Unique markers: (shape, filled, rgb, x, y) in PDF points (y down). Open markers are drawn twice; duplicates dropped."""
    import pymupdf
    out = set()
    for d in pymupdf.open(pdf)[0].get_drawings():
        pts = _points(d)
        if not len(pts): continue
        w, h = np.ptp(pts[:, 0]), np.ptp(pts[:, 1])
        col = d.get('fill') if d['type'] != 's' else d.get('color')
        if not (1.9 <= max(w, h) <= 6.5) or col is None: continue
        col = tuple(round(c, 2) for c in col)
        kind = ''.join(i[0] for i in d['items']); shape = _shape(kind, pts, w, h)
        if col in (GREY, (1., 1., 1.)) or shape is None: continue
        filled = d['type'] != 's' and shape != 'circle_open'
        out.add((shape.replace('_open', ''), filled, col, round(float(pts[:, 0].min() + w / 2), 3), round(float(pts[:, 1].min() + h / 2), 3)))
    return sorted(out)

def log_axis(p0, v0, p1, v1):
    """Map a PDF coordinate to a value on a log axis through two calibrated ticks (p0 -> v0, p1 -> v1)."""
    b = (np.log10(v1) - np.log10(v0)) / (p1 - p0)
    return lambda p: 10 ** (np.log10(v0) + b * (np.asarray(p, float) - p0))
