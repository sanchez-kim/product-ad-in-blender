# Prompts

The prompt list of the rebuild, exactly as it was sent: ten planned steps and, in their places, the five follow-ups that the operator wrote during the run. The working rules ("How to work on this step") and the technique notes are part of each prompt. [TECHNIQUE-NOTES.md](TECHNIQUE-NOTES.md) collects them by step, with the reasons behind them.

Send the prompts in order into one Claude Code session, in an empty folder with a `fonts/` subfolder. Blender is open and connected. Look at each result before you send the next prompt, and compare it with your reference picture.

The follow-ups were written for this run's results. Your results will differ. Read them as examples of how a result was judged and corrected, not as prompts to paste. The notes under each follow-up are the operator's reasons, shortened. They were not sent.

## 01 Reset

```
Blender is open and connected. Start from an empty scene: delete everything in it, then set the output to 1920 x 1080 at 30 fps.

One rule for the whole job: in the shell you have python3, ffmpeg and ffprobe only. Start them directly, create folders from Python, and write files with the Write tool.
```

In the run: the scene was emptied and the output set to 1920 x 1080 at 30 fps. The shell rule matches the permissions the builder had: in the shell, python3, ffmpeg and ffprobe only.

## 02 Previs

```
We're planning a product ad shot, and like a film crew we start with previs. The product is a 500 ml glass bottle of cold brew coffee, about 24 cm tall with its cork, on an oak table, with a short glass of iced coffee next to it. This time the table stands in a real room, and the light will come from a window behind it.

Block out the scene with plain grey shapes at real sizes:
- A closed room about 3.9 m wide, 6.6 m deep and 2.6 m high.
- A table 75 cm high, about 1.15 m wide and 1.6 m deep. The bottle stands on it about 3.2 m in front of the back wall.
- The short glass stands about 12 cm to the right of the bottle and about 5 cm nearer to the camera.
- A window opening in the back wall, about 1.2 m wide and 1.45 m high, with its sill about 30 cm above the tabletop. Seen from the camera it is to the left of the bottle.
- A low sideboard against the back wall.

Add a camera with an 85 mm lens (36 mm sensor), about 16 cm above the tabletop and almost level, looking at the bottle from the front. Animate an 8 second camera move: a slow push-in that ends about 1.45 m from the bottle. Show me the camera view at the start and at the end.

How to work on this step:
1. Measure instead of guessing. Print real sizes and positions, and what the frame cuts at the first and at the last frame of the camera move.
2. Look at the result before you answer. Name what is wrong, fix it, then look again.
3. If you can fix a defect, fix it; do not just report it. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Plan the last frame first. It is the last frame of an ad, so it needs room for a headline. At the end of the move the whole bottle with its cork is in frame and spans about 64% of the frame height. The bottle's centre is at about 40% of the frame width and the whole glass is in frame to its right.
- Keep the upper right of the last frame calm for the headline: about 35% of the frame width and 45% of its height show only plain wall. Mark that area in your notes; later steps must keep furniture and props out of it.
- The frame must not show the table's front edge or its side edges at any frame.
- Work out the camera position from those numbers; do not place it by eye.
- Save the file in this folder as scene.blend when you are done.
```

In the run: the builder found that the numbers in this prompt do not fit together. With an 85 mm lens, a 24 cm bottle fills 70.7% of the frame height at 1.45 m. The builder kept the 64% and stopped the move at 1.60 m. The move starts 2.10 m from the bottle. No table edge is in frame on any of the 240 frames, and the headline area is plain wall.

## 03 Animatic

```
Render that camera move as a quick grey preview (Workbench, 960 x 540 is fine) and turn the frames into out/previs.mp4 with ffmpeg so I can check the timing.
```

In the run: `out/previs.mp4`, 960 x 540, 30 fps, 240 frames, 8.000 s. The bottle grows from 48.6% to 64% of the frame height.

## 04 Light, in grey

```
Now the light, before any material. I want backlight: low morning sun that comes through the window in the back wall toward the camera, so the bottle and the glass are lit from behind and their shadows fall toward us.

Make the room real: walls, floor and ceiling with thickness, and the window as a real opening with a frame and glazing bars. Add smaller windows in the other walls, outside the frame, as soft fill. Switch to Cycles on the GPU. Keep every object plain matte grey for now. Render one still of the last frame at 960 x 540 and show me, so we can judge the light alone.

How to work on this step:
1. First write a short list of what a photographer would check to tell this light from real window light. Make each point something you can see or measure.
2. Build in small parts. Save the file after each part.
3. After each part, look through the shot camera.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing.
6. If you can fix a defect, fix it; do not just report it.
7. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Sun: a sun lamp outside the back wall, about 22 degrees above the horizon and about 20 degrees to the left of the camera axis, warm (about 1.0, 0.83, 0.64). It must reach the tabletop through the window opening itself.
- Check with numbers and in the render: the bottle and the glass both stand in direct sun. Neither stands in the other's shadow. No glazing-bar shadow crosses either of them. Move the sun or the bars until this is true.
- World: a sky texture at low strength (about 0.3), so the room is lit by the windows and not by the world.
- The view through the window must not be black and must not be a flat white hole. Put a large, softly lit garden-coloured backdrop far outside. Make it invisible to shadow rays so it cannot block the low sun.
- The side of the bottle that faces the camera is the shadow side, and the label will sit there. Add a weak warm fill near the camera on the left, hidden from the camera, and a white bounce card near the camera on the right, outside the frame. The front of the bottle is clearly darker than its sunlit rim, but not black.
- Colour management: AgX. Keep the sunlit tabletop bright but not clipped.
```

In the run: the sun ended at 20.5 degrees up and 19 degrees left, not 22 and 20. Above about 21.5 degrees the window head shades the cork. The sunlit tabletop reads 0.83 of full scale with no pixel at 0.99 or above, and the table shadows are 4.1 stops under it. The builder also reported that Blender rendered on the CPU. That report led to the follow-up below.

### 04 Follow-up 1

```
You were right about the GPU. I restarted Blender with the Metal GPU switched on, and scene.blend is open again as you saved it. Render the last frame at 960 x 540 once more with the same settings and tell me the render time from the PNG metadata. In my own test outside this window, the same frame took about 9 seconds on the GPU and about 40 seconds on the CPU. The light itself is good: change nothing else.
```

> Why it was sent: the builder reported that the Blender window rendered on the CPU. The operator timed the same frame headless (9.0 s on the GPU, 40.4 s on the CPU), restarted Blender with the Metal device enabled by a start script, and asked for the render again.
>
> Result: a false alarm. The builder read the RenderTime stamp of its first still (14.92 s, against 14.62 s after the restart) and found that the GPU had been in use from the start. Blender had been launched with the Cycles device override, which ignores the scene setting, so the builder's "GPU versus CPU" test compared the GPU with the GPU. The operator had acted on the report without checking the stamp.

## 05 Materials

```
Now give everything real materials, made in Blender only: no downloaded textures, models or HDRIs, and no AI image generator. Clear glass with real thickness for the bottle and the short glass, dark cold brew that glows amber where the backlight passes through it, a cork stopper, an oak table, and warm off-white plaster walls. The bottle and the short glass hold the same coffee: it was poured from that bottle. Keep the camera and the sun as they are. Render one still of the last frame at 960 x 540 and show me. Keep each check render under about a minute.

How to work on this step:
1. First write a short list of what a photographer would check to tell this picture from a real photo. Make each point something you can see or measure.
2. Build in small parts. Save the file after each part.
3. After each part, look through the shot camera. Then look close up at each new object or material.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing. Print real sizes and positions, and whether anything floats above or pokes through another object.
6. If you can fix a defect, fix it; do not just report it. If a realistic effect looks too slow to render, find a cheaper way to get the same look before you give up on it.
7. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Glass: about 3 mm walls, a thicker base, a rounded shoulder and a rounded base edge. IOR 1.5.
- The coffee touches the inside of the glass, with no air gap. A way that renders cleanly: keep the liquid mesh about 0.5 mm inside the inner glass wall. Where the coffee touches the glass, give the glass's inner skin the relative IOR 1.5 / 1.333 = 1.125 (mark those faces with an attribute). Make the liquid's wall faces Transparent and only its top surface refractive (IOR 1.333). Put Volume Absorption inside the liquid.
- Tune the absorption so the coffee is nearly black-brown through the middle of the bottle, and amber only where the path is short: at the neck, at the top of the shoulder, at the edges and in the short glass. Do not thin the coffee in the glass, and do not add lights to make the coffee glow.
- Exposure: with real materials the oak in the sun must read as mid-brown oak, about 0.72 to 0.78 in the red channel of the display image, and nothing clips. Reach that with the exposure and the fill, not by changing the sun. The front of the bottle and of the glass stays readable, and the wall stays a warm off-white.
- The bottle's neck and lip must be smooth. Check a crop at 1920 x 1080: no flat facets.
- Blender stamps the render time into the PNG metadata (RenderTime). Read render times from there.
- Sunlight must pass through glass and coffee and tint the table. In every glass and liquid material, mix in a Transparent BSDF with Light Path "Is Shadow Ray" as the factor, tinted for the coffee. Do not use shadow caustics for this: in a test they made the render about 14 times slower and gave no colour.
- Cork: slightly tapered, with a chamfer, fine pits and soft grain. No network of crack lines.
- Oak: staves about 9 cm wide that run away from the camera, each with its own offset. For each stave take the ring pattern from a centre far outside the board, so the lines are long and nearly straight with a slight arc. Vary the ring width. Add pores as short dark dashes along the grain, a few pale flecks, and fine seams between the staves. Natural mid-brown oak with a satin finish, not pale and not glossy. It must not look like even stripes or like contour lines on a map.
- Plaster: warm off-white with a very soft bump.
- Before the final still, render close-ups of the cork, the edge of the liquid, the base of the glass and the oak, and fix what looks wrong.
```

In the run: the coffee read as black, the bottle was full to the neck (494 ml, plus 148 ml in the glass), and the fill panel showed on the bottle as two hard white bars. Three follow-ups went to this step.

### 05 Follow-up 1

```
The materials hold up in the close-ups: the cork, the glass base, the liquid edge and the oak all read as real. Five things in the frame, each with a target. Keep the camera, the sun, the oak and the cork as they are. Render the last frame at 960 x 540 again and show me.

1. The bottle is not full. About 150 ml of it is in the short glass. Put the coffee level at the top of the shoulder, where the neck begins, so the neck is clear glass with air in it.
2. The coffee reads as black. My note asked for "nearly black-brown", and that was too dark: cold brew in backlight is a deep red-brown that you can see into. Targets on the last frame, as display values from 0 to 1: the bottle's shoulder and its lower third about (0.41, 0.20, 0.10); the darkest part of the body about 0.15 to 0.22 in red; the middle of the short glass about (0.31, 0.19, 0.11). Reach them with the absorption of the one coffee that both vessels share. Do not add lights for this and do not change the exposure for it.
3. The fill panel shows on the front of the bottle as two hard-edged white bars. That reads as a studio softbox, and the label will sit there. I want one soft, narrow highlight along the left side of the bottle, as from a window, and no hard-edged reflection where the label will be. One way: hide the panel from reflections and let the side windows give the highlight.
4. The shoulder is a straight cone with a visible corner where it meets the body. Make it one smooth curve: convex where it leaves the body (a radius of about 25 to 30 mm), then concave into the neck. Give the lip a rounded ring that stands about 3 mm proud of the neck. Keep the height of 24 cm with the cork, the 64% of the frame height and the smooth neck.
5. The picture is flat: the table shadows are now 2.2 stops under the sunlit oak. Bring them to about 3 stops under, with less fill. The oak in the sun stays at 0.72 to 0.78 in red, and the front of the bottle stays readable.
```

> Why it was sent: the still was compared with the reference picture, sampled at the same places. Reference: shoulder (0.41, 0.19, 0.08), below the label (0.41, 0.20, 0.11), glass middle (0.31, 0.19, 0.11). This step: shoulder (0.17, 0.13, 0.10), bottom (0.19, 0.09, 0.02), glass middle (0.17, 0.09, 0.02). The words "nearly black-brown" in the step's note were the operator's error. Points 1 and 3 to 5 came from looking at the still. The flat contrast followed from the builder raising the fill from 5 W to 65 W.

### 05 Follow-up 2

```
Closer. The shape, the level, the reflections and the contrast are right now. Two things about the coffee. Keep everything else as it is, render the last frame at 960 x 540 again and show me.

1. The coffee has the right depth now, but it is dull: an even brown with no glow. You found the cause: pure absorption only shows what is behind the bottle, and that is a shaded wall. Real cold brew is not perfectly clear. It is slightly cloudy, and in backlight the sun that passes through it scatters forward, toward the lens. That is where the amber glow in a photo comes from. Add a little Volume Scatter to the one coffee material, strongly forward (anisotropy about 0.8), starting at about a fifth of the absorption, and tune the two together. The targets are the same, as medians of each region: the shoulder and the lower third about (0.41, 0.20, 0.10), the darkest part of the body 0.15 to 0.22 in red, the middle of the short glass about (0.31, 0.19, 0.11). It must still read as a clear, dark drink that you can see into, not as milky and not as tea. If it starts to look milky before the numbers are reached, use less scatter, stop there and tell me the numbers you got.
2. Take the shadow cheat out. The 3 stop target was for the shadows of opaque things. Where the sun passes through coffee, the shadow should be lighter and amber: that tint on the table is something I want to see. Keep the fill as it is now.

Keep each check render under about a minute.
```

> Why it was sent: four of the five targets were met. The coffee medians were shoulder (0.21, 0.13, 0.12), lower third (0.22, 0.14, 0.12) and glass middle (0.23, 0.13, 0.11), against targets near (0.41, 0.20, 0.10). The builder's explanation: only the lowest 2 to 3 cm of the bottle have sunlit oak behind them. To reach the operator's 3 stop shadow target, the builder had also darkened sunlight through the coffee for shadow rays, which weakened the amber tint on the table. That target was too broad.

### 05 Follow-up 3

```
You were right, and the scatter was my idea: it lifts everything by the same amount, and the coffee now reads as a flat brown. Two changes. Render the last frame at 960 x 540 again and show me.

1. Go back to a clear drink: scatter at most 0.1 per metre, or none. Keep your amber absorption ratio. Set its strength so that the body of the bottle, with the shaded wall behind it, reads about 0.15 to 0.22 in red.
2. The glow has to come from what is behind the coffee, and you already measured it: with sunlit oak behind it, the coffee reads (0.44, 0.20, 0.08). So put more sunlit oak behind it. Make the table a long dining table: about 1.5 m wide, and long enough that about 1.5 m of tabletop lies behind the bottle. The camera, the bottle and the glass stay exactly where they are; change the table around them. At the last frame the far edge of the table should cross the bottle about a third of the way up, 7 to 8 cm above its base, and lie behind most of the short glass. That part of the tabletop must be in the sun. Check it with numbers, and if the wall under the window shades part of it, tell me how much.

Targets on the last frame: the lower third of the bottle and the middle of the short glass near (0.41, 0.20, 0.10); the body above that 0.15 to 0.22 in red. The previs rules still hold: no table edge in frame at any frame except the far edge, and the headline area stays plain wall. Keep each check render under about a minute.
```

> Why it was sent: the builder stopped at a scatter of 0.45 per metre, because more turned the coffee hazy. Every region rose together, to about 0.28 to 0.30 in red. The forward scatter was the operator's idea and did not work: both vessels stand wholly in the sun, so scatter cannot brighten one region alone. The builder's own measurement gave the way out: the lowest 2 cm of the bottle, with sunlit oak behind, read (0.44, 0.20, 0.08). The table from the previs numbers (1.15 x 1.6 m) ended 30 cm behind the bottle.
>
> Correction, measured after the run: the table's far edge crosses the bottle about 29% of the way up in the reference picture, and about 10% in the still of follow-up 2 (`out/materials_f240_v3.png`). The note written at the time said about 38% for the reference picture. That figure was wrong.
>
> Result: accepted. Lower third of the bottle (0.40, 0.17, 0.02), glass middle (0.36, 0.14, 0.01), body 0.21 in red. The table is now 1.60 x 2.66 m, with 1.36 m of it behind the bottle. The builder also removed the window's transom, whose shadow would have crossed the table behind the bottle, and raised the fill panel 30 cm. This was the last follow-up the run allowed for one step.

## 06 Set

```
Now dress the set the way a product photographer would, so it feels like a real home and not a 3D scene. Put every new prop in a collection named Set.
- The short glass gets ice cubes and cold brew.
- A folded linen napkin lies on the table near the glass.
- A small wooden scoop with coffee beans sits in the front left, close to the camera, with a few loose beans on the table.
- The room behind gets furniture: the sideboard with a vase of branches, a few books and a bowl on it, a framed print on the wall, a table lamp that is switched on, and a large plant on the floor.
- Small imperfections: the beans are not all the same, the napkin is slightly wrinkled.
Use depth of field so the picture has three layers: a blurred front, a sharp bottle and a blurred room. Render the same frame at 960 x 540 and show me.

How to work on this step:
1. First write a short list of what a photographer would check to tell this picture from a real photo. Make each point something you can see or measure.
2. Build in small parts. Save the file after each part.
3. After each part, look through the shot camera. Then look close up at each new object or material.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing. Print real sizes and positions, and whether anything floats above or pokes through another object.
6. If you can fix a defect, fix it; do not just report it. If a realistic effect looks too slow to render, find a cheaper way to get the same look before you give up on it.
7. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Ice: about 10 rounded cubes, some above the coffee. Real ice is clear on the outside, with at most a faint, streaky white core and a few cracks. No white balls inside. Cut each cube's space out of the liquid with a boolean, with the cutter a little larger than the cube. Ice IOR 1.31 above the coffee; below the surface use the relative IOR 1.31 / 1.333 = 0.983. After the booleans, check which liquid faces are still the top surface, from the geometry.
- Napkin: real cloth is thin. Fold a flat sheet with a cloth simulation, then give it about 0.6 mm thickness, a weave of about 1 mm and a little translucency. Warm natural linen. Keep it out of the line between the sun and the glass, and check its colour in the backlight: it must not turn blue-grey or read as a slab.
- Beans: every bean has its own size and a crease. Fill the scoop and scatter about 35 loose beans. Rest each bean on the surface under it.
- Scoop: pale beech, a rounded bowl and a shaped handle. Turn it so that it still reads as a scoop when it is blurred, not as a cup.
- Room: the blur hides fine detail, so spend the effort on real sizes, clear silhouettes and colour. Keep the lamp and the plant away from the area right behind the bottle, and keep everything out of the headline area in the upper right of the last frame.
- Lens: 85 mm at f/4, focus on the front of the bottle where the label will be, 9 aperture blades.
```

In the run: Blender crashed during this step, inside the builder's bean script. The last save was about two minutes before the crash. The operator reopened `scene.blend`, and the builder checked what was left and built the beans again in the same step. The front layer came out only mildly blurred: a blur circle of about 7 px at 960 wide, against 21 px for the room.

## 07 Label

Put `Montserrat-Black.ttf`, `Montserrat-ExtraBold.ttf` and `CormorantGaramond-Italic.ttf` in `fonts/` first. [scripts/make_label.py](scripts/make_label.py) is the label script the builder wrote in this step.

```
Design a label for the bottle: kraft paper with dark brown ink, no brand name. The main words are SMALL BATCH / COLD / BREW / 18 HOUR STEEP / 500 ml. Below them, two small lines: "slow steeped, never heated" in Cormorant Garamond Italic, and COFFEE, WATER AND TIME. Use Montserrat from the fonts folder for everything else. Make the label as an image with Python, then wrap it around the bottle so the words face the camera. Show me a close render of the label and the shot frame.

How to work on this step:
1. First write a short list of what a photographer would check to tell this label from a real printed label. Make each point something you can see or measure.
2. Build in small parts. Save the file after each part.
3. After each part, look through the shot camera. Then look close up.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing.
6. If you can fix a defect, fix it; do not just report it.
7. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Size: about 70 mm wide and 78 mm tall on the bottle, wrapping at most 125 degrees. Draw it at about 40 pixels per millimetre.
- Cap heights on the bottle: COLD and BREW about 11.5 mm each, on two lines; the other main lines 2.2 to 3 mm; the last small line about 1 mm.
- Paper: draw the kraft with mottling, thousands of fine fibres and a few dark specks. No photo and no scan.
- Ink: like letterpress. Slightly soft, slightly uneven edges, and a density that changes where fibres reject the ink. A thin keyline border.
- Also write a height map (fibres up, ink pressed in) and use it as a bump. The label is matte, has a real paper edge, and a slightly fuzzy die-cut outline.
- After you wrap it, confirm at the last frame at 1920 x 1080 that every main line is readable and reads left to right.
```

In the run: all five main lines read left to right at 1920 x 1080 (capitals 33 px high for COLD and BREW, 8 to 9 px for the other three). The two small lines do not read in the shot (about 6 px and 3 px). Both read in the close render.

## 08 Finish

```
Last pass: make it a photograph. The bottle and the glass are cold, so they carry condensation. The lens and the film leave their marks. Then render the final still of the last frame at 1920 x 1080 and show me. This one may take up to three minutes.

How to work on this step:
1. First write a short list of what a photographer would check to tell this picture from a real photo. Make each point something you can see or measure.
2. Build in small parts. Save the file after each part.
3. After each part, look through the shot camera. Then look close up.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing.
6. If you can fix a defect, fix it; do not just report it.
7. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Condensation: real geometry, about 1,500 drops on the bottle and about 1,500 on the short glass. Flattened spherical caps of water (IOR 1.333), most between 0.3 and 2.5 mm, in uneven clusters, more where the cold coffee is. None on the label and none on the cork.
- In an earlier version the drops read as a texture on the bottle. Check in the backlight that they read as cold, wet glass: single drops catch the sun, and the glass between them stays clear. If they do not, use fewer and smaller drops.
- Glass: very faint smudges in the roughness. No visible dirt.
- Lens, in the compositor: a soft bloom on the brightest highlights only, and a very small colour fringe toward the frame edges.
- Finish with a Python script on the rendered image: a gentle contrast curve, a natural vignette of about a third of a stop in the corners, and fine film grain that is strongest in the mid tones and visible only when you look for it (about 2 levels out of 255 in the mid tones). Write the script so that it can finish a whole folder of frames with a different grain pattern on each frame. Write the result to out/final.png.
- Render: about 300 samples with adaptive sampling and the denoiser, enough light bounces for glass inside glass (about 24 for transmission), and a clamp on indirect light to stop fireflies.
```

In the run: `out/final.png`, 1920 x 1080, 300 samples. The builder wrote the finish script [scripts/finish_frames.py](scripts/finish_frames.py) in this step.

### 08 Follow-up 1

```
This reads as a photograph: the drops, the lens and the grain all work, and I accept the limits you listed. One change. In the finished picture the coffee is a little too light, most of all in the short glass, so it starts to read as tea. The targets I gave you earlier were single points and were too bright; that was my error. As medians of each region in out/final.png, I measure the bottle's shoulder at (0.43, 0.19, 0.07), the coffee below the label at (0.40, 0.17, 0.03) and the coffee in the short glass at (0.48, 0.26, 0.13). I want about (0.35, 0.18, 0.09) for the shoulder, about (0.31, 0.17, 0.09) below the label and about (0.30, 0.17, 0.11) in the glass. Raise the absorption of the one coffee that both vessels share (my estimate is about 30% more) and keep its colour ratio unless the blue needs a little less. Change nothing else: no lights, no exposure, no scatter. Then render the final still again with the same settings, finish it, and write out/final.png.
```

> Why it was sent: the finished still was measured against the reference picture as region medians. Reference: shoulder (0.35, 0.18, 0.09), below the label (0.31, 0.17, 0.09), glass (0.29, 0.17, 0.11). This run: (0.43, 0.19, 0.07), (0.40, 0.17, 0.03), (0.48, 0.26, 0.13). The targets in the three follow-ups of step 05 came from small point samples of the reference picture and were about 25% too bright, so the builder had met targets that were wrong. This was the fourth coffee adjustment of the run. The grain measured 1.7 levels (standard deviation, plain wall), inside the "about 2 levels" target.
>
> Result: absorption 39.0 / 59.8 / 53.0 per metre (was 30 / 46 / 54). Shoulder (0.33, 0.14, 0.09), below the label (0.31, 0.13, 0.05), glass (0.42, 0.22, 0.13). The glass did not reach its target: the ice displaces a third of its coffee, so one coffee cannot bring both vessels to the same value.

## 09 Final setup

```
Set up the final shot: 1920 x 1080, 30 fps, 8 seconds, the push-in from the previs. During the move, pull the focus from the beans in front to the label on the bottle. Choose the Cycles samples, with denoising, so that one frame takes about a minute on the GPU: render frames 1, 120 and 240 as tests and tell me the time of each. Then render frames 120, 121 and 122 and check that the denoised picture does not flicker between them. Save the scene as final.blend with the output set to render/####.png. I'll start the full render from the terminal.

How to work on this step:
1. Measure instead of guessing. Print what the frame cuts at the first and at the last frame of the camera move.
2. Look at the result before you answer. Name what is wrong, fix it, then look again.
3. If you can fix a defect, fix it; do not just report it. At the end, tell me only what you could not fix, and why.

Technique notes for this step:
- Focus pull: on the beans until about frame 45, on the label from about frame 120, smooth in between. Keep f/4.
- Take each frame's render time from the RenderTime stamp in the PNG metadata, not from the wall clock.
- Confirm that each test frame used the sample count you set, and that no time limit cut it short.
- Check frames 1, 120 and 240: nothing important is cut, nothing pokes through the tabletop, and the headline area of the last frame is still plain wall.
- Give me the exact terminal command for the full render.
```

Then run the full render from the terminal, in the build folder:

```
blender -b final.blend -a -- --cycles-device METAL
```

(`METAL` is for Apple Silicon. Use the device for your machine.) Frames land in `render/`.

In the run: 500 samples at most, noise threshold 0.035, denoiser on. Test frames 55.0 s, 56.5 s and 60.0 s. Frames 120 to 122 flickered: sun glints on the drops switched on and off. A clamp on direct light at 16 cut the flicker on the bottle's shoulder from 3.9 to 1.5 levels per pixel. See [RUN-LOG.md](RUN-LOG.md).

## 10 Ad

Put `CormorantGaramond.ttf`, `CormorantGaramond-Italic.ttf` and `Montserrat-ExtraBold.ttf` in `fonts/`.

```
The full render is done in the render folder. Now make the ad from it.
- Finish every frame with your finish script into the folder final, then make out/shot.mp4 (8 s, 30 fps).
- A still ad from the last finished frame: a small line SMALL BATCH COLD BREW, the headline "Slow, then cold." and below it "Steeped for eighteen hours. Poured over ice." Use Cormorant Garamond and Montserrat from the fonts folder. Put the text in the plain wall area in the upper right, never over the bottle, the glass or a prop. Build it as an HTML page and screenshot it with headless Chrome into out/ad.png. Start Chrome from a small python3 script with subprocess; a direct call is not allowed here.
- A motion ad: out/motion-ad.mp4 from the finished frames, with the same text fading in over the last 3 seconds.
- Measure where the text sits against the bottle, the glass and the props in the last frame; do not place it by eye. Pick the text colour from the wall behind it so that it reads clearly.
```

In the run: `out/shot.mp4`, `out/ad.png` and `out/motion-ad.mp4`, with no follow-up. The builder wrote [scripts/ad.html](scripts/ad.html) and [scripts/shoot.py](scripts/shoot.py) in this step.
