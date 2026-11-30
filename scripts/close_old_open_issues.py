#!/usr/bin/env python3
"""
Closes all remaining old open issues created before November 2026 (2026-11-01)
as superseded by the 150 final stage production epics.
This cleans the active backlog so only the 150 new issues appear in the open issues view.
"""

import subprocess
import json
import time

REPO = "SoroLabs/SoroTask"

def main():
    print(f"Fetching open issues from {REPO}...")
    cmd = ["gh", "issue", "list", "-R", REPO, "--state", "open", "--limit", "500", "--json", "number,title,createdAt"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    issues = json.loads(res.stdout)

    to_close = []
    for issue in issues:
        created = issue["createdAt"]
        title = issue["title"]
        # Double check safety: NEVER close FINAL issues
        if any(tag in title for tag in ["[SC-FINAL-", "[BE-FINAL-", "[FE-FINAL-"]):
            continue
        if created < "2026-11-01":
            to_close.append(issue)

    print(f"Identified {len(to_close)} old open issues to close.")
    if not to_close:
        print("No old open issues found to close.")
        return

    closed = 0
    failed = 0
    for idx, issue in enumerate(to_close, 1):
        num = issue["number"]
        title = issue["title"]
        print(f"[{idx}/{len(to_close)}] Closing #{num}: {title[:60]}...", end=" ", flush=True)
        close_cmd = [
            "gh", "issue", "close", str(num),
            "-R", REPO,
            "-r", "completed",
            "-c", "Closed as superseded by the final stage production deployment epics (SC-FINAL / BE-FINAL / FE-FINAL)."
        ]
        close_res = subprocess.run(close_cmd, capture_output=True, text=True)
        if close_res.returncode == 0:
            print("✓ Closed")
            closed += 1
        else:
            print(f"✗ Failed: {close_res.stderr.strip()}")
            failed += 1
        time.sleep(0.3)

    print(f"\nAll old issues processed! Successfully closed: {closed}, Failed: {failed}")

if __name__ == "__main__":
    main()
