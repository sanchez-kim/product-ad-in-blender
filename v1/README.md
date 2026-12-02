# Version one

This folder holds the first version of the project, unchanged: [PROMPTS.md](PROMPTS.md), [RULES-AND-NOTES.md](RULES-AND-NOTES.md), [CHECKLIST.md](CHECKLIST.md) and [scripts/](scripts/).

## What it was

The same product ad shot, in nine parts: reset, previs, animatic, look, set, an A/B experiment, label, final setup and ad. One Claude Code session built it on Claude Opus 5.5, from the prompts and their follow-up fixes. The scene was a bottle and a glass on an oak table, with a plaster wall about 60 cm behind the bottle, morning light from a window on the left outside the frame, and no drops on the bottle. The 240 frames of the final shot rendered in about 44 minutes from the terminal.

Its lesson, in its own checklist, was that art direction mattered more than render settings in that frame: in the A/B experiment, the frame with the dressed set read as more real than the frame with double samples, drops, haze and grain.

RULES-AND-NOTES.md also holds a small test from that time: rules on how to work and technique notes, appended to the prompts of the same model.

## Why it was rebuilt

Looked at again next to recent examples, it still read too much as a render: the background, and the textures.

The rebuild at the top of this repository changes the scene, not only the settings. It puts the table in a real room, lights it from behind through a window in the back wall, and adds condensation, a letterpress-style label with paper fibres and a photographic finish. Two of version one's choices did not carry over to the new picture: the light from a side window, and no drops on the bottle.

## Using these files

The install steps in the [top-level README](../README.md) apply here too. In this folder, the prompts link to RULES-AND-NOTES.md. The scripts, cleaned up after the run:

- `scripts/make_label.py <fonts_dir> <out_dir>`: draws the kraft paper label and the ink mask with Pillow.
- `scripts/ad.html`: the ad layout, 1920 x 1080. Copy it to `ad/ad.html` in your folder.
- `scripts/shoot_ad.py <project_dir> [--chrome PATH]`: runs headless Chrome from python3 and writes `out/ad.png` and three transparent text overlays.
- `scripts/motion_ad.sh <project_dir>`: ffmpeg command. It fades the text in over the last 3 seconds of the 8 second push-in.

Version one's fonts: Montserrat (ExtraBold and Black) and Cormorant Garamond (regular and italic), as `Montserrat-Black.ttf`, `Montserrat-ExtraBold.ttf`, `CormorantGaramond.ttf` and `CormorantGaramond-Italic.ttf` in `fonts/`.
