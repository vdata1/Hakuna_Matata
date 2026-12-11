import json
import csv
from pathlib import Path
from collections import Counter

# Input log files
log_files = [
    "log_prototype-pollution.json",
    "log_path-traversal.json",
    "log_command-injection.json",
    "log_code-injection.json",
    "log_redos.json"
]

log_files = [
    "proto_poll_old.json",
]

# Classification keywords
vulnerable_signs = [
    "{ true, true }",
    "undefined\nyes\n",
    "undefined\nundefined\nyes\n",
    "yes_polluted",
    "this_is_vulnerable",
    "{ yes, yes }",
    "undefined\n{ yes, yes }"
]

safe_signs = ["this_is_OK", "not_polluted"]

def classify(entry):
    """Classify node/deno/bun output as 1, 0, ERR, or TIMEOUT."""
    if not entry:
        return "ERR"

    stdout = entry.get("stdout", "") or ""
    stderr = entry.get("stderr", "") or ""
    timed_out = entry.get("timed_out", False)

    # Vulnerable patterns
    if any(sig in stdout for sig in vulnerable_signs):
        return "1"

    # Explicit safe signals
    if any(sig in stdout for sig in safe_signs):
        return "0"

    # Error conditions
    if timed_out:
        return "TIMEOUT"
    if stderr.strip():
        return "ERR"

    # No stdout but clean → treat as safe
    if not stdout.strip():
        return "0"

    # Default fallback
    return "0"


def summarize(results):
    """Return a count summary for classifications."""
    counter = Counter(results)
    return {
        "vulnerable (1)": counter["1"],
        "not vulnerable (0)": counter["0"],
        "timeout": counter["TIMEOUT"],
        "error": counter["ERR"]
    }


# Process each file
for log_file in log_files:
    path = Path(log_file)
    if not path.exists():
        print(f"⚠️ Skipping missing file: {log_file}")
        continue

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # CSV rows
    rows = [["package", "node", "deno", "bun"]]

    node_results = []
    deno_results = []
    bun_results = []

    # Iterate through packages
    for package, runtimes in data.items():
        node_res = classify(runtimes.get("node"))
        deno_res = classify(runtimes.get("deno"))
        bun_res = classify(runtimes.get("bun"))

        rows.append([package, node_res, deno_res, bun_res])

        node_results.append(node_res)
        deno_results.append(deno_res)
        bun_results.append(bun_res)

    # Output CSV
    category = path.stem.replace("log_", "")
    output_csv = f"{category}.csv"

    #with open(output_csv, "w", newline="", encoding="utf-8") as f:
     #   csv.writer(f).writerows(rows)

    # Summary
    print(f"\n📊 Summary for {log_file}")
    print("-" * (len(log_file) + 12))
    print("Node:", summarize(node_results))
    print("Deno:", summarize(deno_results))
    print("Bun:", summarize(bun_results))
    print(f"✅ Created {output_csv}")

print("\n🎉 All summaries complete.")
