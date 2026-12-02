# Prompts

For better first answers, append the rules and the technique notes in [RULES-AND-NOTES.md](RULES-AND-NOTES.md).

Paste these in order into one Claude Code session, in an empty folder with a `fonts/` subfolder. Blender is open and connected. After each part, look at the result before you go on. Each prompt already holds the fixes we had to add as follow-ups in the original run (listed at the end).

## 1. Reset

```
Blender is open and connected. Start from an empty scene: delete everything in it, then set the output to 1920 x 1080 at 30 fps.
```

Check: empty viewport, 1920 x 1080, 30 fps.

## 2. Previs

```
We're planning a product ad shot, and like a film crew we start with previs. The product is a 500 ml glass bottle of cold brew coffee, about 24 cm tall, on a wooden table, with a short glass of iced coffee next to it. Block out the scene with plain grey shapes at real sizes: the table, a wall about 60 cm behind the bottle, the bottle and the glass. Add a camera with a 58 mm lens, a little above the table and looking slightly down, with the bottle left of center and the glass to its right. Then animate an 8 second camera move: a slow push-in toward the bottle. The whole bottle and the glass must stay fully in frame at the end, with a little room above the cork and below the base. Show me the camera view at the start and at the end. Save the .blend file in this folder when you are done.
```

Check: grey blocks at real scale, a camera move of 240 frames, nothing cut off at the end.

## 3. Animatic

```
Render that camera move as a quick grey preview (Workbench, 960 x 540 is fine) and turn the frames into out/previs.mp4 with ffmpeg so I can check the timing. Save the .blend file when you are done.
```

Check: out/previs.mp4 is 8 seconds long.

## 4. Look

```
Now give everything real materials, made in Blender only, with no downloaded textures: clear glass with real thickness, dark cold brew that glows amber where light passes through it and is more amber where it is thin, a cork stopper, an oak table, and a matte plaster wall.

The oak is made of planks. On real oak planks the grain runs along the length of each plank as long, nearly straight lines with gentle waves, plus fine pores. Add a knot or two and keep the grain uneven, not regular like stripes, and not like contour lines on a map.

Switch to Cycles. Light it like a real morning: sunlight from a window on the left, outside the frame, so the window frame throws soft shadows on the wall and the table.

Aim the camera so the bottle sits centred in the last frame, with the whole bottle in frame and a little margin above the cork and below the base. The push may go further in as long as the whole bottle stays in the last frame. Update out/previs.mp4 to match the new camera move.

Save the .blend file in this folder after each part, so a crash can't wipe the work. Render one still of the last frame at 960 x 540 and show me. If a render would take more than about a minute, save the file and tell me instead.
```

Check: it reads as glass, coffee, oak and plaster in morning light.

## 5. Set

```
Now dress the set the way a product photographer would, so it feels like a real kitchen table and not a 3D scene. Put every new prop in a collection named Set.
- The short glass gets ice cubes and dark cold brew over ice, with the ice cubes visible, and stands on a folded linen napkin.
- A small wooden scoop with coffee beans sits in the front left, close to the camera, with a few beans spilled on the table.
- A potted plant stands at the back right.
- A white bounce card outside the frame on the right softens the shadows.
- Small imperfections: the beans are not all the same, the napkin is slightly wrinkled.

Use depth of field so the picture has three layers: a blurred front, a sharp bottle and a blurred back. No water drops on the bottle.

This is the last frame of an ad, so it needs room. End the push wide enough that the bottle sits a little left of centre and smaller in frame. Leave clear empty wall between the bottle and the plant for text later, and show more table in front. Lower the camera a bit so the scoop and the spilled beans sit fully in frame as the blurred front layer.

Save the .blend file after this part. Render the last frame at 960 x 540 and show me.
```

Check: the bottle is not cut off, the scoop is fully in frame, the iced coffee looks dark, not grey.

## 6. Experiment

```
Experiment: I want to know what matters more for realism, render effort or set design. Make two versions of the same frame at 960 x 540:
- A: hide the Set collection and spend the effort on the render instead: double the samples, add condensation drops on the bottle, a light haze in the room and film grain.
- B: show the Set collection with the normal settings and no drops, haze or grain.
Save them as out/experiment-A.png and out/experiment-B.png and tell me how long each render took. After that, put the scene back to version B.
```

Check: two images and two times. Compare them yourself before you read Claude's verdict.

## 7. Label

Put `Montserrat-Black.ttf` and `Montserrat-ExtraBold.ttf` in `fonts/` first. `scripts/make_label.py` shows one way to draw the label.

```
Design a label for the bottle: kraft paper with dark brown ink, no brand name, only these words: SMALL BATCH / COLD BREW / 18 HOUR STEEP / 500 ml. Use Montserrat from the fonts folder. Make the label as an image with Python, then wrap it around the bottle so the words face the camera. Keep all text inside the part of the label that faces the camera. Save the .blend file, then show me a close render of the label.
```

Check: the text reads straight and sharp on the front of the bottle.

## 8. Final setup

```
Set up the final shot: 1920 x 1080, 30 fps, 8 seconds. During the push-in, pull the focus from the beans in front to the bottle. Choose the Cycles samples, with denoising, so that one frame takes about a minute: render three test frames, tell me the time of each. Make sure the denoiser and the render use the GPU if there is one, and tell me which device rendered. Then save the scene as final.blend with the output set to render/####.png. I'll start the full render from the terminal.
```

Then run, from the terminal in this folder:

```
blender -b final.blend -a -- --cycles-device METAL
```

(`METAL` is for Apple Silicon. Use the device for your machine.) Frames land in `render/`.

## 9. Ad

Put `CormorantGaramond.ttf`, `CormorantGaramond-Italic.ttf` and `Montserrat-ExtraBold.ttf` in `fonts/`.

```
The full render is done in the render folder. Now make the ad from it.
- A still ad from the last frame: a small line SMALL BATCH COLD BREW, the headline "Slow, then cold." and below it "Steeped for eighteen hours. Poured over ice." Use Cormorant Garamond and Montserrat from the fonts folder, dark brown text on the empty wall, never over the bottle or the plant. Build it as an HTML page and screenshot it with headless Chrome into out/ad.png. Run Chrome from a small python3 script with subprocess, not directly from the shell.
- A motion ad: out/motion-ad.mp4 from the rendered frames, with the same text fading in over the last 3 seconds.
```

Check: out/ad.png and an 8 second out/motion-ad.mp4. Reference scripts: `scripts/shoot_ad.py`, `scripts/ad.html`, `scripts/motion_ad.sh`.

## What actually happened in the original run

These follow-ups were needed. Each is already folded into the prompts above.

- Part 4, crash: Blender crashed mid-step in the add-on's socket thread and the unsaved work was lost. We reopened the last saved file and redid the step. Now every part says to save the .blend after each part.
- Part 4, end frame: the end frame cut the bottle (Claude flagged it). Now the prompt asks for the whole bottle in frame with room above the cork and below the base.
- Part 4, oak: the first oak read as stripes. The second read as a contour map. Now the prompt says the grain runs straight along each plank, with gentle waves, pores and a knot.
- Part 4, framing: the bottle sat high and the push was only 25 cm. Now the prompt asks for a centred bottle and a longer push.
- Part 5, framing: the end frame was too tight for ad copy and cut the scoop. Now the prompt asks for empty wall for text and the scoop fully in frame.
- Part 5, glass: the iced coffee read grey. Now the prompt asks for dark cold brew over visible ice.
- Part 9, Chrome: the session could not start Chrome directly, because only python3, ffmpeg and ffprobe were allowed. Now the prompt says to run Chrome from a python3 script.
- Part 7, fonts: Claude flagged that the Montserrat license file was missing from `fonts/`. Add the license file next to the fonts.
