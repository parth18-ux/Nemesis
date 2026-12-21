"""Shared physical description of a liquid (the "fluid card"), used by every phenomenon model.

A card holds density, surface tension, a shear-viscosity law and, separately, elasticity (relaxation time). Every value carries
its provenance: measured (by us), published (in the source paper or dataset), inferred (derived here, with the rule stated) or
unavailable. Rheological behaviour is never a label: it is computed from the viscosity law and the relaxation time, so a fluid
is shear-thinning because its viscosity falls with shear rate in the range that matters, not because someone tagged it.
Different constitutive laws stay different classes; nothing is forced into one model."""
from dataclasses import dataclass, field

import numpy as np

SOURCES = ('measured', 'published', 'inferred', 'unavailable')

@dataclass(frozen=True)
class Q:
    """A property value with unit and provenance. value is None exactly when source == 'unavailable'."""
    value: float | None
    unit: str
    source: str = 'published'
    ref: str = ''
    def __post_init__(self):
        assert self.source in SOURCES, self.source
        assert (self.value is None) == (self.source == 'unavailable'), 'unavailable <=> no value'

NA = lambda unit, why='': Q(None, unit, 'unavailable', why)

# ---- shear viscosity laws, mu(gamma_dot) in Pa s
@dataclass(frozen=True)
class Newtonian:
    mu: Q
    def viscosity(self, g): return np.full_like(np.asarray(g, float), self.mu.value)

@dataclass(frozen=True)
class PowerLaw:
    K: Q; n: Q   # mu = K g^(n-1)
    def viscosity(self, g): return self.K.value * np.asarray(g, float) ** (self.n.value - 1)

@dataclass(frozen=True)
class Carreau:
    mu0: Q; mu_inf: Q; lam: Q; n: Q   # mu = mu_inf + (mu0 - mu_inf) (1 + (lam g)^2)^((n-1)/2); n > 1 thickens
    def viscosity(self, g):
        g = np.asarray(g, float); return self.mu_inf.value + (self.mu0.value - self.mu_inf.value) * (1 + (self.lam.value * g) ** 2) ** ((self.n.value - 1) / 2)

@dataclass(frozen=True)
class Cross:
    mu0: Q; mu_inf: Q; lam: Q; m: Q   # mu = mu_inf + (mu0 - mu_inf) / (1 + (lam g)^m)
    def viscosity(self, g):
        g = np.asarray(g, float); return self.mu_inf.value + (self.mu0.value - self.mu_inf.value) / (1 + (self.lam.value * g) ** self.m.value)

@dataclass(frozen=True)
class ZeroShearOnly:
    """Only the zero-shear viscosity is known; the curve is unavailable. Treated as constant, and flagged as such."""
    mu0: Q
    def viscosity(self, g): return np.full_like(np.asarray(g, float), self.mu0.value)

@dataclass(frozen=True)
class Fluid:
    name: str
    family: str
    rho: Q
    sigma: Q
    shear: object
    tau: Q = field(default_factory=lambda: NA('s', 'not reported'))   # relaxation time (elasticity), separate from shear law
    ref: str = ''

    def known(self, *props):
        """True when every named property (rho, sigma, shear, tau) has a value."""
        ok = {'rho': self.rho.value is not None, 'sigma': self.sigma.value is not None, 'tau': self.tau.value is not None,
              'shear': all(getattr(self.shear, k).value is not None for k in self.shear.__dataclass_fields__)}
        return all(ok[p] for p in props)

    def behaviour(self, g_range=(1e1, 1e5), tol=.05):
        """Rheological behaviour computed from the card. Shear part from the local power-law index d ln mu / d ln g over
        g_range (default spans drop impact and coalescence shear rates); 'unknown' if the curve is not available."""
        if isinstance(self.shear, Newtonian): shear = 'newtonian'     # the constitutive law itself is constant viscosity
        elif isinstance(self.shear, ZeroShearOnly) or not self.known('shear'): shear = 'unknown'
        else:
            g = np.logspace(*np.log10(g_range), 60); n = 1 + np.gradient(np.log(self.shear.viscosity(g)), np.log(g))
            shear = 'shear_thinning' if n.min() < 1 - tol else 'shear_thickening' if n.max() > 1 + tol else 'newtonian'
        elastic = None if self.tau.value is None else bool(self.tau.value > 0)
        return {'shear': shear, 'viscoelastic': elastic}

    def rheology(self):
        """Set of rheology classes this fluid belongs to (used by the registry router)."""
        b = self.behaviour(); out = {b['shear']} - {'unknown'}
        if b['viscoelastic']: out.add('viscoelastic')
        return out

    def groups(self, D, U):
        """Dimensionless groups for a drop of diameter D (m) at speed U (m/s), with viscosity at the characteristic shear rate U/D."""
        g = U / D; mu = float(self.shear.viscosity(g)); r, s = self.rho.value, self.sigma.value
        out = {'shear_rate': g, 'mu_eff': mu, 'Re': r * U * D / mu, 'We': r * U ** 2 * D / s, 'Oh': mu / np.sqrt(r * s * D)}
        if self.tau.value is not None: out |= {'De': self.tau.value * U / D, 'Ec': s * self.tau.value / (mu * D / 2)}
        return out

    def card(self):
        q = lambda x: {'value': x.value, 'unit': x.unit, 'source': x.source, 'ref': x.ref}
        sh = {k: q(getattr(self.shear, k)) for k in self.shear.__dataclass_fields__}
        return {'name': self.name, 'family': self.family, 'ref': self.ref, 'rho': q(self.rho), 'sigma': q(self.sigma),
                'shear_law': type(self.shear).__name__, 'shear': sh, 'tau': q(self.tau), 'behaviour': self.behaviour(), 'rheology': sorted(self.rheology())}

# ---- catalogue of the fluids in the repository's datasets (values copied from the sources, never typed from memory)
def _newt(name, family, rho, mu, sigma, ref, src='published'):
    return Fluid(name, family, Q(rho, 'kg/m3', src, ref), Q(sigma, 'N/m', src, ref), Newtonian(Q(mu, 'Pa s', src, ref)), Q(0., 's', 'inferred', 'Newtonian liquid'), ref)

def catalogue():
    from .coalescence import FLUID as XIE
    from .external import panjan
    from .fluid_transfer import FAMILY
    from .visco import NEWTONIAN as RN
    from .visco import PAPER as RP
    out = []
    p = panjan().groupby('fluid')[['rho', 'mu', 'sigma']].first()
    for f, r in p.iterrows(): out.append(_newt(f'panjan:{f}', FAMILY[f], r.rho, r.mu, r.sigma, 'Panjan 2026 dataset (Mendeley 10.17632/z3kdfnkjx2.1)'))
    from .engine import data
    t, _ = data(); m = t.groupby('gly')[['rho', 'mu', 'sigma']].mean()   # Moze lists properties per impact; mean per fluid
    for g, r in m.iterrows():
        out.append(_newt(f'moze:gly{int(g)}', 'water' if g == 0 else 'polyol', r.rho, r.mu, r.sigma, 'Moze 2025 dataset (mean of listed values)', 'published'))
    for cst, (mu, s, rho) in XIE.items():
        out.append(_newt(f'xie:{cst}cSt', 'water' if cst == 1 else 'silicone oil', rho, mu, s, 'Xie 2025, authors\' MATLAB code'))
    ref = 'Rostami and Auernhammer 2025, Tables I and II'
    for n in RN:
        out.append(Fluid(f'rostami:{n}', 'water' if n == 'Water' else 'polyol', NA('kg/m3', 'not in the processed files'), NA('N/m', 'not stated in the paper'),
                         Newtonian(NA('Pa s', 'not in the processed files')), Q(0., 's', 'inferred', 'Newtonian liquid'), ref))
    for n, (eta0, tau, _ec) in RP.items():
        out.append(Fluid(f'rostami:PEO {n}', 'polymer solution', NA('kg/m3', 'not stated'), NA('N/m', 'not stated (sigma/d only via Ec)'),
                         ZeroShearOnly(Q(eta0, 'Pa s', 'published', ref + ' (Cross fit eta0; full curve only in an Origin file)')),
                         Q(tau, 's', 'published', ref + ' (tau_ve; 3% 1M value inconsistent with Ec, see C2)'), ref))
    return out


def ranges(cards):
    """Fluid property ranges (mu at zero shear, sigma, rho) of the fluids in each dataset: the validated fluid domain of each model."""
    pre = {'moze2025': 'moze:', 'panjan2026': 'panjan:', 'xie2025': 'xie:', 'rostami2025': 'rostami:'}; out = {}
    for k, p in pre.items():
        fs = [f for f in cards if f.name.startswith(p) and f.known('rho', 'sigma', 'shear')]
        if fs: out[k] = {q: (min(v), max(v)) for q, v in {'mu': [float(f.shear.viscosity(1.)) for f in fs], 'sigma': [f.sigma.value for f in fs],
                                                          'rho': [f.rho.value for f in fs]}.items()}
    return out

def run():
    """Write experiments/fluids/catalogue.json: every fluid card plus what each phenomenon model can do with it."""
    import json

    from . import EXP, registry
    out = EXP / 'fluids'; out.mkdir(parents=True, exist_ok=True); fs = catalogue(); rg = ranges(fs)
    cards = [f.card() | {'support': registry.support(f, rg)} for f in fs]
    (out / 'catalogue.json').write_text(json.dumps({'ranges': rg, 'fluids': cards}, indent=1, default=float)); return cards

if __name__ == '__main__':
    for c in run(): print(c['name'], c['rheology'], {k: v['level'] for k, v in c['support'].items() if v['ok']})
