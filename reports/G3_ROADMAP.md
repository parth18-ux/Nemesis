# G3 roadmap and status (21 Dec 2026, closed 24 Dec 2026)

Evidence for every line: the report and summary.json named. Levels as in di3/registry.py.

| Item | Status | Result | Evidence |
|---|---|---|---|
| Shared fluid card: Newtonian, Carreau, Cross, power law, Herschel-Bulkley, viscoelastic tau, provenance + uncertainty, wetting per liquid-surface pair | done | no fixed shear rate anywhere; Newtonian-only models refuse shear-dependent laws | di3/fluids.py, tests/test_fluids.py |
| Characteristic shear rate for impact (Mobaseri 2025) | done, Newtonian limit only | good at theta_adv >= 130 deg, fails on wetting surfaces; router flags | experiments/r1_rheo_impact/R1_REPORT.md |
| Coalescence law across labs (Xie on Rostami) | done | fails without refit on sessile drops | experiments/c3_coalescence_cross/C3_REPORT.md |
| CFD vs experiments (Panjan) | done | RMSE 0.59 vs G2 0.25; good only non-wetting | experiments/v1_cfd_validation/V1_REPORT.md |
| Yield-stress final shape (Heitmeier) | done | radius within 4-25 %, yield-stress term not supported | experiments/y1_yield_stress/Y1_REPORT.md |
| Shear-thickening impact routing (Mobaseri PRL 2026) | done | rheometry DST rule predicts dilatant impacts 6/6 fractions, 50/50 impacts; no beta_max in the data | experiments/u1_dst_impact/U1_REPORT.md |
| Calibrated interval for card-based spreading | done | conformal 90 % pooled on unseen families/fluids, not per group, not on unseen surfaces | experiments/u2_transfer_interval/U2_REPORT.md |
| Literature and dataset catalogue | done, living | 10 open sources, 12 without data | reports/G3_LITERATURE_AND_DATA.md |

## Blocked (needs Parth)
1. Viscoelastic impact data: requested (emails to Prof. Bonn and Dr Samanta sent 24 Dec); no reply expected, so no work is planned on it. No open per-impact data exists. Registry level unchanged.
2. Shear-thickening impact data: DONE 21 Dec (Parth's Drive upload). U1: rheometry predicts dilatant impacts 6/6 fractions; no beta_max in the data.
3. Contact-angle hysteresis / oscillation data: RODARE file received 21 Dec, but the paper (doi 10.1002/dro2.70047) is needed for liquid, D0, U0, theta_adv/theta_rec and time unit; the journal PDF link does not serve here (checked 24 Dec).
4. Mobaseri PNAS 2025 SI Table S1 (rheology) and the per-impact beta_max: not in the arXiv preprint 2503.23555 (checked 24 Dec); PMC/PNAS refuse automated access. Needs the SI PDF.

## Next, unblocked (all items below are done or closed as of 21 Dec; further progress needs the blocked data)
1. DONE (S2): Riboux-Gordillo gas-lift splash model fails on Panjan (experiments/s2_splash_rg/S2_REPORT.md).
2. CLOSED: rebound vs deposition cannot be learned from Moze: every impact there rebounds (each row has a contact time and
   eta > 0), so there is no deposition class and no base rate to beat. Needs data with deposition events (e.g. wetting
   surfaces with rebound recorded, or the Kamal outcomes if a moving-substrate model is added).
3. Kamal 2024 moving-substrate outcomes stored; use only if a moving-substrate submodel is added.
4. Once any non-Newtonian per-impact data arrives: R1 on it first, then registry level change.
