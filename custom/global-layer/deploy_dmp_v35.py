#!/usr/bin/env python3
"""Deploy ib-dmp-global v35 + ib-theme: built-in theme switcher in
Settings > Visual (top card). Themes: default / candy （拐棍糖圣诞，
felt base, torn-paper bubbles, candy-cane thinking motif) / mist
（雾蓝手账， Trianon mist-blue + cream, tag + pocket-watch motif).
Theme is a base layer: per-TA chat background and custom bubble
schemes (all !important) win over it; Dear My Poison pink layer is
suppressed while a theme is on (skin data untouched) and returns on
default. Choice persists in localStorage ib_theme_prefs.
apply-patch.py carries the v35 DMP_JS; deploy steps run 2026-12-30:
  1. backup server apply-patch.py -> apply-patch.py.bak-20261230-predmp35
  2. install new apply-patch.py, run it (SW dmp35)
  3. rerun custom/apply-mirror.py /srv/internalbeyond-mobile/site
Rollback: restore the backup apply-patch.py, rerun it, rerun apply-mirror.
Adding a theme later = one THEMES entry in theme_module_v35.js, then
reassemble dmp_global_vNN.js and sync the embedded DMP_JS."""
print(__doc__)
