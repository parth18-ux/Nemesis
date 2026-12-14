# Droplet Intelligence: latest code (v2.1)

- package_v2.1/  the full Python package: models, tests, results, web predictor, SEM CNN
- paper_build/   scripts that build the paper figures and document
- poster_build/  scripts that built the A0 posters
- web_extras/    standalone web page and the older Streamlit dashboard

The five trained Cholesky factor files (package_v2.1/models/*.L.bin, 9 MB each) are in the
separate Droplet_Intelligence_weights zip. Unzip it on top of this folder so the files land in
package_v2.1/models/. They are checked against L_sha256 when loaded.

Run: pip install -r package_v2.1/requirements.txt, then from package_v2.1: python -m droplet.serve --port 8000
Tests: python -m pytest tests
Data: Može et al., doi:10.17632/wsh8rxwd38.1
