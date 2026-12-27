export interface NavItem { to: string; label: string; icon: string; group: string; blurb: string; /** micrograph behind the page title: public/sem/<sem>.jpg */ sem: string }

const g = (group: string, items: Omit<NavItem, 'group'>[]) => ({ title: group, items: items.map(i => ({ ...i, group })) });

export const NAV = [
  g('Workspace', [
    { to: '/', label: 'Overview', icon: 'home', blurb: 'Backend health, models, datasets and evidence at a glance.', sem: 'D200_43' },
  ]),
  g('Laboratories', [
    { to: '/physics', label: 'Droplet physics lab', icon: 'physics', blurb: 'Watch an impact phase by phase, with what is measured, predicted and only drawn kept apart.', sem: 'D400_100' },
    { to: '/predict', label: 'Prediction lab', icon: 'predict', blurb: 'βmax with a calibrated 90% interval and a reliability check, for any of six models.', sem: 'S400_100' },
    { to: '/validation', label: 'Experimental validation', icon: 'validation', blurb: 'Predicted against measured on unseen surfaces, unseen fluids, both at once and other datasets.', sem: 'D100_100' },
    { to: '/dashboard', label: 'Research dashboard', icon: 'dashboard', blurb: 'Benchmarks, datasets, experiments, tests, roadmap and reproducibility checks.', sem: 'S600_100' },
  ]),
  g('Models and surfaces', [
    { to: '/compare', label: 'Model comparison', icon: 'compare', blurb: 'The same impact through every model, side by side.', sem: 'D100_43' },
    { to: '/wettability', label: 'Wettability', icon: 'wet', blurb: 'Separate cross-substrate model that takes the advancing contact angle.', sem: 'REF-H_350' },
    { to: '/design', label: 'Surface design', icon: 'design', blurb: 'Rank measured surfaces, search designs across fluids, plan the next experiment.', sem: 'D400_43' },
    { to: '/sem', label: 'SEM lab', icon: 'sem', blurb: 'Measure the plateau fraction φ from an SEM image and inspect the texture mask.', sem: 'D200_350' },
  ]),
  g('Data and evidence', [
    { to: '/data', label: 'Data explorer', icon: 'data', blurb: 'Measured, held-out predicted and simulated datasets, kept apart.', sem: 'S200_43' },
    { to: '/research', label: 'Research centre', icon: 'research', blurb: 'Physics, methods, evidence and limits, loaded from result files.', sem: 'D50_100' },
    { to: '/phenomena', label: 'Phenomena', icon: 'phenomena', blurb: 'Which droplet phenomena have a model, how well tested, and why requests are refused.', sem: 'D800_100' },
  ]),
  g('Simulation and records', [
    { to: '/cfd', label: 'CFD workspace', icon: 'cfd', blurb: 'Basilisk VOF jobs where a solver is installed; saved sweep runs otherwise.', sem: 'S800_350' },
    { to: '/video', label: 'Video measurement', icon: 'video', blurb: 'Measure D₀, V and βmax from a backlit impact video in your browser.', sem: 'D600_43' },
    { to: '/runs', label: 'Run history', icon: 'runs', blurb: 'Every stored prediction, measurement and job, to reopen and compare.', sem: 'S100_43' },
  ]),
];

/** The four laboratories, in the order a question moves through them. */
export const LABS = NAV[1].items;
