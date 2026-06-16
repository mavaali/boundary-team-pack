---
name: "boundary-review"
description: "Process the Boundary review queue interactively — open ambiguity halts from headless scheduled runs, resolve them with answers, optionally rerun. Use for '/boundary-review', '/br', 'check boundary queue', 'any open agent reviews', 'review queue', or 'what is stuck in Boundary'. Read-mostly with explicit resolve actions."
---

## Boundary review — Process the ambiguity halt queue

When a scheduled `boundary` run hits `ask_human(...)`, the question is queued in `~/.boundary/history.db`. This skill walks the user through the open queue and resolves items.

## Invocation

- `/boundary-review` or `/br` → list open items + offer to resolve one-by-one
- `/br <id>` → focus on a specific item
- `/br resolve <id> <note>` → resolve directly with a note
- `/br digest` → non-interactive morning digest (counts + open reviews)

## Steps for default `/boundary-review`

1. Run `boundary review-queue`
2. If output is "(no open reviews)" → say so, stop.
3. Parse the list. For each open item show:
   - Schedule name + persona
   - Question (full text, not truncated)
   - Options if present
   - Transcript path
4. Ask via `m_ask_user`: "Process which review?" with options being review IDs + "skip all"
5. For the chosen item:
   a. Read the transcript tail (last ~20 events) to give context. Use `jq`/`Select-String` or similar to surface the last few assistant + tool_result events.
   b. Ask via `m_ask_user`: "Your resolution?" — free-form text input
   c. Run `boundary review-queue resolve <id> "<note>"`
   d. Ask via `m_ask_user`: "Re-run the schedule now with this context?" yes/no
      - If yes → identify the schedule YAML from the schedule name (search common paths the user uses for schedules)
      - Run `boundary schedule-run <yaml>`
      - Surface Third Umpire verdict
6. Repeat for remaining items unless user said "skip all"

## Steps for `/br resolve <id> <note>`

Pass through. Surface confirmation.

## Steps for `/br digest` (non-interactive morning summary)

1. Run `boundary history --limit 10`
2. Run `boundary review-queue`
3. Summarize as a single message:
   ```
   Boundary overnight
   - Runs (24h): N total, X PASS, Y WARN, Z FAIL
   - Spend (24h): $0.XX
   - Open reviews: M
     - [#7] weekly-coverage / researcher: <question excerpt>
   - Failed runs: <list with transcript paths>
   ```
4. Do NOT auto-resolve anything in digest mode. List only.

## Output discipline

- Never paste a full transcript into chat. Quote at most 5-line excerpts.
- For long questions, show the full question (it's the only way to answer it well).
- Resolution notes should be plain text, no markdown. They are stored as-is.

## DO NOT

- Do not use this skill for ad-hoc agent dispatch (use /boundary).
- Do not modify the history.db directly — always go through `boundary review-queue resolve`.
- Do not call `m_remember` for individual review contents (they are already in the DB and may be sensitive).
- Do not auto-rerun schedules without explicit user confirmation.
- Do not send digest content via Teams/email tools without explicit user request — interactive-only by default.
