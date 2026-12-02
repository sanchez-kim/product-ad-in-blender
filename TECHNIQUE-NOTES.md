# Technique notes

The working rules and technique notes that the prompt list carries, grouped by step, with the reason behind each one where the run's record gives one. The exact wording is in [PROMPTS.md](PROMPTS.md). The lines marked "Added by the run" come from the follow-ups and from the builder's replies. They were not in the planned prompts.

A fresh session knows nothing about the scene before it starts. The technique notes are all it gets, so they carry what was learned when the reference picture was built, and from one earlier try of the prompt list.

## Rules on how to work

One rule for the whole job, in the first prompt: in the shell the builder has python3, ffmpeg and ffprobe only. It starts them directly, creates folders from Python and writes files with the Write tool. Reason: the builder's permissions allowed only these three commands in the shell.

The long form, for the steps that build or change the picture (04 light, 05 materials, 06 set, 07 label, 08 finish). The wording differs a little from step to step; this is the form of steps 04, 07 and 08:

1. First write a short list of what a photographer would check to tell this picture from a real photo. Make each point something you can see or measure.
2. Build in small parts. Save the file after each part.
3. After each part, look through the shot camera. Then look close up.
4. After each look, name the three things that most give the picture away as CG. Fix them, then look again. Do at least two rounds.
5. Measure instead of guessing.
6. If you can fix a defect, fix it; do not just report it.
7. At the end, tell me only what you could not fix, and why.

The short form, for the steps that set up the camera (02 previs, 09 final setup): measure instead of guessing, look at the result before you answer, fix what you can, and report only what you could not fix.

Why "save after each part": in version one, Blender crashed in the middle of a step and the unsaved work was lost (see [v1/PROMPTS.md](v1/PROMPTS.md)). In this run Blender crashed again, during step 06. The last save was about two minutes old, and the builder redid the beans in the same step.

Why "tell me only what you could not fix": every build reply in the run ended with that list. The GPU report that led to the first follow-up was on such a list, and so was the builder's explanation of the dull coffee that led to the long table.

## 02 Previs

- Plan the last frame first. It is the last frame of an ad, so it needs room for a headline. At the end of the move the whole bottle with its cork spans about 64% of the frame height, its centre at about 40% of the frame width, and the whole glass is in frame to its right.
- Keep the upper right of the last frame plain wall for the headline: about 35% of the frame width and 45% of its height. Later steps keep furniture and props out of it. Result: the ad text in step 10 went into that area, 76 px from the print and 74 px from the glass.
- The frame must not show the table's front edge or its side edges at any frame.
- Work out the camera position from those numbers; do not place it by eye.
- The room is a closed room at real sizes (about 3.9 x 6.6 x 2.6 m), with a window in the back wall and a low sideboard. The camera has an 85 mm lens on a 36 mm sensor, about 16 cm above the tabletop and almost level.

Added by the run:

- Check that the numbers you give fit together. The previs prompt asked for an 85 mm lens, a 24 cm bottle at 64% of the frame height and an end distance of 1.45 m. At 1.45 m the bottle fills 70.7%. The builder found the conflict, kept the 64% and stopped the move at 1.60 m.
- The table in the previs prompt (1.15 m wide, 1.6 m deep) was too short. It ended 30 cm behind the bottle. See "What is behind the coffee" below.

## 04 Light first, in grey

The step builds the light before any material, with every object plain matte grey. Reason, from the prompt: so that the light can be judged alone.

- Backlight: a sun lamp outside the back wall, about 22 degrees above the horizon and about 20 degrees to the left of the camera axis, warm (about 1.0, 0.83, 0.64). It reaches the tabletop through the window opening itself.
- Check with numbers and in the render that the bottle and the glass both stand in direct sun, neither in the other's shadow, and that no glazing-bar shadow crosses either of them.
- World: a sky texture at low strength (about 0.3), so the windows light the room and the world does not.
- The view through the window is neither black nor a flat white hole: a large, softly lit garden-coloured backdrop far outside, invisible to shadow rays so it cannot block the low sun.
- The side of the bottle that faces the camera is the shadow side, and the label sits there. A weak warm fill near the camera on the left, hidden from the camera, and a white bounce card on the right, outside the frame. The front of the bottle is clearly darker than its sunlit rim, but not black.
- Colour management: AgX. The sunlit tabletop is bright but not clipped.

What the grey step found: above about 21.5 degrees the window head shades the cork, and beyond about 20 degrees left the window's shadow edge reaches the corner of the last frame. The builder set the sun to 20.5 degrees up and 19 degrees left.

Added by the run:

- Read the render device from the RenderTime stamp in the PNG metadata, not from a speed test. The builder reported a fall-back to the CPU. Its first still carried 14.92 s, the same as after a restart with the GPU on for certain (14.62 s). Blender had been launched with the Cycles device override, which ignores the scene setting, so the builder's "GPU versus CPU" test compared the GPU with the GPU.
- Enable the GPU in Blender's Preferences yourself, before the run. In safe mode the add-on stops the builder from reading or changing the Preferences.

## 05 Materials and the coffee

Everything is made in Blender: no downloaded textures, models or HDRIs, and no AI image generator.

- Glass: about 3 mm walls, a thicker base, a rounded shoulder and a rounded base edge. IOR 1.5.
- The coffee touches the inside of the glass with no air gap. A way that renders cleanly: keep the liquid mesh about 0.5 mm inside the inner glass wall. Where the coffee touches the glass, give the glass's inner skin the relative IOR 1.5 / 1.333 = 1.125 (mark those faces with an attribute). Make the liquid's wall faces Transparent and only its top surface refractive (IOR 1.333). Put Volume Absorption inside the liquid.
- Sunlight passes through glass and coffee and tints the table. In every glass and liquid material, mix in a Transparent BSDF with Light Path "Is Shadow Ray" as the factor, tinted for the coffee. Reason: in a test, shadow caustics made the render about 14 times slower and gave no colour.
- Exposure: the oak in the sun reads as mid-brown oak, about 0.72 to 0.78 in the red channel of the display image, and nothing clips. Reach that with the exposure and the fill, not by changing the sun.
- The bottle's neck and lip are smooth. Check a crop at 1920 x 1080: no flat facets.
- Read render times from the RenderTime stamp in the PNG metadata.
- Cork: slightly tapered, with a chamfer, fine pits and soft grain. No network of crack lines.
- Oak: staves about 9 cm wide that run away from the camera, each with its own offset. For each stave, take the ring pattern from a centre far outside the board, so the lines are long and nearly straight with a slight arc. Vary the ring width. Pores as short dark dashes along the grain, a few pale flecks, fine seams between the staves. It must not look like even stripes or like contour lines on a map (version one's oak read as both, in turn).
- Plaster: warm off-white with a very soft bump.
- Before the final still, render close-ups of the cork, the edge of the liquid, the base of the glass and the oak, and fix what looks wrong.

Added by the run, from follow-up 1:

- The coffee level sits at the top of the shoulder, where the neck begins, so the neck is clear glass with air in it. The first bottle was full to the neck (494 ml), with 148 ml more in the glass.
- Hide the fill panel from reflections. It showed on the front of the bottle as two hard-edged white bars, which read as a studio softbox where the label sits. The follow-up asked instead for one soft, narrow highlight along the left side, as from a window.
- The shoulder is one smooth curve: two tangent arcs, convex 28 mm where it leaves the body, then concave 20 mm into the neck, and a lip ring 3 mm proud of the neck. The first shoulder was a straight cone, with a visible corner where it met the body.
- Table shadows about 3 stops under the sunlit oak. The builder had raised the fill from 5 W to 65 W, which left them 2.2 stops under and the picture flat. This target is for the shadows of opaque things only. Where the sun passes through coffee, the shadow is lighter and amber. The builder had darkened sunlight through the coffee for shadow rays to reach 3 stops everywhere, and follow-up 2 removed that.

### What is behind the coffee

This is the main lesson of the run. A clear liquid has no light of its own. It shows what stands behind it.

The prompt asked for "dark cold brew that glows amber where the backlight passes through it". The prompt list put the glow down to the backlight, and never said what must stand behind the coffee. With the camera 16 cm above the table and the table ending 30 cm behind the bottle, sunlit oak stood behind only the lowest 2 to 3 cm of the bottle. Everything higher had a shaded wall behind it.

What the run tried, in order:

1. Darker or lighter absorption. Lightening the coffee to lift the shoulder and lower third pushed the body above its target. The regions stayed near the body's value: shoulder (0.21, 0.13, 0.12) and lower third (0.22, 0.14, 0.12), against a target near (0.41, 0.20, 0.10).
2. Forward scatter in the coffee (the operator's idea). It lifted every region by the same amount, because both vessels stand wholly in the sun. The builder judged it on check renders: 0.4 per metre read as clear and dark with a glow, 0.8 as flatter, like tea, 1.2 and above as milky. It stopped at 0.45 per metre, with every region at about 0.28 to 0.30 in red.
3. A longer table. The lowest 2 cm of the bottle, with sunlit oak behind, already read (0.44, 0.20, 0.08). So the table became a long dining table, 1.60 x 2.66 m, with 1.36 m of it behind the bottle. Its far edge crosses the bottle 74 to 75 mm above the base, and that part of the tabletop is in the sun. The lower third of the bottle then read (0.40, 0.17, 0.02) and the body 0.21 in red. Camera, bottle and glass did not move.

Measured after the run, the table's far edge crosses the bottle about 29% of the way up in the reference picture, and about 10% in the run's third materials picture (`out/materials_f240_v3.png`). In the reference picture the amber at the shoulder also has a bright wall behind it, so the table is not the only bright thing behind that coffee.

Two side effects of the long table: the window's transom would have thrown a 12 cm shadow band across the table behind the bottle, so the builder removed it, and the fill panel had to rise 30 cm to clear the tabletop.

### Targets for the coffee

- Give targets as numbers, not words. The words "nearly black-brown" gave a coffee about half as bright in red as the reference picture.
- Measure the targets over areas, not at single points. The targets of the first three follow-ups came from small point samples of the reference picture and were up to a third too bright (in red: 17% and 32% at the bottle's two places, 7% in the glass). As region medians, the reference picture measured shoulder (0.35, 0.18, 0.09), below the label (0.31, 0.17, 0.09) and glass (0.29, 0.17, 0.11), and the last coffee follow-up took its targets from these. With absorption raised to 39.0 / 59.8 / 53.0 per metre (red / green / blue), the builder reported both bottle regions on their red targets: shoulder 0.33, below the label 0.31.
- One coffee for both vessels cannot bring the bottle and the short glass to the same value. The ice displaces a third of the coffee in the glass (99 ml of 148 ml), so light crosses less of it. The glass stopped at 0.42 in red against 0.30.

## 06 Set

- Ice: about 10 rounded cubes, some above the coffee. Clear outside, at most a faint, streaky white core and a few cracks. Cut each cube's space out of the liquid with a boolean, the cutter a little larger than the cube. Ice IOR 1.31 above the coffee, and the relative IOR 1.31 / 1.333 = 0.983 below the surface. After the booleans, check from the geometry which liquid faces are still the top surface.
- Napkin: fold a flat sheet with a cloth simulation, then give it about 0.6 mm thickness, a weave of about 1 mm and a little translucency. Warm natural linen. Keep it out of the line between the sun and the glass, and check that it does not turn blue-grey in the backlight.
- Beans: every bean has its own size and a crease. Fill the scoop and scatter about 35 loose beans. Rest each bean on the surface under it.
- Scoop: pale beech, a rounded bowl and a shaped handle. Turn it so that it still reads as a scoop when it is blurred, not as a cup.
- Room: the blur hides fine detail, so spend the effort on real sizes, clear silhouettes and colour. Keep the lamp and the plant away from the area right behind the bottle, and keep everything out of the headline area.
- Lens: 85 mm at f/4, focus on the front of the bottle where the label sits, 9 aperture blades.

What the run found:

- The front layer is only mildly blurred: a blur circle of about 7 px at 960 wide for the scoop, against 21 px for the room. The nearest table surface in frame is 1.23 m from the lens, with focus at 1.57 m. A stronger front blur needs a wider aperture (f/2 would double it) or a prop closer to the lens.
- The plant shows only its crown, because the headline area starts 0.92 m above the floor at that spot.

## 07 Label

- Size: about 70 mm wide and 78 mm tall on the bottle, wrapping at most 125 degrees. Draw it at about 40 pixels per millimetre.
- Cap heights on the bottle: COLD and BREW about 11.5 mm each, on two lines; the other main lines 2.2 to 3 mm; the last small line about 1 mm.
- Paper: kraft with mottling, thousands of fine fibres and a few dark specks, drawn by the script. No photo and no scan.
- Ink: like letterpress. Slightly soft, slightly uneven edges, and a density that changes where fibres reject the ink. A thin keyline border.
- A height map (fibres up, ink pressed in) as a bump. The label is matte, has a real paper edge and a slightly fuzzy die-cut outline.
- After you wrap it, confirm at the last frame at 1920 x 1080 that every main line is readable and reads left to right.

What the run found:

- All five main lines read at 1920 x 1080. The two small lines do not: their capitals are about 6 px and 3 px high in the shot. They read in the close render.
- The letterpress relief barely shows (ink pressed in 27 micrometres, fibres up to 21 micrometres), because the soft front fill lights the label. It shows only at a grazing angle. The builder chose not to deepen it.
- The paper is opaque, so the part of the bottle's shadow behind the label turns neutral dark instead of amber.

## 08 Finish

- Condensation as real geometry: about 1,500 drops on the bottle and about 1,500 on the short glass. Flattened spherical caps of water (IOR 1.333), most between 0.3 and 2.5 mm, in uneven clusters, more where the cold coffee is. None on the label and none on the cork.
- Check in the backlight that the drops read as cold, wet glass: single drops catch the sun, and the glass between them stays clear. Reason: in an earlier version the drops read as a texture on the bottle.
- Glass: very faint smudges in the roughness. No visible dirt.
- Lens, in the compositor: a soft bloom on the brightest highlights only, and a very small colour fringe toward the frame edges.
- Finish with a Python script on the rendered image: a gentle contrast curve, a vignette of about a third of a stop in the corners, and fine film grain that is strongest in the mid tones (about 2 levels out of 255). The script finishes a whole folder of frames with a different grain pattern on each frame. See [scripts/finish_frames.py](scripts/finish_frames.py).
- Render: about 300 samples with adaptive sampling and the denoiser, about 24 transmission bounces for glass inside glass, and a clamp on indirect light against fireflies.

What the run found:

- With mirror-smooth water and glass, the sun's reflection in a drop was smaller than 300 samples could find, and no drop lit up. The builder gave the reflections on drops and glass a little spread. Refraction stays sharp.
- Only some drops catch the sun, because the sun is behind the bottle. The drops on the camera side of the bottle are mostly quiet beads over the dark coffee.
- The vignette darkens the headline area toward the top right corner (red from 0.57 down to 0.49). It is still plain wall.
- The grain measured 1.7 levels on the plain wall of the still, and 2.0 levels in the mid tones over the finished frames.

## 09 Final setup

- Focus pull: on the beans until about frame 45, on the label from about frame 120, smooth in between. Keep f/4.
- Take each frame's render time from the RenderTime stamp in the PNG metadata, not from the wall clock.
- Confirm that each test frame used the sample count you set, and that no time limit cut it short.
- Render three frames in a row (120, 121, 122) and check that the denoised picture does not flicker between them.
- Check frames 1, 120 and 240: nothing important is cut, nothing pokes through the tabletop, and the headline area of the last frame is still plain wall.
- Ask for the exact terminal command, and run the long render from the terminal.

What the run found: the sun glints on the drops switched on and off between frames 120 and 122. The cause was rare, very bright samples of direct sun, not the denoiser or the adaptive sampling. A clamp on direct light at 16 cut the flicker on the bottle's shoulder from 3.9 to 1.5 levels per pixel, and over the whole frame from 0.66 to 0.47. On the short glass it went only from 2.1 to 1.7. Some flicker remains there.

## 10 Ad

- Finish every frame with the finish script, then encode the shot.
- Build the still ad as an HTML page and screenshot it with headless Chrome, started from a small python3 script with subprocess. Reason: the builder's shell allows python3, ffmpeg and ffprobe only. Version one hit this limit (see [v1/PROMPTS.md](v1/PROMPTS.md)).
- Measure where the text sits against the bottle, the glass and the props in the last frame; do not place it by eye.
- Pick the text colour from the wall behind it. In the run the wall there is #8b7f71, a mid tone, and the builder chose dark ink, #17120d. The contrast is 4.2 to 5.3 : 1.
- Check the size of the screenshot. The first one came out 1920 x 1167 for a 1080 viewport. The builder's own check caught it. [scripts/shoot.py](scripts/shoot.py) exits with code 2 when the size is not 1920 x 1080.

What the run found: with the text fading in over the last 3 seconds of an 8 second shot, the text reaches full strength only on the last frame. A hold needs a shorter fade or a longer shot.
