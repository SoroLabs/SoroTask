# 🛡️ SoroTask PR Security Review & Supply-Chain Defense Runbook

This guide establishes the **Zero-Trust Security Standard** for reviewing, validating, and merging pull requests in the `SoroLabs/SoroTask` repository to guarantee no malicious code, supply-chain attacks, wallet drainers, or CI backdoors enter production.

---

## 1. High-Level Defense Architecture

```mermaid
flowchart TD
    PR["Incoming Pull Request"] --> Gate1["Automated Security Gate 1: CI Isolation"]
    Gate1 --> Gate2["Automated Security Gate 2: Static Scans & IOCs"]
    Gate2 --> Gate3["Maintainer Scope & Dependency Audit"]
    Gate3 --> Gate4["Web3 & Cryptographic Logic Review"]
    Gate4 --> Approve["Signed Maintainer Approval"]
    Approve --> Merge["Squash & Merge to Main"]
```

---

## 2. Automated Pre-Merge Security Gates (CI)

### A. The `pull_request_target` Rule of Absolute Isolation
- **Rule**: Never check out and execute code from an untrusted PR head in a `pull_request_target` workflow.
- **Why**: `pull_request_target` runs with access to repository secrets. If untrusted PR code runs in this context, an attacker can steal `VERCEL_TOKEN`, AWS keys, deploy keys, or GitHub tokens.
- **Implementation**: The existing `security-ioc-scan.yml` correctly checks out the trusted base branch and inspects git objects as plain text without executing PR code. Keep this invariant strictly enforced.

### B. Mandatory Automated Checkpoints
Every PR targeting `main` must pass:
1. **IOC Scanner (`scan-iocs.mjs`)**: Blocks the published malware markers (see the `MARKERS` array in `scripts/security/scan-iocs.mjs`), suspicious binary files (`fa-solid-...`), `.vscode/` automation, and public IP literals.
2. **Dependency Review (`dependency-review.yml`)**: Analyzes newly added npm packages and crates for reported CVEs, license compliance, and malicious registries.
3. **Secret Scanning (Gitleaks)**: Scans diffs for accidentally committed Stellar secret keys (`S...`), private keys, and API tokens.
4. **Contract Invariant Tests (`rust.yml`)**: Runs `cargo test` verifying authorization and balance conservation.
5. **Maintainer Audit Scanner (`scripts/security/audit_open_prs.py`)**: Runs comprehensive heuristic checks across all open PR diffs.

---

## 3. The 5-Point Maintainer Zero-Trust Checklist

Before approving or merging ANY pull request, verify each of the following 5 checkpoints:

### 1. Scope Boundary Enforcement (No Scope Creep)
- [ ] **Does the PR touch files outside the issue's stated scope?**
  - If a frontend issue touches `.github/workflows/`, `contract/`, or `keeper/src/signers/`, **reject immediately** or require explanation.
  - Any PR touching `.github/workflows/` or `.github/CODEOWNERS` must ONLY be authored or co-approved by a core maintainer.

### 2. Supply-Chain & Dependency Audit
- [ ] **Are new dependencies added in `package.json` or `Cargo.toml`?**
  - Verify package on [npmjs.com](https://www.npmjs.com) or [crates.io](https://crates.io):
    - Is it an established package with high download counts?
    - Is it typosquatted (e.g. `stellar-sdk-core` vs `@stellar/stellar-sdk`)?
    - Are package versions pinned strictly without wildcard ranges?
  - Check for lifecycle hooks: Ensure no `preinstall`, `postinstall`, or `install` scripts were added.
  - Verify `.npmrc` / `.yarnrc`: Ensure no custom package registries are specified.

### 3. Web3 & Wallet Security (Frontend Review)
- [ ] **Does the PR modify wallet connection, signing, or RPC endpoints?**
  - Inspect `frontend/app/context/WalletContext.tsx`, `useWebAuthn.ts`, and tx builder hooks.
  - Ensure transaction recipient addresses, token addresses, or admin addresses are never hardcoded or redirected to third-party accounts.
  - Verify `signTransaction` and `signAuthEntry` calls: ensure signed payloads are sent solely to the configured Soroban RPC and never forwarded to external URLs.

### 4. Smart Contract Invariant & Auth Security
- [ ] **Are Soroban authentication requirements strictly preserved?**
  - Every state-mutating entrypoint must call `caller.require_auth()`.
  - Ensure admin checks do not use mock or generated addresses (`Address::generate(&env)`).
  - Verify balance calculations: use checked arithmetic (`checked_add`, `checked_sub`, `checked_mul`) or `FixedPoint128` to prevent underflows.
  - Confirm storage keys are namespaced and instance TTLs are bumped.

### 5. Obfuscation & Dynamic Code Execution
- [ ] **Are there hidden payloads or unusual string manipulations?**
  - Search for `eval()`, `new Function()`, `setTimeout(string)`, or `Buffer.from(..., 'hex')` / `Buffer.from(..., 'base64')` feeding into execution.
  - Look for unusual runs of blank lines at the bottom of files hiding appended code.
  - Look for hidden Unicode control characters (Trojan Source attacks `\u202A` to `\u202E`).

---

## 4. GitHub Repository Configuration Best Practices

1. **Branch Protection on `main`**:
   - `Require a pull request before merging` (1+ approvals required).
   - `Require review from Code Owners` enabled.
   - `Require status checks to pass before merging`:
     - `Security IOC Scan/IOC scan`
     - `Cargo Tests`
     - `Keeper Tests`
     - `Build & Smoke Tests`
   - `Require signed commits` enabled.
   - `Do not allow bypassing the above settings` enabled.

2. **Actions Permission Hardening**:
   - Repository settings -> Actions -> General:
     - Workflow permissions: **Read repository contents and packages permissions** (default read-only).
     - Fork pull request workflows: **Require approval for all outside collaborators**.

3. **CODEOWNERS Rules (`.github/CODEOWNERS`)**:
   Ensure sensitive directories require mandatory review from core maintainers:
   ```text
   .github/workflows/          @SoroLabs/core-maintainers
   .github/CODEOWNERS          @SoroLabs/core-maintainers
   scripts/security/           @SoroLabs/core-maintainers
   contract/                   @SoroLabs/core-maintainers
   keeper/src/signers/         @SoroLabs/core-maintainers
   frontend/src/lib/auth/      @SoroLabs/core-maintainers
   ```
