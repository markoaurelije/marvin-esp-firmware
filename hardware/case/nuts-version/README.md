# Older version: bolts and nuts

Not used any more: threads in the plastic replaced the nuts on 2026-12-24. It stays here as a fallback, because it fits the LED tile rev 2.2 with its 3.2 mm holes. The front, the way the cover clicks in and the print settings are the same as in the [main version](../README.md), but this case is about 1.2 mm lower. Nothing printed.

![Bolts and nuts](bolts_and_nuts.png)

- **Parts:** 6 countersunk bolts M3 x 8 (DIN 7991, head at most 6 mm wide) and 6 nuts M3 (DIN 934, 2.4 mm high).
- **Boards:** lay the front shell on its face. Put a bolt head into each of the four round holes and slide it to the side ([picture](bolt_slots.png)). A tiny drop of glue keeps the bolts upright. Put LED tile, spacers and carrier over the bolts and screw on the four nuts from behind, crosswise and gently ([cut](cut_board_bolts.png)).
- **Back part:** push a nut into each of the two slots in its foot, from the inside. Slide the back part on until it clicks and fix it with two bolts from below ([cut](cut_cover_bolt.png)).
- **USB module:** these files were made for a bought module of guessed size. If you need this version, build it again: the scripts now use our own USB-C module rev 1.0 (tried on 2026-12-28, no collisions). The module then only lies in its rails, without bolts.
- **Files:** `marvin2_case.f3d`, and `print/` with the print file (1 hour 36 minutes, 31 g) and the STEP files. The scripts in `../fusion/` build it with `'VERSION': 'nuts'`.
