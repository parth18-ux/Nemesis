import sys, json, hashlib, threading, urllib.request, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np
from di3.platform.engine import Engine
from di3.engine import data
from di3.candidates import ImageDescGP

W = dict(D_mm=2.4, V=1.2, rho=997.24, mu=0.000944, sigma=0.07246)

# the legacy v3 platform bundle is generated (python -m di3.platform.export) and gitignored
@unittest.skipUnless((ROOT / 'models_v3/di3_sem_gp.json').exists(), 'run python -m di3.platform.export first')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.e = Engine()
    def test_integrity(self):
        b = json.loads((ROOT / 'models_v3/di3_sem_gp.json').read_text())
        self.assertEqual(hashlib.sha256((ROOT / 'models_v3/di3_sem_gp.L.bin').read_bytes()).hexdigest(), b['L_sha256'])
    def test_export_matches_training_code(self):
        t, r = data(); m = ImageDescGP().fit(t); mu, sd = m.predict(r.head(20))
        mu2, sd2 = self.e.raw(m._sub(r.head(20)).assign(D=r.head(20).D))
        self.assertLess(np.abs(mu - mu2).max(), 1e-8); self.assertLess(np.abs(sd - sd2).max(), 1e-8)
    def test_interval_order_and_fluid_q(self):
        for mu in [.000944, .0018, .011, .045, .15]:
            r = self.e.predict({**W, 'mu': mu, 'surface': 'D200'}, record=False)
            self.assertLess(r['interval90']['lower'], r['beta_max']); self.assertLess(r['beta_max'], r['interval90']['upper'])
    def test_refh_flagged(self):
        r = self.e.predict({**W, 'surface': 'REF-H'}, record=False)
        self.assertEqual(r['reliability']['status'], 'outside_validated_domain')
        self.assertTrue(any('smooth surface' in x for x in r['reliability']['reasons']))
    def test_textured_in_domain(self):
        self.assertEqual(self.e.predict({**W, 'surface': 'D200'}, record=False)['reliability']['status'], 'within_validated_domain')
    def test_invalid(self):
        for bad in [{**W, 'V': -1}, {**W, 'surface': 'X'}, {**W, 'surface': 'D200', 'phi': .5}, {**W, 'surface': 'custom', 'phi': 1.5, 'depth_um': 6},
                    {**W, 'foo': 1}, {**W, 'theta_adv': 200}, [1, 2]]:
            with self.assertRaises(ValueError): self.e.predict(bad, record=False)
    def test_low_theta_warns(self):
        r = self.e.predict({**W, 'surface': 'D200', 'theta_adv': 110}, record=False)
        self.assertTrue(any('wettability range' in x for x in r['reliability']['reasons']))
    def test_descriptor_uncertainty_widens(self):
        a = self.e.predict({**W, 'surface': 'custom', 'phi': .4, 'depth_um': 6}, record=False)
        b = self.e.predict({**W, 'surface': 'custom', 'phi': .4, 'phi_sd': .1, 'depth_um': 6}, record=False)
        self.assertGreater(b['interval90']['upper'] - b['interval90']['lower'], a['interval90']['upper'] - a['interval90']['lower'])
    def test_design_in_domain(self):
        d = self.e.design([dict(rho=997.24, mu=.000944, sigma=.07246)], 1.2, 2.4)
        self.assertTrue(all(50 <= x['spacing_um'] <= 800 for x in d))
        with self.assertRaises(ValueError): self.e.phi_for(1000, 'deep')
    def test_recommend(self):
        r = self.e.recommend(3); self.assertEqual(len(r), 3); self.assertTrue(all(0 < x['variance_reduction_pct'] <= 100 for x in r))
    def test_server(self):
        from http.server import ThreadingHTTPServer
        from di3.platform.serve import make_handler
        s = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(self.e)); th = threading.Thread(target=s.serve_forever, daemon=True); th.start()
        u = f'http://127.0.0.1:{s.server_port}'
        self.assertEqual(json.load(urllib.request.urlopen(u + '/api/v3/health'))['status'], 'ok')
        req = urllib.request.Request(u + '/api/v3/predict', json.dumps({**W, 'surface': 'S100', 'record': False}).encode(), {'Content-Type': 'application/json'})
        self.assertIn('beta_max', json.load(urllib.request.urlopen(req)))
        bad = urllib.request.Request(u + '/api/v3/predict', b'{}', {'Content-Type': 'text/plain'})
        with self.assertRaises(urllib.error.HTTPError) as c: urllib.request.urlopen(bad)
        self.assertEqual(c.exception.code, 415); s.shutdown()

if __name__ == '__main__':
    unittest.main()
