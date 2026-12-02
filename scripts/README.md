# Scripts

These are the scripts the builder wrote during the rebuild, copied as they were. They hold no absolute paths into the build folder: each script finds its files relative to its own place in the folder layout below. Your session writes its own scripts. Use these as a reference.

None of these scripts runs inside Blender. The scene was built with Blender 5.0.1, through code that the builder sent to Blender with the MCP for Blender add-on. That code is not in this repository, and neither is the step that wraps the label around the bottle.

## Folder layout

The scripts expect the layout of the build folder:

```
<build folder>/
  fonts/         the font files (not included, see below)
  label/         make_label.py
  finish/        finish_frames.py
  ad/            ad.html, shoot.py
  render/        the rendered frames 0001.png to 0240.png
  final/         the finished frames
  out/           the results
```

## Files

| File | Written in step | What it does | What it needs |
|---|---|---|---|
| `make_label.py` | 07 Label | Draws the kraft label from nothing: paper tone, fibres, specks, letterpress ink and a thin keyline, at 40 px per mm (70 x 78 mm). Writes `label_color.png`, a 16-bit height map `label_height.png`, an ink mask `label_ink.png`, `label_layout.json` and some crops for looking at, next to itself. Prints the cap height and width of each line. Any value in its parameter table can be changed on the command line, for example `python3 label/make_label.py wander=0.6`. | Python 3 with numpy and Pillow. Fonts in `../fonts/`: `Montserrat-Black.ttf`, `Montserrat-ExtraBold.ttf`, `CormorantGaramond-Italic.ttf`. The script sets the weight axis of the italic, so that file must be the variable font. |
| `finish_frames.py` | 08 Finish | The film finish: a vignette of a third of a stop in the corners (applied in linear light), a gentle S-curve and fine grain of about 2 levels of 255 in the mid tones. Takes one frame or a whole folder. Each frame gets its own grain pattern, seeded from the frame number in its file name. Reads 16-bit PNG at full depth. Usage: `python3 finish/finish_frames.py render final`. | Python 3 with numpy and Pillow. |
| `ad.html` | 10 Ad | The still ad, 1920 x 1080: the last finished frame with the three lines of text in the plain wall area. The text position and the ink colour (#17120d) were measured for this run's frame. Opened as `ad.html?overlay`, it shows the text alone on a transparent background, for the motion ad. | `../final/0240.png` and, in `../fonts/`, `CormorantGaramond.ttf`, `CormorantGaramond-Italic.ttf` and `Montserrat-ExtraBold.ttf`. The page sets the headline at weight 600 and the italic line at weight 500, so use the variable font files. |
| `shoot.py` | 10 Ad | Starts headless Chrome from python3 with subprocess and screenshots a local page at 1920 x 1080. `python3 ad/shoot.py ad/ad.html out/ad.png` writes the still ad. `--overlay` writes the text alone with transparency. `--dump-dom` prints the page after its scripts ran, with the fonts that loaded and where each line landed. Exits with code 2 if the screenshot is not 1920 x 1080. | Python 3 and a Chromium-based browser with the new headless mode. The path in `CHROME` at the top is Google Chrome on macOS. Change it for your system. |

## The encode step

The builder did not write the encode step as a file. It ran ffmpeg directly in step 10:

- `out/shot.mp4`: the 240 finished frames in `final/`, at 30 fps, as H.264.
- `out/motion-ad.mp4`: the same frames with the text overlay from `shoot.py --overlay` laid over them, fading in from 5.0 s to the last frame.

You need ffmpeg and ffprobe for this step.

## Fonts

The repository includes no font files. Download both families from Google Fonts and put them in `fonts/`:

- Montserrat (Black and ExtraBold): SIL Open Font License 1.1.
- Cormorant Garamond (regular and italic, variable fonts): SIL Open Font License 1.1.

Rename the files to the names above, or edit the names in the scripts. Keep each family's license file next to its fonts if you share the font files.
