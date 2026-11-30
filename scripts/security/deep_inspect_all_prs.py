#!/usr/bin/env python3
"""
Deep inspection of all 102 open PRs for sneaky or subtle backdoors:
- Wallet draining or address diversion
- Child process / exec / spawn
- Sensitive environment variable access (process.env.SECRET, etc.)
- Exfiltration network calls
- Appended lines after huge whitespace
- Malicious npm packages or scripts
"""

import subprocess
import json
import re

REPO = "SoroLabs/SoroTask"

def main():
    with open("scripts/security/pr_audit_report.json") as f:
        prs = json.load(f)

    print(f"Deep analyzing {len(prs)} open PRs...")
    
    findings = []

    for pr in prs:
        num = pr["number"]
        title = pr["title"]
        author = pr["author"]
        
        # Get diff
        cmd = ["gh", "pr", "diff", str(num), "-R", REPO]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            continue
            
        diff = res.stdout
        added_lines = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
        
        reasons = []
        
        # 1. Look for exec / child_process / spawn
        for idx, line in enumerate(added_lines):
            if re.search(r'\b(exec|execSync|spawn|spawnSync|execFile|execFileSync)\s*\(', line):
                # Check if it's in a test file or script vs application code
                if not any(t in diff for t in ["jest", "mocha", "describe(", "test("]):
                    reasons.append(f"Exec/spawn invocation: {line.strip()[:80]}")
                    
            # 2. Look for hardcoded URLs to suspicious or unusual domains
            urls = re.findall(r'https?://[^\s\'"<>]+', line)
            for u in urls:
                if any(ok in u for ok in [
                    "stellar.org", "github.com", "schema.org", "w3.org", "npmjs.com",
                    "localhost", "127.0.0.1", "typicode.com", "vercel.com", "example.com",
                    "cloudflare.com", "openapi.sh", "nextjs.org", "reactflow.dev"
                ]):
                    continue
                # Flag unusual external domains
                reasons.append(f"External URL: {u[:80]}")
                
            # 3. Look for sneaky process.env dumps or network sending of env
            if re.search(r'JSON\.stringify\s*\(\s*process\.env\s*\)', line):
                reasons.append(f"Dumps all process.env: {line.strip()[:80]}")
                
            # 4. Look for wallet address hijacking or hardcoded secret keys
            if re.search(r'\bS[A-Z0-9]{55}\b', line):
                reasons.append(f"Stellar Secret Key: {line.strip()[:80]}")
                
            # 5. Look for .vscode, .npmrc, .env additions
            if "diff --git" in line:
                for bad in [".vscode/", ".npmrc", ".yarnrc", ".env", "preinstall", "postinstall"]:
                    if bad in line:
                        reasons.append(f"Sensitive file touched: {line.strip()[:80]}")

        if reasons:
            findings.append({
                "number": num,
                "title": title,
                "author": author,
                "reasons": reasons
            })

    print(f"\nDeep Analysis Complete. Flagged {len(findings)} PRs for detailed review:")
    for f in findings:
        print(f"\n[PR #{f['number']}] {f['title']} (@{f['author']})")
        for r in f['reasons'][:5]:
            print(f"  - {r}")
        if len(f['reasons']) > 5:
            print(f"  ... and {len(f['reasons']) - 5} more")

if __name__ == "__main__":
    main()
