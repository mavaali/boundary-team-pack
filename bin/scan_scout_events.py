#!/usr/bin/env python3
from __future__ import annotations

import json
import pathlib
import re
import shutil
from html import escape


def section(text: str, heading: str) -> str:
    pattern = rf"## {re.escape(heading)}\s*(.*?)(?=\n## |\Z)"
    match = re.search(pattern, text, re.S)
    return match.group(1).strip() if match else ""


def strip_markdown_emphasis(text: str) -> str:
    return re.sub(r"[*_`]+", "", text).strip()


def markdown_table_to_html(text: str) -> str | None:
    lines = [line.strip() for line in text.splitlines() if line.strip().startswith("|")]
    if len(lines) < 3:
        return None
    header = [strip_markdown_emphasis(cell) for cell in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [strip_markdown_emphasis(cell) for cell in line.strip("|").split("|")]
        if len(cells) == len(header):
            rows.append(cells)
    if not rows:
        return None
    head_html = "".join(f"<th>{escape(cell)}</th>" for cell in header)
    row_html = []
    for row in rows:
        row_html.append("<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>")
    return (
        "<table>"
        f"<thead><tr>{head_html}</tr></thead>"
        f"<tbody>{''.join(row_html)}</tbody>"
        "</table>"
    )


def markdownish_to_html(text: str) -> str:
    text = strip_markdown_emphasis(text)
    text = re.sub(r"\[DATA\]|\[HYPOTHESIS\]|\[TRAINING\]", lambda m: m.group(0), text)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return "".join(f"<p>{escape(p).replace(chr(10), '<br>')}</p>" for p in paragraphs)


def message_for(event: dict, summary: str) -> str:
    verdict = event.get("third_umpire_verdict") or event.get("stop_reason") or "UNKNOWN"
    schedule = escape(str(event.get("schedule", "unknown")))
    parts = [f"<h2>Boundary: {schedule} — {escape(str(verdict))}</h2>"]
    meta = [f"<strong>Run:</strong> {escape(str(event.get('run_id')))}"]
    if event.get("summary_file"):
        meta.append(f"<strong>Report:</strong> <code>{escape(str(event['summary_file']))}</code>")
    if event.get("transcript"):
        meta.append(f"<strong>Transcript:</strong> <code>{escape(str(event['transcript']))}</code>")
    parts.append("<p>" + "<br>".join(meta) + "</p>")
    if event.get("error"):
        parts.append(f"<h3>Error</h3><pre>{escape(str(event['error'])[:800])}</pre>")

    verdict_text = section(summary, "Verdict")
    fix_list = section(summary, "Fix List") or section(summary, "Fix list")
    if verdict_text:
        parts.append("<h3>Verdict</h3>")
        parts.append(markdownish_to_html(verdict_text))
    if fix_list:
        parts.append("<h3>Fix list</h3>")
        parts.append(markdown_table_to_html(fix_list) or markdownish_to_html(fix_list))

    message = "".join(parts)
    if len(message) > 3500:
        message = message[:3400].rstrip() + "<p><em>[truncated -- see report path above]</em></p>"
    return message


def main() -> None:
    root = pathlib.Path.home() / ".boundary" / "events"
    pending = root / "pending"
    failed = root / "failed"
    pending.mkdir(parents=True, exist_ok=True)
    failed.mkdir(parents=True, exist_ok=True)

    items = []
    for path in sorted(pending.glob("*.json"))[:5]:
        try:
            event = json.loads(path.read_text())
            if event.get("type") != "boundary.schedule.completed":
                continue
            if event.get("channel") != "teams_dm":
                continue
            summary_file = event.get("summary_file")
            summary = ""
            if summary_file and pathlib.Path(summary_file).exists():
                summary = pathlib.Path(summary_file).read_text(errors="replace")
            items.append({"event_path": str(path), "message": message_for(event, summary)})
        except Exception as exc:
            dest = failed / path.name
            try:
                shutil.move(str(path), str(dest))
            except Exception:
                dest = path
            items.append({
                "event_path": str(dest),
                "message": f"Boundary event drain failed for {path}: {type(exc).__name__}: {exc}",
            })
    print(json.dumps(items))


if __name__ == "__main__":
    main()
