# Run log

An account of the rebuild run, from the run's ledger and the builder's replies. Times are session time: how long the builder worked on each step, without the operator's reading time between steps. The pictures are not in this repository.

## Setup

- **Builder:** one headless Claude Code session, version 2.1.332, model `claude-fable-5-2`, effort `xhigh`. Its shell allowed python3, ffmpeg and ffprobe only.
- **Blender:** 5.0.1, driven through the MCP for Blender add-on in safe mode, with telemetry off. In step 01 the builder reported that the add-on was one protocol version behind its server (16 against 17).
- **Operator:** a second Claude Code session. It sent the prompts, judged each result against the reference picture and wrote every follow-up.
- **Hands off:** nobody edited the scene by hand. Every change to the picture was a prompt. The operator restarted Blender once (about 1 minute, for the GPU false alarm below), reopened the saved file after the crash and started the long render. None of that changed the scene.
- **Dates:** the run started on 2026-11-30. Step 09 ended on 2026-12-01. The long render and step 10 ran overnight into 2026-12-02.

## Steps

| # | Step | Min | Tool calls | Errors | Denials |
|---|---|---|---|---|---|
| 1 | 01 Reset | 0.5 | 6 | 0 | 0 |
| 2 | 02 Previs | 17.5 | 33 | 0 | 0 |
| 3 | 03 Animatic | 1.1 | 10 | 0 | 0 |
| 4 | 04 Light | 37.3 | 46 | 1 | 1 |
| 5 | 04 Follow-up 1 | 6.8 | 11 | 0 | 0 |
| 6 | 05 Materials | 39.4 | 75 | 0 | 0 |
| 7 | 05 Follow-up 1 | 22.9 | 19 | 0 | 0 |
| 8 | 05 Follow-up 2 | 11.3 | 15 | 0 | 0 |
| 9 | 05 Follow-up 3 | 14.1 | 16 | 0 | 0 |
| 10 | 06 Set | 57.2 | 81 | 0 | 0 |
| 11 | 07 Label | 24.5 | 57 | 5 | 5 |
| 12 | 08 Finish | 24.8 | 60 | 1 | 1 |
| 13 | 08 Follow-up 1 | 6.4 | 9 | 0 | 0 |
| 14 | 09 Final setup | 39.5 | 60 | 1 | 0 |
| | Total to the checkpoint | 303.4 | 498 | | |
| 15 | 10 Ad (after the long render) | 9.7 | 40 | 1 | 0 |
| | Total of the run | 313.1 | 538 | | |

To the checkpoint: nine planned steps took 241.9 min and five follow-ups took 61.5 min. The wall clock from the first prompt to the end of step 09 was about 5 h 12 min, with the operator's reading time between steps.

## Follow-ups and why

Five follow-ups. One was a false alarm about the GPU. Four concerned the coffee.

1. **04 Follow-up 1, a false alarm.** The builder reported that the Blender window rendered on the CPU. The operator measured 9.0 s on the GPU against 40.4 s on the CPU headless, restarted Blender with the GPU enabled by a start script, and asked for a re-render. The builder then read the RenderTime stamp of its first still: 14.92 s, the same as after the restart (14.62 s). The GPU had been in use from the start. Blender had been launched with the Cycles device override, so the builder's "GPU versus CPU" test compared the GPU with the GPU. Operator's error: it accepted the report without checking it inside the window.
2. **05 Follow-up 1, five points.** The bottle was full to the neck (494 ml, plus 148 ml in the glass). The coffee was black. The fill panel showed as two hard white bars on the bottle. The shoulder was a cone. The contrast was flat, after the fill went from 5 W to 65 W. Four of the five points were met. The coffee stayed dull: medians about 0.21 in red, against a target of 0.41. Operator's error: the step's note asked for "nearly black-brown".
3. **05 Follow-up 2, scatter.** The operator suggested forward scatter in the coffee, and asked the builder to remove a shadow cheat it had added to reach the operator's 3 stop shadow target. The scatter failed: it lifted every region by the same amount. The builder stopped at 0.45 per metre (about 1% of the absorption), because more read as tea, then as milk. The regions ended at 0.28 to 0.30 in red. Operator's errors: the scatter idea, and a shadow target that was too broad.
4. **05 Follow-up 3, a longer table.** Back to a clear coffee. The table became a long dining table, 1.60 x 2.66 m, with 1.36 m of it behind the bottle, so sunlit oak stands behind the lower third of the bottle. The clue came from the builder's own measurement: the lowest 2 cm of the bottle, with sunlit oak behind, read (0.44, 0.20, 0.08). Result: lower third (0.40, 0.17, 0.02), body 0.21 in red. The builder also removed the window's transom and raised the fill panel 30 cm. Accepted. Operator's error: the short table came from its previs prompt (step 02).
5. **08 Follow-up 1, darker coffee.** Absorption up 30% in red and green: from 30 / 46 / 54 to 39.0 / 59.8 / 53.0 per metre. Result: shoulder (0.33, 0.14, 0.09), below the label (0.31, 0.13, 0.05), glass (0.42, 0.22, 0.13). The glass target of 0.30 was not reachable with one coffee, because the ice displaces a third of it. Operator's error: its earlier targets came from small point samples of the reference picture and were about 25% too bright.

## Events

- **02 Previs, a conflict in the prompt.** The prompt's numbers cannot all hold: an 85 mm lens, 64% of the frame height and an end distance of 1.45 m. At 1.45 m the bottle fills 70.7%. The builder kept the 64% and stopped at 1.60 m.
- **04 Light, the sun.** The sun ended at 20.5 degrees up and 19 degrees left, instead of 22 and 20, because of the window head and the frame shadows.
- **04 Light, a denied Edit call.** The Edit call needed a permission prompt for a file in the project folder, and a headless session cannot answer one. Edit calls on the builder's own memory notes did succeed, so the tool itself was available. The lighting numbers did not go into the previs notes file.
- **06 Set, a crash.** Blender crashed inside `BVHTree.FromPolygons`, called by the builder's bean script (SIGBUS, main thread). The last save was about two minutes before the crash. The operator reopened `scene.blend` 11 s later by its own timing. The builder's record bounds the gap to under 27 s. The builder noticed the reconnect, checked the state and redid the beans in the same step. macOS also reopened an empty second Blender, and the operator closed it. The builder's context was compacted once during this step.
- **07 Label, five denials.** All were Edit calls on the builder's own `label/make_label.py`: unanswered permission prompts, as in step 04. The builder rewrote the file with the Write tool.
- **08 Finish, one denial.** A python3 one-liner, refused by the shell's path check.
- **10 Ad, one tool error.** The first headless Chrome screenshot came out 1920 x 1167 for a 1080 viewport. The builder's own check caught it, and the second try is 1920 x 1080.

## Final setup (step 09)

- 1920 x 1080, 30 fps, frames 1 to 240. 500 samples at most, noise threshold 0.035, denoiser on.
- Test frames, from their RenderTime stamps: frame 1 55.0 s, frame 120 56.5 s, frame 240 60.0 s. Frames 121 and 122 took 56.6 s each. The builder's estimate for 240 frames: about 3 h 50 min.
- **Flicker.** On frames 120 to 122 the sun glints on the drops switched on and off. The cause was rare, very bright samples of direct sun, not the denoiser. Fix: a clamp on direct light at 16. The flicker on the bottle's shoulder went from 3.9 to 1.5 levels per pixel, on the short glass from 2.1 to 1.7, and over the whole frame from 0.66 to 0.47.
- Focus pull: on the beans until frame 45, on the label from about frame 119, at f/4.
- The final still of step 08, `out/final.png`, was rendered before the clamp (300 samples, 1 min 24 s). The last frame of the sequence therefore has fewer small glints on the shoulder.
- Settings read from `final.blend` before the long render: 1920 x 1080, frames 1 to 240, 500 samples, threshold 0.035, denoiser on, direct clamp 16, indirect clamp 8, 16-bit PNG to `render/`.

After step 09 the run stopped at a checkpoint. The test frames, the grey animatic and the final still were reviewed. No change to the picture came from it. A start of the long render at midnight was scheduled, but that schedule ended when the operator's app restarted, before anything had rendered. The operator then started the render from the terminal:

```
Blender -b final.blend -a -- --cycles-device METAL
```

Frame 1 took 55.14 s by the render log, the same as the test frame (55.0 s), so the GPU was in use.

## The long render

- 13,665 s (3 h 47 min 45 s) for 240 frames, exit code 0. The estimate from the test frames was about 3 h 50 min.
- Per frame, from the render log: minimum 54.48 s, median 56.49 s, maximum 59.82 s. Sum 13,662 s.
- 240 files, `0001.png` to `0240.png`, none missing, 8.18 to 8.27 MB each, about 2.0 GB. No error lines in the render log.

## The ad (step 10)

- 9.7 min of session time (584 s), 40 tool calls, no follow-up.
- `final/`: 240 finished frames (628 MB). The builder measured the grain at 2.0 levels in the mid tones.
- `out/shot.mp4` and `out/motion-ad.mp4`: 1920 x 1080, 30 fps, 240 frames, 8.000 s, H.264, 29.4 MB and 29.0 MB. The operator checked them with ffprobe.
- `out/ad.png`: 1920 x 1080. The text block sits at x 1305 to 1819, y 169 to 362. Ink #17120d on a wall of #8b7f71, contrast 4.2 to 5.3 : 1 by the builder's measurement. Gaps: 76 px to the print, 74 px to the glass, 100 px to the right edge.
- Motion ad: the text fades in from 5.0 s and reaches full strength only on the last frame. There is no hold.

## Checks after the run

The operator ran these after the run. Nothing in the scene changed. The measurements were one-off inline scripts and were not saved. Only their results are here.

- **Flicker over the whole sequence.** Second difference between frames, 8-bit levels, on the raw frames, with regions fixed at the last frame's positions. No single-frame jumps. Mean over all frames (medians of each region): glass 2.36, bottle 1.37, table 0.53, plain wall 0.32. The glass rises from 1.42 (frames 2 to 60) to 2.76 (frames 181 to 239). The regions do not follow the push-in, so part of that rise can come from the vessels growing in the frame, not from more flicker.
- **Grain.** On the plain wall of finished frame 240 the grain shows no regular pattern. The strongest peak in the spectrum is the wall's shading at a 36 px period, which is also in the raw frame.
- **Motion ad text.** The text first shows at frame 156 (5.2 s). Its strength is 0.33 at 6.0 s and 0.68 at 7.0 s. It is at or above 0.70 from frame 213, so for the last 0.93 s.
- **Comparison with the reference picture** (the operator's view). Room, light direction, label and props are of the same kind. The run's coffee is less saturated and more red-brown than the reference picture's amber. The bottle shows a hard horizontal edge above the label, between a lighter and a darker zone. The reference picture frames the bottle larger. The run kept 64% of the frame height for the headline.
- **Correction of a note.** The operator's note to 05 Follow-up 3 said the table's far edge crosses the bottle about 38% of the way up in the reference picture. Measured on the pictures by pixel rows, it is about 29% in the reference picture and about 10% in the run's third materials picture (`out/materials_f240_v3.png`). In the reference picture the amber at the shoulder also has a bright wall behind it, so the table is not the only bright thing behind that coffee.

## Totals

- Session time: 313.1 min over 15 steps, 538 tool calls.
- Long render: 13,665 s (3 h 47 min 45 s).
- Together: about nine hours of machine time. That does not count the operator's own time, or the earlier try of the prompt list.

## Limits

- **One run.** The prompt list ran once on record. One run does not show that it works every time.
- **One product.** A still-life bottle and a glass on a table. No people and no pouring.
- **One model.** The builder ran on the strongest model we could use, `claude-fable-5-2`, at extra-high effort. Nobody tried these prompts on a weaker model.
- **A judge at every step.** Every follow-up needed judgment, and the operator gave it. The operator also made the errors listed above: a word that gave black coffee, point targets that were too bright, a scatter idea that failed, a short table and an end distance that did not fit in its previs prompt, and a GPU report it did not check.
- **What is not perfect.**
  - Some flicker is left in the glass (see the checks after the run).
  - The front blur is mild: about 7 px at 960 wide for the scoop, against 21 px for the room.
  - Two small lines on the label do not read in the shot: their capitals are about 6 px and 3 px high at 1920 x 1080.
  - The coffee in the glass is lighter than in the bottle: 0.42 in red, against 0.31 below the label.
  - The motion ad's text reaches full strength only on the last frame.
  - The operator also saw a hard horizontal edge on the bottle above the label.
