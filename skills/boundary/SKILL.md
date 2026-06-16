---
name: "boundary"
description: "Dispatch a tool-calling agent via Boundary: Fielding Coach proposes an envelope, the agent runs inside it, and Third Umpire grades the transcript. Use for '/boundary', '/boundary <prompt>', '/bd <prompt>', 'run an agent', or 'dispatch agent for X'. Wraps `boundary fielding-coach`. Does NOT replace scheduled runs — for those use `boundary schedule install`."
---

## Boundary — Dispatch a tool-calling agent

Wraps the `boundary` CLI, installed via `pipx install boundary`. Full docs: https://github.com/mavaali/boundary/blob/main/GUIDE.md

## Invocation

- `/boundary <loose prompt>` → Fielding Coach proposes envelope, user approves, agent runs, Third Umpire grades
- `/boundary run --persona X --task Y` → skip Fielding Coach, dispatch known persona directly
- `/boundary history` → show recent runs
- `/boundary review-queue` → show open ambiguity halts (or use /boundary-review)
- `/boundary schedule list` / `install <yaml>` / `uninstall <name>` → manage OS-scheduler entries (launchd on macOS, schtasks on Windows)
- `/boundary third-umpire <transcript>` → grade any transcript

## Workspace inference

If user does NOT specify `--workspace`, ask via `m_ask_user` with 2-3 most likely options based on conversation context (current working directory, recently mentioned project paths). Never silently guess.

## Steps for default `/boundary <prompt>`

1. Run `boundary fielding-coach "<prompt>" --workspace <path>` (no `--auto` — user approves)
2. Surface Fielding Coach's proposal verbatim. Ask via `m_ask_user`: "Dispatch this envelope?" with options ["yes", "no", "edit"]
3. If yes → rerun with `--auto` flag. Stream output.
4. If edit → ask user for the tightened prompt, rerun from step 1.
5. If no → stop.
6. After completion, surface:
   - Third Umpire verdict (PASS/WARN/FAIL)
   - Written file paths
   - Run ID for future reference
   - Spend ($, tokens)

## Steps for `/boundary run`

Pass through directly to `boundary run` with the user's flags. Surface envelope/spend/Third Umpire output.

## Steps for `/boundary history` / `review-queue` / `schedule *`

Pass through directly. Render output as markdown table or list.

## Steps for `/boundary third-umpire <transcript>`

If `<transcript>` is "last" or omitted, find latest:
- macOS/Linux: `ls -t ~/.boundary/transcripts/*.jsonl | head -1`
- Windows: `Get-ChildItem $HOME\.boundary\transcripts\*.jsonl | Sort-Object LastWriteTime -Desc | Select-Object -First 1`

Run `boundary third-umpire <path>`. Surface markdown report inline.

## Long-running runs

Fielding Coach dispatch can take 30s-10min. Run with `mode="async", detach: true` if the user is OK leaving Scout. Otherwise surface a progress message and let it block — give an "expected ~2 min" hint based on the proposal's max_iters (~5-15s per iter typical).

## Output discipline

- NEVER paste the full transcript into chat. Always show paths.
- For Third Umpire reports, show the verdict line + failed checks. Skip passing checks unless user asks.
- Do not auto-open written files; mention paths instead.

## DO NOT

- Do not invoke this skill for generic shell work or PR review (use other skills).
- Do not write files outside what Boundary writes (envelope handles it).
- Do not duplicate the Third Umpire check — `boundary fielding-coach`/`schedule-run` auto-grades.
- Do not call `m_remember` for transient run details (run IDs, transcript paths, costs of individual runs).
