# Rules and technique notes

Two kinds of text you can add to the prompts in [PROMPTS.md](PROMPTS.md):

- **Rules on how to work.** Append them to any build prompt.
- **Technique notes.** Each note block belongs to one step. Append the notes of a step to that step's prompt.

In our test, the rules and notes took the same model (Claude Opus 5.5) to about the level of a stronger model on its first answers, with no follow-ups. It took more working time, for the seven base steps (1 to 5, 7 and 8): about 59 min with rules and notes. With the original prompts, the first complete answers took about 26 min (so rules and notes took a bit more than twice that), and the same seven steps with their follow-up fixes took about 41 min (about 1.5 times). Each session also chose its own render sample count for the final shot: 80 in the original run, 288 with rules and notes, and up to 416 (adaptive sampling) on the stronger model. We ran each version once, so treat this as a hint, not proof. In the test, the rules and notes were appended to the original task text of each step, before the follow-up fixes were folded into PROMPTS.md.

The technique notes were written from what a stronger model (Claude Fable 5.2 at extra-high effort) did on the original prompts. That run took about 67 min for the same seven steps.

Two honest caveats from the test:

- The amber light in the bottle's shadow comes from a shader shortcut (a Transparent BSDF on shadow rays), not from real caustics.
- The notes frame the bottle large. If the last frame needs room for ad text, add your own line to the previs notes.

The text below is exactly what we appended in the test. Steps 1 (Reset) and 3 (Animatic) got nothing. Steps 6 (Experiment) and 9 (Ad) were not part of the test.

## Rules on how to work

For the steps that build or change the look (4. Look, 5. Set, 7. Label):

```
How to work on this step:
1. First write a short list of what a photographer would check to tell this picture from a real photo. Make each point something you can see or measure.
2. Build in small parts. Save the file in this folder after each part.
3. After each part, look through the shot camera. Then look close up at each new object or material.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing. Print real sizes and positions, what the frame cuts at the first and at the last frame of the camera move, and whether anything floats above or pokes through another object.
6. If you can fix a defect, fix it; do not just report it. If a realistic effect looks too slow to render, find a cheaper way to get the same look before you give up on it.
7. At the end, tell me only what you could not fix, and why.
```

The short form, for the steps that set up the camera (2. Previs, 8. Final setup):

```
How to work on this step:
1. Measure instead of guessing. Print real sizes and positions, and what the frame cuts at the first and at the last frame of the camera move.
2. Look at the result before you answer. Name what is wrong, fix it, then look again.
3. If you can fix a defect, fix it; do not just report it. At the end, tell me only what you could not fix, and why.
```

## Technique notes, step by step

### 2. Previs

```
Technique notes for this step:
- Plan the last frame first. At the end of the move the whole bottle is in frame and spans about 65% of the frame height, with its centre at about 36% of the frame width. At the start it spans about 47%.
- Work out the camera position from those numbers; do not place it by eye. Print where the bottle's base and cap, the glass, and the table's front edge land in the frame at frames 1 and 240. The frame must not show the table's front edge.
- Put the camera 25 to 35 cm above the tabletop, looking about 8 degrees down. Set the sensor width to 36 mm.
```

### 4. Look

```
Technique notes for this step:
- Sunlight must pass through the glass and the coffee. In every glass, liquid and ice material, mix the refractive shader with a Transparent BSDF, with Light Path "Is Shadow Ray" as the mix factor, and keep Volume Absorption on the liquid. Then check the render: the table inside the bottle's shadow is tinted amber, and the coffee is amber at its thin edges.
- The liquid touches the inside of the glass: no air gap and no overlap between them. Cut the ice out of the liquid with a boolean. Print the non-manifold edge count (it must be 0) and the liquid volume in ml.
- Round every corner of the glass profile: at least 5 mm at the base edge and 15 mm at the shoulder. The base of the glass is thicker than the wall.
- Build a closed room: floor, ceiling and walls. The plaster is a warm off-white with an albedo of about 0.78.
- The window has at least 4 vertical and 2 horizontal glazing bars, 20 to 30 mm wide. Their shadows must fall on both the wall and the tabletop inside the frame.
- Light balance: a strong warm sun through the window, a weak cool area light the size of the window just outside it as sky fill, and a world strength of 0.15 or less. The sunlit patch on the wall is near white but not clipped; the shadow side is clearly darker but not black.
- Oak: make the grain with a Wave texture in Rings mode that runs along the length of each plank, with a different offset for each plank, plus stretched fibre noise and fine pores. From above it must show long, nearly straight lines that differ from plank to plank, with a knot or two.
- Colour management: AgX with the "Medium High Contrast" look.
- Before the final render, render close-ups of the cork, the edge of the liquid and the base of the glass, and fix what looks wrong.
```

### 5. Set

```
Technique notes for this step:
- Napkin: real cloth is thin. Model it 0.4 to 0.8 mm thick, folded in quarters, with rounded folds, hems that do not line up exactly and one corner slightly lifted. Give it a visible weave of about 1 mm and very little sheen. Through the shot camera it must read as cloth, not as paper or a slab. The glass stands on the napkin's real top surface.
- Beans: every bean has its own size and a crease. Heap the scoop full and scatter about 15 loose beans on the table. Rest each bean on the surface under it: none floats and none sinks in.
- Scoop: a rounded bowl with a flat foot, and a shaped handle that gets thinner in the middle.
- Plant: several stems with at least 80 leaves that droop and differ; a few are missing. A terracotta pot with soil and a saucer.
- Depth of field: about f/2, focus on the bottle. Put the scoop 10 to 15 cm in front of the bottle so that it is clearly soft but still recognisable as a scoop.
- For frames 1, 120 and 240, print what the frame cuts, and confirm that nothing pokes through the tabletop and that the bounce card stays outside the frame.
```

### 7. Label

```
Technique notes for this step:
- Size the label to the part of the bottle that faces the camera: about 70 mm wide and 70 mm tall, wrapping at most 120 degrees around the bottle.
- Fit each line to the label width. Print the cap height of each line in mm as it sits on the bottle: COLD BREW at least 5 mm, the other lines at least 2.7 mm.
- Kraft paper: fine fibres and slight mottling, a thin ink border, matte.
- After you wrap it, look through the shot camera at the last frame at 960 x 540 and confirm that every line is readable and reads left to right.
```

### 8. Final setup

```
Technique notes for this step:
- Focus pull: on the beans until about frame 45, on the bottle from about frame 120, smooth in between. Keep about f/2.
- Take each frame's render time from Blender itself (the RenderTime stamped in the PNG metadata), not from the wall clock.
- Turn persistent data off while you change the sample count, and confirm that each test frame used the sample count you set.
- Check frames 1, 120 and 240: nothing important is cut and nothing pokes through the tabletop.
```
