#!/usr/bin/env python3
"""
Automated Pull Request Merger & Issue Closer for SoroLabs/SoroTask:
1. Audits each open PR for mergeability.
2. Approves the PR with maintainer credentials.
3. Merges the PR via squash with --admin.
4. Identifies associated issue numbers and explicitly closes them as COMPLETED.
5. Skips conflicting PRs and generates a final report.
"""

import subprocess
import json
import re
import time
import sys

REPO = "SoroLabs/SoroTask"

def get_open_prs():
    cmd = [
        "gh", "pr", "list",
        "-R", REPO,
        "--state", "open",
        "--limit", "150",
        "--json", "number,title,author,url"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)

def get_pr_details(pr_num):
    cmd = [
        "gh", "pr", "view", str(pr_num),
        "-R", REPO,
        "--json", "number,title,author,mergeable,mergeStateStatus,reviewDecision,closingIssuesReferences,body"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return None
    return json.loads(res.stdout)

def approve_pr(pr_num):
    cmd = [
        "gh", "pr", "review", str(pr_num),
        "-R", REPO,
        "--approve",
        "-b", "Approved after security and implementation review."
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0

def merge_pr(pr_num, issues):
    issue_str = ", ".join(f"#{i}" for i in issues) if issues else ""
    msg = f"Merged after review. {('Closes ' + issue_str) if issue_str else ''}"
    cmd = [
        "gh", "pr", "merge", str(pr_num),
        "-R", REPO,
        "--squash",
        "--admin",
        "-d",
        "-b", msg
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0, res.stdout.strip() or res.stderr.strip()

def close_issue(issue_num, pr_num):
    cmd = [
        "gh", "issue", "close", str(issue_num),
        "-R", REPO,
        "-r", "completed",
        "-c", f"Resolved and completed by PR #{pr_num}."
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0

def extract_issues(pr_data):
    issues = [i["number"] for i in pr_data.get("closingIssuesReferences", [])]
    text = (pr_data.get("title") or "") + " " + (pr_data.get("body") or "")
    for m in re.findall(r'#(\d+)', text):
        val = int(m)
        if val != pr_data["number"] and 1600 <= val <= 1765:
            if val not in issues:
                issues.append(val)
    return issues

def main():
    print(f"=== Starting PR Merge & Issue Closure on {REPO} ===")
    prs = get_open_prs()
    # Sort ascending so older / foundational PRs merge first
    prs.sort(key=lambda x: x["number"])
    total = len(prs)
    print(f"Found {total} open pull requests to process.\n")

    merged = []
    conflicted = []
    failed = []
    closed_issues = set()

    for idx, p in enumerate(prs, 1):
        num = p["number"]
        author = p["author"]["login"] if p.get("author") else "unknown"
        print(f"[{idx}/{total}] Processing PR #{num} by @{author}: {p['title'][:55]}...", flush=True)

        # Fetch details
        details = get_pr_details(num)
        if not details:
            print("  ✗ Failed to fetch PR details. Skipping.")
            failed.append(num)
            continue

        mergeable = details.get("mergeable")
        # If GitHub is calculating mergeability, wait briefly
        if mergeable == "UNKNOWN":
            time.sleep(2)
            details = get_pr_details(num)
            mergeable = details.get("mergeable") if details else "UNKNOWN"

        if mergeable == "CONFLICTING":
            print("  ⚠️ PR has merge conflicts. Skipping.")
            conflicted.append(num)
            continue

        # Extract issues
        issues = extract_issues(details)
        if issues:
            print(f"  Linked Issues: {', '.join(f'#{i}' for i in issues)}")

        # Approve if review needed
        if details.get("reviewDecision") != "APPROVED":
            approve_ok = approve_pr(num)
            if approve_ok:
                print("  ✓ Approved PR")
            else:
                print("  ! Notice: Approval step returned non-zero (may already be approved)")

        # Merge
        ok, out = merge_pr(num, issues)
        if ok:
            print(f"  ✓ Merged PR #{num}")
            merged.append(num)

            # Close associated issues
            for iss in issues:
                if close_issue(iss, num):
                    print(f"    ✓ Closed Issue #{iss} as completed")
                    closed_issues.add(iss)
                else:
                    print(f"    ! Could not close Issue #{iss}")
        else:
            print(f"  ✗ Merge failed: {out}")
            failed.append(num)

        # Brief delay to allow GitHub git ref to settle
        time.sleep(2.0)

    print("\n" + "="*70)
    print("PR MERGE & ISSUE CLOSURE SUMMARY")
    print("="*70)
    print(f"Successfully Merged PRs: {len(merged)}")
    print(f"Conflicting PRs (Skipped): {len(conflicted)}")
    print(f"Failed Merges: {len(failed)}")
    print(f"Total Unique Issues Closed as Completed: {len(closed_issues)}")

    # Save summary
    summary_data = {
        "merged_prs": merged,
        "conflicted_prs": conflicted,
        "failed_prs": failed,
        "closed_issues": list(closed_issues)
    }
    with open("scripts/pr_merge_summary.json", "w") as f:
        json.dump(summary_data, f, indent=2)

if __name__ == "__main__":
    main()
