export interface NavItem { to: string; label: string; icon: string; group: string; blurb: string }

const g = (group: string, items: Omit<NavItem, 'group'>[]) => ({ title: group, items: items.map(i => ({ ...i, group })) });

export const NAV = [
  g('Workspace', [
    { to: '/', label: 'Overview', icon: 'home', blurb: 'Backend health, models, datasets and evidence at a glance.' },
  ]),
  g('Predict', [
    { to: '/predict', label: 'Prediction lab', icon: 'predict', blurb: 'βmax with a calibrated 90% interval and a reliability check, for any of six models.' },
    { to: '/compare', label: 'Model comparison', icon: 'compare', blurb: 'The same impact through every model, side by side.' },
    { to: '/wettability', label: 'Wettability', icon: 'wet', blurb: 'Separate cross-substrate model that takes the advancing contact angle.' },
  ]),
  g('Surfaces', [
    { to: '/design', label: 'Surface design', icon: 'design', blurb: 'Rank measured surfaces, search designs across fluids, plan the next experiment.' },
    { to: '/sem', label: 'SEM lab', icon: 'sem', blurb: 'Measure the plateau fraction φ from an SEM image and inspect the texture mask.' },
  ]),
  g('Data and evidence', [
    { to: '/data', label: 'Data explorer', icon: 'data', blurb: 'Measured, held-out predicted and simulated datasets, kept apart.' },
    { to: '/research', label: 'Research centre', icon: 'research', blurb: 'Physics, methods, evidence and limits, loaded from result files.' },
    { to: '/phenomena', label: 'Phenomena', icon: 'phenomena', blurb: 'Which droplet phenomena have a model, how well tested, and why requests are refused.' },
  ]),
  g('Simulation and records', [
    { to: '/cfd', label: 'CFD workspace', icon: 'cfd', blurb: 'Basilisk VOF jobs where a solver is installed; saved sweep runs otherwise.' },
    { to: '/video', label: 'Video measurement', icon: 'video', blurb: 'Measure D₀, V and βmax from a backlit impact video in your browser.' },
    { to: '/runs', label: 'Run history', icon: 'runs', blurb: 'Every stored prediction, measurement and job, to reopen and compare.' },
  ]),
];
