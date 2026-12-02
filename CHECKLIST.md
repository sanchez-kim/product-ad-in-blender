# Five checks

Five things to check when a render still looks like a render. Each one comes from something that happened in this rebuild. The numbers are display values from 0 to 1 unless a unit is given. Version one's checklist is in [v1/CHECKLIST.md](v1/CHECKLIST.md).

1. **A real room.** Put a place behind the product, not a backdrop: walls, a window, furniture at real sizes, out of focus.
   From the run: version one still read too much as a render: the background, and the textures. The rebuild starts with a closed room (about 3.9 x 6.6 x 2.6 m), a window in the back wall, a sideboard, a print, a lamp and a plant. At f/4 the room gets a blur circle of about 21 px at 960 wide.

2. **Light first.** Judge the light in plain grey, before any material hides it.
   From the run: in grey, the builder found that above about 21.5 degrees the window head shades the cork, and lowered the sun to 20.5 degrees. It measured the light before any material existed: the sunlit tabletop at 0.83 with nothing clipped, the table shadows 4.1 stops under it.

3. **What is behind the glass.** A clear liquid has no light of its own. It shows what stands behind it, so put something bright there.
   From the run: with the first table, only the lowest 2 cm of the bottle had sunlit oak behind them, and only they came close to the target: (0.39, 0.19, 0.09) against (0.41, 0.20, 0.10). The lower third as a whole read (0.22, 0.14, 0.12). Scatter in the coffee lifted everything at once. A longer table (1.60 x 2.66 m) put sunlit oak behind the lower third, which then read (0.40, 0.17, 0.02). Measured after the run, the table's far edge crosses the bottle about 29% of the way up in the reference picture, against about 10% in the run's third materials picture.

4. **Targets in numbers, measured over areas.** A word leaves the value to the builder. A single point stands for one pixel, not for the area you look at.
   From the run: "nearly black-brown" gave a coffee about half as bright in red as the reference picture. The targets that replaced the words came from small point samples and were up to a third too bright (in red: 17% and 32% at the bottle's two places, 7% in the glass). The builder met them, and the coffee started to read as tea. Region medians fixed it: the shoulder went from (0.43, 0.19, 0.07) to (0.33, 0.14, 0.09).

5. **A reference picture next to every result, compared in numbers.** Keep one picture you trust and sample both at the same places.
   From the run: every coffee follow-up came from such a comparison, and each one named the values on both sides. The comparison over areas, in the last coffee follow-up, also showed that the operator's own earlier targets were wrong. After the run, the operator compared the last frame with the reference picture: room, light direction, label and props are of the same kind, the run's coffee is less saturated and more red-brown, and the reference frames the bottle larger (the run kept 64% of the frame height for the headline).

The reference picture is only as good as the way you measure it. In this run the operator judged every step against it and made mistakes there too: see [RUN-LOG.md](RUN-LOG.md), "Follow-ups and why".
