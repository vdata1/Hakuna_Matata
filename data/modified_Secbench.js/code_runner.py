#!/usr/bin/env python3
"""
run_checks.py

For each category folder listed in TOP_DIRS:
  - run `bun install` inside the top folder
  - traverse each immediate subfolder (skip node_modules)
  - find a .cjs file (search recursively inside that subfolder)
  - run the .cjs file with: node, deno run -A, bun run
  - capture stdout/stderr/exit code/timeout/error
  - write a JSON log per top-level folder named log_<folder>.json

Usage: python3 run_checks.py
"""

import json
import subprocess
import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any, List

# Configuration
TOP_DIRS = [
    "code-injection",
    "command-injection",
    "prototype-pollution",
    "redos",
]
#TOP_DIRS = ["command-injection"]

# How long to wait for each executed file (seconds)
CMD_TIMEOUT = 30

# Where logs will be written (current working directory)
LOG_DIR = Path.cwd()

# Runtimes and their command templates (list of args)
RUNTIMES = {
    "node": lambda p: ["node", str(p)],
    "deno": lambda p: ["deno", "run", "-A", str(p)],
    "bun": lambda p: ["bun", "run", str(p)],
}

# Optional: enable to see progress prints
VERBOSE = True


def run_command(cmd: List[str], cwd: Optional[Path], timeout: int) -> Dict[str, Any]:
    """Run command list (no shell), capture stdout/stderr, return dict."""
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
        return {
            "exit_code": proc.returncode,
            "stdout": proc.stdout.decode("utf-8", errors="replace"),
            "stderr": proc.stderr.decode("utf-8", errors="replace"),
            "timed_out": False,
            "error": None,
        }
    except subprocess.TimeoutExpired as e:
        # subprocess.run raises TimeoutExpired; try to gather partial output
        stdout = e.stdout.decode("utf-8", errors="replace") if e.stdout else ""
        stderr = e.stderr.decode("utf-8", errors="replace") if e.stderr else ""
        return {
            "exit_code": None,
            "stdout": stdout,
            "stderr": stderr,
            "timed_out": True,
            "error": f"timeout after {timeout}s",
        }
    except FileNotFoundError as e:
        return {
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "timed_out": False,
            "error": f"executable not found: {e}",
        }
    except Exception as e:
        return {
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "timed_out": False,
            "error": f"{type(e).__name__}: {e}",
        }


def find_first_cjs_in_dir(subfolder: Path) -> Optional[Path]:
    """Find first .cjs file inside subfolder (recursive). Returns Path or None."""
    # Use rglob to search recursively. Stop at first match.
    for p in subfolder.rglob("*.cjs"):
        if p.is_file():
            return p
    return None


def safe_iter_subfolders(top: Path) -> List[Path]:
    """Return immediate subfolders of top, skipping node_modules and non-dirs."""
    subs = []
    for child in top.iterdir():
        if not child.is_dir():
            continue
        if child.name == "node_modules":
            continue
        subs.append(child)
    return subs


def ensure_log_dir():
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def main():
    ensure_log_dir()

    cwd = Path.cwd()
    for top_name in TOP_DIRS:
        top_path = cwd / top_name
        if not top_path.exists() or not top_path.is_dir():
            if VERBOSE:
                print(f"[WARN] Top-level folder does not exist or is not a directory: {top_path}")
            continue

        if VERBOSE:
            print(f"[INFO] Processing top folder: {top_path}")

        # 1) run `bun install` in the top-level folder
        # bun_install_result = run_command(["bun", "install"], cwd=top_path, timeout=120)
        # Save bun install output as special entry in log (so you can inspect)
        '''log_data = {
            "_bun_install": bun_install_result,
        }'''
        log_data = {}

        # 2) iterate immediate subfolders (skip node_modules)
        subs = safe_iter_subfolders(top_path)
        if VERBOSE:
            print(f"[INFO] Found {len(subs)} immediate subfolders in {top_name}")

        for sub in subs:
            if VERBOSE:
                print(f"[INFO]  -> subfolder: {sub}")

            # Find a .cjs file inside this subfolder
            cjs_path = find_first_cjs_in_dir(sub)
            if cjs_path is None:
                if VERBOSE:
                    print(f"[WARN]     No .cjs file found in {sub}, skipping.")
                log_data[sub.name] = {
                    "found_cjs": False,
                    "note": "no .cjs found in subfolder",
                }
                continue

            if VERBOSE:
                print(f"[INFO]     Found .cjs file: {cjs_path}")

            # For each runtime, run the command and capture result
            results_for_sub = {"found_cjs": True, "cjs_path": str(cjs_path), "node": None, "deno": None, "bun": None}
            for runtime_name, cmd_builder in RUNTIMES.items():
                cmd = cmd_builder(cjs_path)
                if VERBOSE:
                    print(f"[INFO]       Running {runtime_name}: {' '.join(cmd)} (timeout={CMD_TIMEOUT}s)")
                res = run_command(cmd, cwd=sub, timeout=CMD_TIMEOUT)
                results_for_sub[runtime_name] = res

            log_data[sub.name] = results_for_sub

        # Write per-top-level log file
        safe_top_name = top_name.replace(os.sep, "_").replace(" ", "_")
        log_file = LOG_DIR / f"log_{safe_top_name}.json"
        try:
            with open(log_file, "w", encoding="utf-8") as jf:
                json.dump(log_data, jf, indent=2, ensure_ascii=False)
            if VERBOSE:
                print(f"[INFO] Wrote log for {top_name} -> {log_file}")
        except Exception as e:
            print(f"[ERROR] Failed to write log {log_file}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()

