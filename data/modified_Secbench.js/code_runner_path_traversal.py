#!/usr/bin/env python3
import json
import subprocess
import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any, List

# Configuration
TOP_DIRS = ["path-traversal"]
CMD_TIMEOUT = 30
LOG_DIR = Path.cwd()
VERBOSE = True

# Runtime -> filename suffix mapping
RUNTIME_FILE_SUFFIX = {
    "node": ".test.test.cjs",
    "deno": "_deno.test.test.cjs",
    "bun": "_bun.test.test.cjs",
}

# Runtime -> command builder
RUNTIMES = {
    "node": lambda p: ["node", str(p)],
    "deno": lambda p: ["deno", "run", "-A", str(p)],
    "bun": lambda p: ["bun", "run", str(p)],
}

def kill_ports():
    ps_script = r"""
    $ports = @(8888, 8080, 8000, 3000, 9000, 8898)
    foreach ($port in $ports) {
        Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue |
            ForEach-Object {
                Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
            }
    }
    """

    subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True
    )

def run_command(cmd: List[str], cwd: Optional[Path], timeout: int) -> Dict[str, Any]:
    try:
        kill_ports()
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


def find_runtime_file(subfolder: Path, base_name: str, runtime: str) -> Optional[Path]:
    """Find the file for the runtime in the subfolder"""
    suffix = RUNTIME_FILE_SUFFIX[runtime]
    candidate = subfolder / f"{base_name}{suffix}"
    if candidate.is_file():
        return candidate
    return None


def safe_iter_subfolders(top: Path) -> List[Path]:
    """Return immediate subfolders of top, skipping node_modules"""
    subs = []
    for child in top.iterdir():
        if child.is_dir() and child.name != "node_modules":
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

        log_data = {}
        subs = safe_iter_subfolders(top_path)
        if VERBOSE:
            print(f"[INFO] Found {len(subs)} immediate subfolders in {top_name}")

        for sub in subs:
            if VERBOSE:
                print(f"[INFO]  -> subfolder: {sub}")

            # Determine base names of .test.test.cjs files (without _deno/_bun)
            for file_path in sub.rglob("*.test.test.cjs"):
                if "_deno" in file_path.stem or "_bun" in file_path.stem:
                    continue  # skip runtime-specific variants

                base_name = file_path.stem.replace(".test", "")
                if VERBOSE:
                    print(f"[INFO]     Found base file: {file_path.name}, base_name={base_name}")

                # Run commands for each runtime with corresponding file
                results_for_sub = {"base_file": file_path.name}
                for runtime_name in ["node", "deno", "bun"]:
                    runtime_file = find_runtime_file(sub, base_name, runtime_name)
                    if runtime_file is None:
                        if VERBOSE:
                            print(f"[WARN]       File for runtime {runtime_name} not found, skipping")
                        results_for_sub[runtime_name] = {
                            "found": False,
                            "note": f"No file for runtime {runtime_name}"
                        }
                        continue

                    cmd = RUNTIMES[runtime_name](runtime_file)
                    if VERBOSE:
                        print(f"[INFO]       Running {runtime_name} on {runtime_file} (timeout={CMD_TIMEOUT}s)")
                    res = run_command(cmd, cwd=sub, timeout=CMD_TIMEOUT)
                    results_for_sub[runtime_name] = {"found": True, **res}

                log_data[sub.name] = results_for_sub
                break  # Only process first base file per subfolder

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
