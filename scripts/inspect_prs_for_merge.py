#!/usr/bin/env python3
"""
Inspects all open PRs in SoroLabs/SoroTask to determine:
- Associated issue numbers
- Mergeability (MERGEABLE vs CONFLICTING)
- CI check status
- Target area (contract, backend, frontend)
"""

import subprocess
import json
import re

REPO = "SoroLabs/SoroTask"

def main():
    cmd = [
        "gh", "pr", "list",
        "-R", REPO,
        "--state", "open",
        "--limit", "150",
        "--json", "number,title,author,headRefName,mergeable,mergeStateStatus,reviewDecision,closingIssuesReferences,body"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    prs = json.loads(res.stdout)

    print(f"Total Open PRs: {len(prs)}\n")
    
    analyzed = []
    for pr in prs:
        num = pr["number"]
        title = pr["title"]
        author = pr["author"]["login"] if pr.get("author") else "unknown"
        mergeable = pr.get("mergeable")
        state_status = pr.get("mergeStateStatus")
        
        # Determine associated issues
        issues = [i["number"] for i in pr.get("closingIssuesReferences", [])]
        
        # If not explicitly linked via GitHub keyword, parse title and body for #<issue>
        if not issues:
            matches = re.findall(r'#(\d+)', title + " " + (pr.get("body") or ""))
            for m in matches:
                issue_num = int(m)
                if issue_num != num and 1600 <= issue_num <= 1760:
                    if issue_num not in issues:
                        issues.append(issue_num)
                        
        analyzed.append({
            "number": num,
            "title": title,
            "author": author,
            "mergeable": mergeable,
            "state_status": state_status,
            "issues": issues
        })

    mergeable_prs = [p for p in analyzed if p["mergeable"] == "MERGEABLE"]
    conflicting_prs = [p for p in analyzed if p["mergeable"] == "CONFLICTING"]
    unknown_prs = [p for p in analyzed if p["mergeable"] not in ["MERGEABLE", "CONFLICTING"]]

    print(f"MERGEABLE: {len(mergeable_prs)}")
    print(f"CONFLICTING: {len(conflicting_prs)}")
    print(f"UNKNOWN: {len(unknown_prs)}")
    
    print("\n--- Sample Mergeable PRs with Associated Issues ---")
    for p in mergeable_prs[:25]:
        issue_str = ", ".join(f"#{i}" for i in p["issues"]) if p["issues"] else "None identified"
        print(f"PR #{p['number']} by @{p['author']}: {p['title'][:60]}")
        print(f"   -> State: {p['state_status']} | Associated Issues: {issue_str}")

    with open("scripts/prs_merge_readiness.json", "w") as f:
        json.dump(analyzed, f, indent=2)

if __name__ == "__main__":
    main()
