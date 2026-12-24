# Release tags: verification (21 Dec 2026)
The Nemesis remote has no tags. Tags cannot be pushed from the Claude environment, so Parth creates them on GitHub.

## v2.1-frozen
* The original frozen commit is 2855a7a "Import Droplet Intelligence v2.1 as received (code + weights), unmodified", tag
  v2.1-frozen in the earlier di3 repository (bundle /mnt/project-files/di3/di3.bundle). That history was not carried into Nemesis.
* In Nemesis, package_v2.1/ first became complete (weights included) at 087a0b3 (PR 1) and has not changed since
  (`git log -- package_v2.1` shows only bc37014 and 087a0b3).
* Byte check: every file under package_v2.1/ at 087a0b3 and at main has the same git blob hash as in 2855a7a, except six run logs
  (results/*.log) that Nemesis ignores via `*.log`. tests/test_v21_frozen.py passes (weights SHA and parity).
* Recommendation: tag v2.1-frozen at 087a0b3 with the message "package_v2.1 identical to di3 v2.1-frozen 2855a7a except six
  ignored run logs". Tagging 2855a7a itself would need that unrelated history pushed into Nemesis.

## v3.0.0
Create only after PR 8 is reviewed and merged, on the resulting main commit, after its checks pass.
