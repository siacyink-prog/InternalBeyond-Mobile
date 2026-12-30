#!/usr/bin/env python3
"""Deploy ib-dmp-global v34 + ib-hb-route: Presence proactive messages route
to the most-recently-actually-chatted topic (Veyan's refinement of option A:
browsing a topic does not count; quiet time by global last interaction;
incognito/quiet topics excluded as targets; context/seal/clash follow the
target topic; friend preview = latest across topics, incognito excluded).
apply-patch.py already carries the v34 DMP_JS + HB anchors; this script is
the record of the deploy steps run 2026-12-30:
  1. backup server apply-patch.py -> apply-patch.py.bak-20261230-predmp34
  2. install new apply-patch.py, run it (SW dmp34)
  3. rerun custom/apply-mirror.py /srv/internalbeyond-mobile/site
Rollback: restore the backup apply-patch.py, rerun it, rerun apply-mirror."""
print(__doc__)
