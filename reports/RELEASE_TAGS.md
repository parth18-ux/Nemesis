# Release tags: verification (21 Dec 2026; commit ids updated after the 25 Dec history rewrite)
The Nemesis remote has no tags. Parth creates them on GitHub.

## v2.1-frozen
* The original frozen commit is 2855a7a "Import Droplet Intelligence v2.1 as received (code + weights), unmodified", tag
  v2.1-frozen in the earlier di3 repository (bundle /mnt/project-files/di3/di3.bundle). That history was not carried into Nemesis.
* In Nemesis, package_v2.1/ first became complete (weights included) at 2efed65 (PR 1) and has not changed since
  (`git log -- package_v2.1` shows only 7933533 and 2efed65).
* Byte check: every file under package_v2.1/ at 2efed65 and at main has the same git blob hash as in 2855a7a, except six run logs
  (results/*.log) that Nemesis ignores via `*.log`. tests/test_v21_frozen.py passes (weights SHA and parity).
* Recommendation: tag v2.1-frozen at 2efed65 with the message "package_v2.1 identical to di3 v2.1-frozen 2855a7a except six
  ignored run logs". Tagging 2855a7a itself would need that unrelated history pushed into Nemesis.

## v3.0.0
PR 8 is merged: create v3.0.0 at acff004 (the PR 8 merge commit).
