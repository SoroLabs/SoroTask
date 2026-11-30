#!/usr/bin/env python3
"""
Comments on all open PRs in SoroLabs/SoroTask:
"Pr under review, I will get back to you if i find any wrong implementations."
Includes idempotency checks to avoid duplicate comments and pacing to respect rate limits.
"""

import subprocess
import json
import time
import sys

REPO = "SoroLabs/SoroTask"
COMMENT_TEXT = "Pr under review, I will get back to you if i find any wrong implementations."

def fetch_open_prs():
    cmd = [
        "gh", "pr", "list",
        "-R", REPO,
        "--state", "open",
        "--limit", "150",
        "--json", "number,title,author,url"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)

def has_review_comment(pr_num):
    # Check if the PR already has this comment
    cmd = ["gh", "api", f"repos/{REPO}/issues/{pr_num}/comments", "--jq", ".[].body"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        return COMMENT_TEXT in res.stdout
    return False

def post_comment(pr_num):
    cmd = ["gh", "pr", "comment", str(pr_num), "-R", REPO, "--body", COMMENT_TEXT]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0, res.stdout.strip() or res.stderr.strip()

def main():
    print(f"Fetching open pull requests from {REPO}...")
    prs = fetch_open_prs()
    # Sort descending (newest to oldest)
    prs.sort(key=lambda x: x["number"], reverse=True)
    total = len(prs)
    print(f"Total open PRs found: {total}")

    success_count = 0
    skipped_count = 0
    failed_count = 0

    for idx, pr in enumerate(prs, 1):
        num = pr["number"]
        author = pr["author"]["login"] if pr.get("author") else "unknown"
        title = pr["title"][:50]
        print(f"[{idx}/{total}] PR #{num} (@{author}): {title}...", end=" ", flush=True)

        if has_review_comment(num):
            print("↷ Skipped (already commented)")
            skipped_count += 1
            continue

        ok, output = post_comment(num)
        if ok:
            print("✓ Commented")
            success_count += 1
        else:
            print(f"✗ Failed: {output}")
            failed_count += 1

        # Safe delay between API calls to avoid secondary rate limits
        time.sleep(1.0)

    print(f"\nCompleted commenting on PRs!")
    print(f"Successfully commented: {success_count}")
    print(f"Skipped (already commented): {skipped_count}")
    print(f"Failed: {failed_count}")

if __name__ == "__main__":
    main()
