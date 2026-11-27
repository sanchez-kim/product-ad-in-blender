# Cold brew ad: build it with Claude Code and Blender

Prompts and small scripts for building a photoreal product ad shot. The product is a 500 ml cold brew bottle on an oak table in morning window light. You go from previs to look, set, an A/B experiment, a label, an 8 second push-in with a focus pull, a still ad and a motion ad. Claude Code drives Blender through the MCP for Blender add-on. The prompts and the follow-ups are human direction: you steer, check each picture and ask for fixes.

**The core lesson:** what makes CG look real is mostly art direction, not render settings. Set props, three depth layers, motivated light, small imperfections and typography did more than doubling the samples. See [CHECKLIST.md](CHECKLIST.md).

## Requirements

- Blender 5.x. The original run used Blender 5.0.1.
- Claude Code, with a Claude subscription or an Anthropic Console account.
- The MCP for Blender add-on (needs Python 3.10 or newer and the `uv` package manager).
- For the ad: python3 with numpy and Pillow (label), Google Chrome (still ad), ffmpeg and ffprobe (motion ad).

## Install and connect

Facts below come from the add-on's own site and README, read on 2026-11-18. Check them again, because add-ons change.

1. Install the add-on and the Claude Code entry in one step: `curl -LsSf https://www.mcp-for-blender.com/install.sh | sh`. On Windows use `irm https://www.mcp-for-blender.com/install.ps1 | iex`.
2. Or install only the add-on: `uvx mcp-for-blender install-addon`. Manual install: download `addon.py` from the repository, then Preferences, Add-ons, Install, pick the file.
3. In Blender, open Edit, Preferences, Add-ons. Enable "Interface: MCP for Blender".
4. Add the server to Claude Code: `claude mcp add blender uvx mcp-for-blender`. The scope is `local` by default. Add `--scope user` to use it in all projects.
5. Restart Claude Code. Open Blender.
6. In Blender, press N in the 3D view. Open the "MCP for Blender" tab. The README says to click "Connect to Claude". The site docs say the server starts by itself and offers "Start MCP Server". Use the button the panel shows.

### Safe mode: recommended

By default the AI can run any Python code in Blender. The `execute_blender_code` tool runs arbitrary code. Save your work before you start.

Set `BLENDER_MCP_SAFE_MODE=1` in the MCP server environment. The add-on then checks scripts before they run and blocks risky code. For example:

```
claude mcp add --env BLENDER_MCP_SAFE_MODE=1 blender -- uvx mcp-for-blender
```

The add-on socket has no authentication or encryption. Keep it on localhost.

Telemetry is opt-in for content. A minimal anonymous record still goes out by default. Set `DISABLE_TELEMETRY=true` in the same environment to turn all of it off.

## How to run

1. Create an empty folder. Make a `fonts/` folder inside it and put the font files there (see Fonts).
2. Open Blender with an empty file. Hide the 3D view sidebar and set Material Preview shading, so the screenshots Claude takes look right.
3. Start Claude Code in the empty folder: `claude`. Keep one session for all parts.
4. Paste the prompts from [PROMPTS.md](PROMPTS.md) in order. Look at each result before you send the next prompt.
5. Edit nothing in Blender by hand. If something looks wrong, say so in the next prompt. That is how the fixes in PROMPTS.md came about.

Your results will differ from ours. Treat the prompts as a starting point.

For better first answers, add the rules and the technique notes in [RULES-AND-NOTES.md](RULES-AND-NOTES.md) to the prompts. In our test they took the same model to about the level of a stronger model on its first answers, with no follow-ups, at about 1.5 times the working time of the original prompts with their follow-up fixes.

## Render the final from the terminal

A full render takes much longer than a chat step, so render the saved file from the terminal. Put the flags after the file name. The settings come from the .blend file, so save first.

```
blender -b final.blend -a
```

On Apple Silicon, pass the device after `--`:

```
blender -b final.blend -a -- --cycles-device METAL
```

Tip: check which device renders. In our build, the saved device setting rendered on the CPU. The in-Blender test frames (about 63 s each) were almost certainly CPU times. The same frame rendered from the terminal without the flag took 61.5 s. With `-- --cycles-device METAL` the frames took about 11 s each, and all 240 frames finished in about 44 minutes. Time one frame, then compare it with the test frames Claude reported.

Then build the ads with the scripts below.

## Scripts

These are the scripts Claude wrote in the original run, cleaned up. Your session writes its own. Use these as a reference.

- `scripts/make_label.py <fonts_dir> <out_dir>`: draws the kraft paper label and the ink mask with Pillow.
- `scripts/ad.html`: the ad layout, 1920 x 1080. Copy it to `ad/ad.html` in your folder.
- `scripts/shoot_ad.py <project_dir> [--chrome PATH]`: runs headless Chrome from python3 and writes `out/ad.png` and three transparent text overlays.
- `scripts/motion_ad.sh <project_dir>`: ffmpeg command. It fades the text in over the last 3 seconds of the 8 second push-in.

## Fonts

The repo ships no font files. Download both from Google Fonts and put them in `fonts/`:

- Montserrat (ExtraBold and Black): SIL Open Font License 1.1.
- Cormorant Garamond (regular and italic): SIL Open Font License 1.1.

The scripts expect these names: `Montserrat-Black.ttf`, `Montserrat-ExtraBold.ttf`, `CormorantGaramond.ttf`, `CormorantGaramond-Italic.ttf`. Rename the downloaded files, or edit the names in the scripts. Keep each font's license file next to it if you share the font files. Do not sell the font files by themselves. Text set in these fonts in an image or video is a document made with the font, and the license does not restrict it.

## Credits

- MCP for Blender add-on, MIT license, an independent third-party add-on. It is not affiliated with or endorsed by the Blender Foundation. Project site: https://www.mcp-for-blender.com/
- Blender, GPL-licensed software from the Blender Foundation.
- Montserrat and Cormorant Garamond fonts, SIL Open Font License 1.1.

## License

The prompts, scripts and documents in this repo are MIT licensed. See [LICENSE](LICENSE). The fonts and the add-on keep their own licenses.
