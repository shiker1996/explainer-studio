# Explainer Studio

[简体中文](README.md) · **English**

Explainer Studio is a Codex skill for creating **Chinese-language explainer videos**. Start with a question, review the script and a short preview, then export a narrated MP4, a separate SRT subtitle file, and an editable project.

Remotion handles text, diagrams, subtitles, and compositing. Blender Cycles renders 3D scenes. You can skip Blender for 2D projects.

## Quick start

Install Python 3.11+ with pip and venv, Node.js 20+ with npm, FFmpeg, and ffprobe. Make sure a Chinese font is installed. Use Chrome or allow Remotion to download a browser. For 3D work, we recommend Blender 5.3. Krita is optional for editing textures.

Clone the repository and run the installer. If you downloaded the ZIP, extract it and run the last command from the directory containing `install.py`.

~~~sh
git clone https://github.com/shiker1996/explainer-studio.git
cd explainer-studio
python install.py ../video-workspace
~~~

On macOS or Linux, use `python3` if needed. You can replace `../video-workspace` with an existing workspace root. Windows has been tested. macOS and Linux remain unverified.

Open **video-workspace** in Codex, start a new conversation, and try this prompt.

> $explainer-studio Create a vertical explainer in Mandarin about why phones lose signal in underground garages. Follow one person riding an elevator down to the garage. Show me the proposed angle and video specs before writing the script.

The installer copies the skill to `.agents/skills/explainer-studio` and installs Python packages in `.explainer-studio/venv` inside the target workspace. It leaves global Python, workspace instructions, and Codex settings unchanged. It stops if the skill already exists. You can move the source repository after installation.

If the skill is missing, check that Codex opened the target workspace and restart Codex. See [Codex Skills](https://developers.openai.com/codex/skills/).

## What happens next

1. Agree on the audience, example, duration, and format. The default is vertical video at 720 × 1280 and 30 fps.
2. Review the research and script. Confirm the narration voice. The default is Yunxi at normal speed.
3. Codex creates the storyboard, animation code, and any 3D scenes. Review the first 30 seconds and the closing card before the full render.
4. Find the finished video, subtitles, and project files under `outputs/` in your workspace.

The template includes a handbook, report binder, plugin box, connector, and studio lighting. Edit `studio.json` in the generated project to customize the branding and closing card. Set `BLENDER_BIN` or `REMOTION_BROWSER_EXECUTABLE` to select a local executable.

**Privacy and dependencies.** Installation downloads Python packages from PyPI. The first build installs locked npm dependencies. By default, Edge TTS sends narration text to Microsoft for synthesis. For sensitive scripts, supply your own audio and timing data as described in the [production guide (Chinese)](skills/explainer-studio/references/production.md). Only run projects and scripts you trust.

## Optional MCP integration

The default CLI works independently of MCP and Anything2Explainer. The optional MCP server shares the CLI’s `workflow/studio.json` state file.

For a new installation, run this command instead of the basic install command.

~~~sh
python install.py ../video-workspace --mcp
~~~

For an existing installation, run these commands from the repository root on Windows.

~~~powershell
../video-workspace/.explainer-studio/venv/Scripts/python.exe -m pip install "mcp>=1,<2"
python install.py ../video-workspace --check --mcp
~~~

Merge the printed configuration into the target workspace’s `.codex/config.toml`. Preserve existing settings and enable the server only in trusted workspaces. If you move the workspace, recreate its virtual environment and update the absolute paths. See [Codex MCP](https://developers.openai.com/codex/mcp/).

## Verify the installation

Run these commands from the repository root on Windows.

~~~powershell
python install.py ../video-workspace --check
../video-workspace/.explainer-studio/venv/Scripts/python.exe -X utf8 tests/smoke.py ../video-workspace --render
~~~

On macOS and Linux, replace the virtual environment’s `Scripts/python.exe` with `bin/python`.

The smoke test checks approval gates and subtitle timing coverage. With `--render`, it also installs frontend dependencies in a temporary project, renders a five-second video with a silent audio track, checks the subtitles and closing frames, and removes the temporary files.

## Troubleshooting and removal

If installation stops before the skill directory appears, fix the reported dependency and rerun the installer. To uninstall, remove `.agents/skills/explainer-studio` and the installer-created `.explainer-studio` directory from the target workspace. Remove any MCP configuration you added. Keep `outputs/` to retain your projects.

## Attribution and licensing

This repository retains the [Anything2Explainer upstream license and attribution](skills/explainer-studio/references/UPSTREAM-LICENSE.txt). The upstream toolkit uses PolyForm Noncommercial 1.0.0. Review its scope and authorization requirements before commercial use. Remotion and other third-party components have their own licenses. No separate open-source license has been granted for the new code in this repository.
