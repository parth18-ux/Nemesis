"""Shared physical description of a liquid (the "fluid card"), used by every phenomenon model.

A card holds density, surface tension, a shear-viscosity law and, separately, elasticity (relaxation time). Every value carries
its provenance: measured (by us), published (in the source paper or dataset), inferred (derived here, with the rule stated) or
unavailable. Rheological behaviour is never a label: it is computed from the viscosity law and the relaxation time, so a fluid
is shear-thinning because its viscosity falls with shear rate in the range that matters, not because someone tagged it.
Different constitutive laws stay different classes; nothing is forced into one model."""
from dataclasses import dataclass, field

import numpy as np

SOURCES = ('measured', 'published', 'digitised', 'inferred', 'simulated', 'unavailable')

@dataclass(frozen=True)
class Q:
    """A property value with unit and provenance. value is None exactly when source == 'unavailable'."""
    value: float | None
    unit: str
    source: str = 'published'
    ref: str = ''
    unc: float | None = None   # standard uncertainty in the same unit, when the source gives one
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
class HerschelBulkley:
    tau_y: Q; K: Q; n: Q   # stress = tau_y + K g^n above yield; apparent viscosity tau_y/g + K g^(n-1)
    def viscosity(self, g):
        g = np.asarray(g, float); return self.tau_y.value / g + self.K.value * g ** (self.n.value - 1)

@dataclass(frozen=True)
class Tabulated:
    """A measured flow curve (steady rheometry), interpolated in log-log. Outside the measured range the end values are held,
    and behaviour() only looks inside the range."""
    g: tuple; mu: tuple; source: str = 'published'; ref: str = ''
    def __post_init__(self): assert self.source in SOURCES and len(self.g) == len(self.mu) >= 2, (self.source, len(self.g))
    def viscosity(self, g): return np.exp(np.interp(np.log(np.asarray(g, float)), np.log(self.g), np.log(self.mu)))
    def dst(self):
        """Discontinuous shear thickening: on the branch above the viscosity minimum, the fitted d ln mu / d ln g reaches 1
        (stress rising at least as g^2; criterion of Brown and Jaeger 2014). A slope fitted over the branch, so one noisy step
        cannot trigger it."""
        g, mu = np.log(self.g), np.log(self.mu); k = int(np.argmin(mu))
        return bool(len(g) - k >= 3 and np.polyfit(g[k:], mu[k:], 1)[0] >= 1)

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
        sh = self.shear
        ok = {'rho': self.rho.value is not None, 'sigma': self.sigma.value is not None, 'tau': self.tau.value is not None,
              'shear': isinstance(sh, Tabulated) or all(getattr(sh, k).value is not None for k in sh.__dataclass_fields__)}
        return all(ok[p] for p in props)

    def behaviour(self, g_range=(1e1, 1e5), tol=.05):
        """Rheological behaviour computed from the card. Shear part from the local power-law index d ln mu / d ln g over
        g_range (default spans drop impact and coalescence shear rates); 'unknown' if the curve is not available."""
        thickens = False
        if isinstance(self.shear, Newtonian): shear = 'newtonian'     # the constitutive law itself is constant viscosity
        elif isinstance(self.shear, ZeroShearOnly) or not self.known('shear'): shear = 'unknown'
        else:
            if isinstance(self.shear, Tabulated): g_range = (max(g_range[0], min(self.shear.g)), min(g_range[1], max(self.shear.g)))
            g = np.logspace(*np.log10(g_range), 60); n = 1 + np.gradient(np.log(self.shear.viscosity(g)), np.log(g))
            shear = 'shear_thinning' if n.min() < 1 - tol else 'shear_thickening' if n.max() > 1 + tol else 'newtonian'
            thickens = bool(n.max() > 1 + tol)   # a curve can thin and then thicken (dense suspensions); keep both
        if isinstance(self.shear, HerschelBulkley) and self.known('shear'):   # the yield term would read as thinning; use n
            n = self.shear.n.value; shear = 'shear_thinning' if n < 1 - tol else 'shear_thickening' if n > 1 + tol else 'newtonian'
        elastic = None if self.tau.value is None else bool(self.tau.value > 0)
        yields = isinstance(self.shear, HerschelBulkley) and self.known('shear') and self.shear.tau_y.value > 0
        dst = self.shear.dst() if isinstance(self.shear, Tabulated) else None   # analytic laws cannot represent DST
        return {'shear': shear, 'thickens': thickens, 'viscoelastic': elastic, 'yield_stress': yields, 'dst': dst}

    def rheology(self):
        """Set of rheology classes this fluid belongs to (used by the registry router)."""
        b = self.behaviour(); out = {b['shear']} - {'unknown'}
        if b['thickens']: out.add('shear_thickening')
        if b['viscoelastic']: out.add('viscoelastic')
        if b['yield_stress']: out.add('yield_stress')
        if b['dst']: out.add('discontinuous_thickening')
        return out

    def newtonian_mu(self):
        """Viscosity for models that are only defined for a rate-independent viscosity. Raises for any shear-dependent law,
        so no non-Newtonian fluid is silently evaluated at an arbitrary shear rate."""
        if isinstance(self.shear, Newtonian) and self.shear.mu.value is not None: return self.shear.mu.value
        raise ValueError(f'{self.name}: viscosity depends on shear rate ({type(self.shear).__name__}); this model needs a Newtonian liquid')

    def mu_reference(self):
        """Rate-independent reference viscosity for range checks: Newtonian mu or the zero-shear mu0; None otherwise."""
        sh = self.shear
        if isinstance(sh, Newtonian): return sh.mu.value
        if isinstance(sh, ZeroShearOnly | Carreau | Cross): return sh.mu0.value
        return None

    def groups(self, D, U):
        """Impact groups for a drop of diameter D (m) at speed U (m/s). Newtonian: the viscosity. Otherwise the viscosity at the
        impact's own characteristic shear rate, solved from the card (Mobaseri et al. 2025, di3.rheo_impact); never a fixed rate."""
        r, s = self.rho.value, self.sigma.value
        if isinstance(self.shear, Newtonian): g, mu = None, self.newtonian_mu()
        else:
            from .rheo_impact import characteristic
            c = characteristic(self, D, U); g, mu = c['shear_rate'], c['mu_c']
        out = {'shear_rate': g, 'mu_eff': mu, 'Re': r * U * D / mu, 'We': r * U ** 2 * D / s, 'Oh': mu / np.sqrt(r * s * D)}
        if self.tau.value is not None and g is not None: out |= {'Wi': self.tau.value * g, 'De': self.tau.value * U / D}
        return out

    def card(self):
        q = _qdict
        sh = ({'points': len(self.shear.g), 'source': self.shear.source, 'ref': self.shear.ref} if isinstance(self.shear, Tabulated)
              else {k: q(getattr(self.shear, k)) for k in self.shear.__dataclass_fields__})
        return {'name': self.name, 'family': self.family, 'ref': self.ref, 'rho': q(self.rho), 'sigma': q(self.sigma),
                'shear_law': type(self.shear).__name__, 'shear': sh, 'tau': q(self.tau), 'behaviour': self.behaviour(), 'rheology': sorted(self.rheology())}

def _qdict(x): return {'value': x.value, 'unit': x.unit, 'source': x.source, 'ref': x.ref, 'unc': x.unc}

@dataclass(frozen=True)
class Wetting:
    """Contact angles of one liquid on one surface. Angles belong to the pair, not to the liquid."""
    liquid: str
    surface: str
    theta_adv: Q
    theta_rec: Q = field(default_factory=lambda: NA('deg', 'not reported'))
    theta_static: Q = field(default_factory=lambda: NA('deg', 'not reported'))
    def __post_init__(self):
        a, r = self.theta_adv.value, self.theta_rec.value
        if any(x is not None and not 0 <= x <= 180 for x in (a, r, self.theta_static.value)): raise ValueError('contact angles must lie between 0 and 180 deg')
        if None not in (a, r) and r > a: raise ValueError('the receding angle must not exceed the advancing angle')
    def hysteresis(self):
        return None if None in (self.theta_adv.value, self.theta_rec.value) else self.theta_adv.value - self.theta_rec.value

def wetting_catalogue():
    from .external import panjan
    ref = 'Panjan 2026 dataset (Mendeley 10.17632/z3kdfnkjx2.1)'
    p = panjan().groupby(['fluid', 'surface'])[['theta', 'theta_static']].first()
    out = [Wetting(f'panjan:{f}', s, Q(r.theta, 'deg', 'published', ref), theta_static=Q(r.theta_static, 'deg', 'published', ref)) for (f, s), r in p.iterrows()]
    rr = 'Rostami and Auernhammer 2025 (water on the silanised glass; per-liquid angles not given)'
    out.append(Wetting('rostami:Water', 'silanised glass', Q(105., 'deg', 'published', rr), Q(80., 'deg', 'published', rr), Q(90., 'deg', 'published', rr)))
    return out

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
                         ZeroShearOnly(Q(eta0, 'Pa s', 'published', ref + ' (Cross fit eta0; full curve only in an Origin file)', unc=5e-4)),
                         Q(tau, 's', 'published', ref + ' (tau_ve; 3% 1M value inconsistent with Ec, see C2)'), ref))
    return out


def ranges(cards):
    """Fluid property ranges (mu at zero shear, sigma, rho) of the fluids in each dataset: the validated fluid domain of each model."""
    pre = {'moze2025': 'moze:', 'panjan2026': 'panjan:', 'xie2025': 'xie:', 'rostami2025': 'rostami:'}; out = {}
    for k, p in pre.items():
        fs = [f for f in cards if f.name.startswith(p) and f.known('rho', 'sigma', 'shear') and f.mu_reference() is not None]
        if fs: out[k] = {q: (min(v), max(v)) for q, v in {'mu': [f.mu_reference() for f in fs], 'sigma': [f.sigma.value for f in fs],
                                                          'rho': [f.rho.value for f in fs]}.items()}
    return out

def run():
    """Write experiments/fluids/catalogue.json: every fluid card plus what each phenomenon model can do with it."""
    import json

    from . import EXP, registry
    out = EXP / 'fluids'; out.mkdir(parents=True, exist_ok=True); fs = catalogue(); rg = ranges(fs)
    cards = [f.card() | {'support': registry.support(f, rg)} for f in fs]
    q = _qdict
    wet = [{'liquid': w.liquid, 'surface': w.surface, 'theta_adv': q(w.theta_adv), 'theta_rec': q(w.theta_rec), 'theta_static': q(w.theta_static),
            'hysteresis_deg': w.hysteresis()} for w in wetting_catalogue()]
    (out / 'catalogue.json').write_text(json.dumps({'ranges': rg, 'fluids': cards, 'wetting': wet}, indent=1, default=float)); return cards

if __name__ == '__main__':
    for c in run(): print(c['name'], c['rheology'], {k: v['level'] for k, v in c['support'].items() if v['ok']})
