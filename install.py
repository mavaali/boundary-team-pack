#!/usr/bin/env python3
"""boundary-team-pack installer.

Cross-platform (macOS + Windows). Installs:
  1. The `boundary` CLI via pipx from GitHub.
  2. Two Microsoft Scout skills (boundary, boundary-review) into ~/.copilot/m-skills/.
  3. The event-drain helper script to ~/.boundary/bin/.

Does NOT register the Scout automation — Scout has no CLI for that today.
The installer prints copy-paste instructions to add it via the Scout UI.

Usage:
  python install.py             # install everything
  python install.py --dry-run   # show what would happen
  python install.py --skills    # only refresh skills
  python install.py --bin       # only refresh bin
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
HOME = Path.home()
SKILLS_DST = HOME / ".copilot" / "m-skills"
BIN_DST = HOME / ".boundary" / "bin"

PIPX_PACKAGE = "git+https://github.com/mavaali/boundary.git"


def run(cmd: list[str], dry: bool, check: bool = True) -> int:
    print(f"$ {' '.join(cmd)}")
    if dry:
        return 0
    proc = subprocess.run(cmd)
    if check and proc.returncode != 0:
        print(f"  -> exit {proc.returncode}", file=sys.stderr)
        sys.exit(proc.returncode)
    return proc.returncode


def have(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def install_pipx_if_missing(dry: bool) -> None:
    if have("pipx"):
        print("[ok] pipx already installed")
        return
    print("[..] installing pipx")
    run([sys.executable, "-m", "pip", "install", "--user", "pipx"], dry)
    run([sys.executable, "-m", "pipx", "ensurepath"], dry, check=False)
    print("    you may need to open a new terminal for pipx to be on PATH")


def install_boundary_cli(dry: bool) -> None:
    pipx = shutil.which("pipx") or sys.executable
    if pipx == sys.executable:
        cmd = [sys.executable, "-m", "pipx", "install", "--force", PIPX_PACKAGE]
    else:
        cmd = [pipx, "install", "--force", PIPX_PACKAGE]
    print("[..] installing boundary CLI")
    run(cmd, dry)


def install_skills(dry: bool) -> None:
    print("[..] installing skills")
    SKILLS_DST.mkdir(parents=True, exist_ok=True)
    for name in ("boundary", "boundary-review"):
        src = REPO_ROOT / "skills" / name
        dst = SKILLS_DST / name
        if not src.is_dir():
            print(f"  ! missing source {src}", file=sys.stderr)
            continue
        print(f"  {src} -> {dst}")
        if dry:
            continue
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)


def install_bin(dry: bool) -> None:
    print("[..] installing helper scripts")
    BIN_DST.mkdir(parents=True, exist_ok=True)
    src = REPO_ROOT / "bin" / "scan_scout_events.py"
    dst = BIN_DST / "scan_scout_events.py"
    print(f"  {src} -> {dst}")
    if dry:
        return
    shutil.copy2(src, dst)
    if os.name == "posix":
        os.chmod(dst, 0o755)


def print_automation_instructions() -> None:
    cfg = REPO_ROOT / "automations" / "boundary-event-drain.json"
    spec = json.loads(cfg.read_text())
    print()
    print("=" * 68)
    print("Manual step: register the Scout automation")
    print("=" * 68)
    print(
        "Microsoft Scout has no CLI for automation creation, so add this one\n"
        "yourself in Scout (Settings -> Automations -> New):\n"
    )
    print(f"  Name:     {spec['name']}")
    print(f"  Schedule: {spec['schedule']}")
    print(f"  Model:    {spec['model']}")
    print(f"  Description: {spec['description']}")
    print()
    print("  Prompt (copy verbatim from):")
    print(f"  {cfg}")
    print()
    print("Then enable Teams relay in Scout so DMs can be delivered.")
    print("=" * 68)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skills", action="store_true", help="only install skills")
    ap.add_argument("--bin", action="store_true", help="only install helper scripts")
    ap.add_argument("--cli", action="store_true", help="only install boundary CLI")
    args = ap.parse_args()

    targeted = args.skills or args.bin or args.cli
    dry = args.dry_run

    print(f"boundary-team-pack installer (platform={sys.platform}, python={sys.version.split()[0]})")
    print(f"home={HOME}")

    if not targeted or args.cli:
        install_pipx_if_missing(dry)
        install_boundary_cli(dry)
    if not targeted or args.skills:
        install_skills(dry)
    if not targeted or args.bin:
        install_bin(dry)

    if not targeted:
        print_automation_instructions()
        print()
        print("Done. Next steps:")
        print("  1. Restart Scout so it picks up the new skills")
        print("  2. Add the automation in Scout (instructions above)")
        print("  3. Try `/boundary <some prompt>` in Scout")

    return 0


if __name__ == "__main__":
    sys.exit(main())
