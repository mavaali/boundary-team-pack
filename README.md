# boundary-team-pack

A drop-in package that installs [Boundary](https://github.com/mavaali/boundary) and wires it into [Microsoft Scout](https://aka.ms/scout) so a team can dispatch tool-calling agents — with envelopes, ambiguity halts, and Third Umpire grading — directly from Scout via `/boundary`.

## What you get

- **`boundary` CLI** — installed via `pipx` from the public Boundary repo.
- **Two Scout skills**:
  - `/boundary` — Fielding Coach proposes an envelope, you approve, agent runs, Third Umpire grades.
  - `/boundary-review` — Process the ambiguity-halt queue from headless scheduled runs.
- **Helper script** at `~/.boundary/bin/scan_scout_events.py` — drains Boundary completion events into Teams-ready summaries.
- **Automation spec** for a "Boundary event drain" Scout automation (you register it manually — Scout has no CLI for automations yet).

## Requirements

- Python 3.10+
- macOS or Windows (Linux: CLI works, but headless scheduling does not)
- Microsoft Scout installed and signed in
- `gh` CLI signed in (`gh auth login`) — Boundary uses your GitHub Copilot token by default, no extra API keys needed
- Teams relay enabled in Scout (only if you want event-drain DMs)

> Optional: if you want to run Boundary against `--client together` or `--client anthropic` instead of GitHub Copilot, set the corresponding `TOGETHER_API_KEY` / `ANTHROPIC_API_KEY` env var.

## Install

```bash
git clone https://github.com/mavaali/boundary-team-pack.git
cd boundary-team-pack
python install.py        # Windows
python3 install.py       # macOS / Linux
```

`install.py` works the same on macOS and Windows. Use `python install.py --dry-run` to preview.

After install, **restart Scout** so it picks up the new skills, then:

1. Add the **Boundary event drain** automation in Scout (`Settings → Automations → New`). The installer prints the schedule + model + prompt-file path.
2. Try `/boundary <some prompt>` in Scout.

## What lives where

| Component | Path |
|-----------|------|
| `boundary` CLI | wherever `pipx` puts user binaries (`~/.local/bin` on macOS, `%USERPROFILE%\.local\bin` on Windows) |
| Skills | `~/.copilot/m-skills/boundary/` and `~/.copilot/m-skills/boundary-review/` |
| Event scanner | `~/.boundary/bin/scan_scout_events.py` |
| Boundary state | `~/.boundary/` (history.db, transcripts/, events/, scheduler-tasks/, scheduler-logs/) |

## Headless scheduling

Boundary 0.5.0+ supports headless schedules on:

- **macOS** via `launchd`
- **Windows** via Task Scheduler (`schtasks.exe`, user scope)

Schedule a recurring run:

```bash
boundary schedule install path/to/schedule.yaml
boundary schedule list
boundary schedule uninstall <name>
```

Linux is intentionally unsupported for headless mode — use `boundary run` or `boundary fielding-coach` directly there.

## Updating

```bash
cd boundary-team-pack
git pull
python install.py
```

This refreshes the skills + bin + reinstalls the latest CLI from the Boundary main branch. Pin a tag instead by editing `PIPX_PACKAGE` in `install.py`.

## Uninstall

```bash
pipx uninstall boundary
rm -rf ~/.copilot/m-skills/boundary ~/.copilot/m-skills/boundary-review
rm -rf ~/.boundary
```

(Disable the Scout automation in `Settings → Automations` first.)

## Privacy

- The event-drain automation **only** sends Teams DMs to the signed-in user's own self-chat.
- It **never** posts to channels, never reads transcript bodies, never calls `m_remember`.
- All Boundary state is local to `~/.boundary/`.
