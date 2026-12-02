# Cold brew ad: build it with Claude Code and Blender

Prompts, technique notes and scripts for a photoreal product-ad shot, built by Claude Code in Blender through the MCP for Blender add-on. The product is a 500 ml cold brew bottle on an oak table in a room, backlit by low morning sun. The steps go from a grey previs to light, materials, set, label, a photographic finish, an 8 second push-in with a focus pull, a still ad and a motion ad.

This is the second version, a rebuild. The first version is in [v1/](v1/). It still read too much as a render: the background, and the textures.

## The result

An 8 second push-in at 1920 x 1080 and 30 fps. A corked bottle of cold brew with a kraft label and a short glass of iced coffee stand on a long oak table. Low sun comes through a window in the back wall, toward the camera, and lights the coffee amber where sunlit oak stands behind it. The room behind is out of focus: a sideboard, a print, a lamp and a plant. Both vessels carry condensation, and the frames have a lens finish and fine film grain. From the last frame come a still ad with the headline "Slow, then cold." on the plain wall, and a motion ad with the same text fading in. It is close to the reference picture but not the same: the coffee is less saturated and more red-brown, and the bottle is framed smaller to leave room for the headline. The pictures are not in this repository.

**The core lesson:** a clear liquid has no light of its own. It shows what stands behind it. The coffee turned amber only when a longer table put sunlit oak behind it. Tuning the absorption and adding scatter did not get there. See [CHECKLIST.md](CHECKLIST.md) for the five checks this run gave.

## How the rebuild was run

- **Two sessions.** The builder is one fresh, headless Claude Code session. It knew nothing about the scene and got only the prompts. The operator is a second Claude Code session. It sent the prompts, judged each result against the reference picture and wrote every follow-up.
- **The reference picture** is a still of the same scene, built earlier in one direct session in Blender, without a prompt list. The technique notes in the prompt list carry what was learned in that build, and in one earlier try of the list.
- **Hands off.** Nobody edited the scene by hand. Every change to the picture was a prompt.
- **One prompt per step.** Ten planned steps. When a result missed, the operator sent a follow-up, with targets in numbers.

## The numbers

- 15 steps: 10 planned steps and 5 follow-ups. One follow-up was a false alarm about the GPU. Four concerned the coffee.
- 313 min of session time for the builder, 538 tool calls.
- 3 h 48 min for the long render of 240 frames, at a median of 56.5 s per frame.
- About nine hours of machine time in all.

The full account, with every step, error and correction, is in [RUN-LOG.md](RUN-LOG.md).

## What is in each file

- [PROMPTS.md](PROMPTS.md): the prompt list exactly as sent, with the five follow-ups in their places and the operator's reasons for each.
- [TECHNIQUE-NOTES.md](TECHNIQUE-NOTES.md): the working rules and technique notes of the prompt list, grouped by step, with the reasons behind them and what the run added.
- [CHECKLIST.md](CHECKLIST.md): five checks, each with the evidence from the run.
- [RUN-LOG.md](RUN-LOG.md): the setup, the steps with their times, the follow-ups and why, the events, the final setup, the long render, the ad, the checks after the run and the limits.
- [scripts/](scripts/): the builder's label script, frame-finishing script, ad page and screenshot script. See [scripts/README.md](scripts/README.md).
- [v1/](v1/): version one, kept as it was.

## Requirements

- Blender 5.x. The run used Blender 5.0.1.
- Claude Code, with a Claude subscription or an Anthropic Console account. The run used Claude Code 2.1.332.
- The MCP for Blender add-on (needs Python 3.10 or newer and the `uv` package manager).
- For the label, the finish and the ad: python3 with numpy and Pillow, a Chromium-based browser (the run used Google Chrome), ffmpeg and ffprobe.
- A GPU for Cycles. The run used the Metal device on Apple Silicon.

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

Telemetry is opt-in for content. A minimal anonymous record still goes out by default. Set `DISABLE_TELEMETRY=true` in the same environment to turn all of it off. The run used safe mode with telemetry off.

## How to try it yourself

1. Create an empty folder. Make a `fonts/` folder inside it and put the font files there (see Fonts).
2. Enable your GPU in Blender under Preferences, System, Cycles Render Devices. In safe mode the add-on stops Claude from reading or changing the Preferences.
3. Open Blender with an empty file and connect the add-on.
4. Allow only python3, ffmpeg and ffprobe in Claude Code's shell, or change the rule in the first prompt to match what you allow.
5. Pick a reference picture: one picture you trust, of the look you want.
6. Start Claude Code in the empty folder: `claude`. Keep one session for all steps.
7. Send prompts 01 to 09 from [PROMPTS.md](PROMPTS.md), in order. After each step, look at the result and compare it with your reference picture, in numbers and over areas.
8. If a result misses, say so in a follow-up and give the target in numbers. Edit nothing in Blender by hand.
9. Run the long render from the terminal (see below).
10. Send prompt 10 for the ad.

Your results will differ from ours. The follow-ups in PROMPTS.md were written for this run's results. Read them as examples, not as prompts to paste.

## Render the final from the terminal

A full render takes much longer than a chat step, so render the saved file from the terminal. Put the flags after the file name. The settings come from the .blend file, so save first.

```
blender -b final.blend -a -- --cycles-device METAL
```

(`METAL` is for Apple Silicon. Use the device for your machine.)

Check which device renders. Blender stamps each frame's render time into the PNG metadata (RenderTime). Compare the time of frame 1 with the test frames the builder reported. In the run, the test frames took 55.0 s to 60.0 s at 500 samples at most, and frame 1 of the long render took 55.14 s, so the GPU was in use. A speed test in the Blender window misled the builder once: see [RUN-LOG.md](RUN-LOG.md).

## Limits

- One run. It ran once on record, and one run does not show that it works every time.
- One still-life product. No people and no pouring.
- The builder ran on the strongest model we could use (`claude-fable-5-2`) at extra-high effort. Nobody tried these prompts on a weaker model.
- It needs a judge at every step. In this run the operator judged, and the operator made errors that cost follow-ups.
- It is not perfect. Some flicker is left in the glass. The front blur is mild. Two small lines on the label do not read in the shot. The coffee in the glass is lighter than in the bottle. The motion ad's text reaches full strength only on the last frame.

Details are in [RUN-LOG.md](RUN-LOG.md), "Limits".

## Fonts

The repository includes no font files. Download both families from Google Fonts and put them in `fonts/`:

- Montserrat (Black and ExtraBold): SIL Open Font License 1.1.
- Cormorant Garamond (regular and italic, as variable fonts): SIL Open Font License 1.1.

The scripts expect these names: `Montserrat-Black.ttf`, `Montserrat-ExtraBold.ttf`, `CormorantGaramond.ttf`, `CormorantGaramond-Italic.ttf`. Rename the downloaded files, or edit the names in the scripts. Keep each font's license file next to it if you share the font files. Do not sell the font files by themselves. Text set in these fonts inside a rendered picture is a document made with the font, and the license does not restrict it.

## Credits

- MCP for Blender add-on, MIT license, an independent third-party add-on. It is not affiliated with or endorsed by the Blender Foundation. Project site: https://www.mcp-for-blender.com/
- Blender, GPL-licensed software from the Blender Foundation.
- Montserrat and Cormorant Garamond fonts, SIL Open Font License 1.1.

## License

The prompts, scripts and documents in this repo are MIT licensed. See [LICENSE](LICENSE). The fonts and the add-on keep their own licenses.

## Version one

[v1/](v1/) holds the first version: its prompts, rules and technique notes, checklist and scripts, unchanged. See [v1/README.md](v1/README.md) for what it was and why it was rebuilt.
