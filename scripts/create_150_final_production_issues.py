#!/usr/bin/env python3
"""
create_150_final_production_issues.py
Automated script to batch-create the 150 Final Production Deployment Issues on GitHub (SoroLabs/SoroTask).
This is the final stage before production go-live.

Categorized into:
- 50 Smart Contract Issues (SC-FINAL-01 to SC-FINAL-50)
- 50 Backend / Keeper / Indexer / Infra Issues (BE-FINAL-01 to BE-FINAL-50)
- 50 Frontend / Web3 UX / Admin / Security Issues (FE-FINAL-01 to FE-FINAL-50)
"""

import subprocess
import sys
import time
import os
import json
import re

REPO = "SoroLabs/SoroTask"
DRY_RUN = "--dry-run" in sys.argv

ISSUES = [
    {
        "tag": "SC-FINAL-01",
        "title": "[SC-FINAL-01] Modular Diamond / Facet Architecture Refactor to Satisfy 128 KiB Protocol Limits",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Protocol Hardening)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Architecture",
            "Security"
        ],
        "subtasks": "[Easy: Define Facet dispatch router and selector mapping table] + [Medium: Extract Governance, Insurance, and ZK modules into independent facet contracts] + [Advanced: Implement atomic fallback proxy delegating execution context across facets while strictly preserving unified contract storage and adhering to Soroban 128 KiB binary size limit]",
        "target_files": "contract/src/lib.rs, contract/src/upgrade.rs, contract/Cargo.toml",
        "problem": "The monolithic contract has swollen to 16,000+ lines in lib.rs and exceeds 257 KiB when compiled, breaching the hard 128 KiB protocol limit on Stellar testnet and mainnet, preventing direct contract deployment.",
        "solution": "Refactor the monolithic architecture into a modular Diamond / Facet structure. Route incoming function invocations through a lightweight proxy dispatcher to modularized facet contracts (Core, Governance, Insurance, StateChannels) sharing unified instance/persistent storage.",
        "criteria": "Compiled core contract wasm size is strictly < 128 KiB; facet routing executes with zero state collision; all 282 existing contract unit tests pass."
    },
    {
        "tag": "SC-FINAL-02",
        "title": "[SC-FINAL-02] Formal Verification of Escrow Invariants & Balance Conservation using Certora & K-Framework",
        "category": "Smart Contract",
        "eta": "5-6 Days (Sprint: Security & Audit)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Security",
            "Formal-Verification"
        ],
        "subtasks": "[Easy: Formulate mathematical specifications of token conservation invariants] + [Medium: Set up K-Framework and Certora Soroban rule sets] + [Advanced: Formally prove that under all possible execution paths, task cancellations, and keeper reward payouts, total_held_balance == sum(escrows) + sum(stakes) + sum(fees)]",
        "target_files": "contract/src/gas.rs, contract/src/escrow_pool.rs, contract/src/lib.rs",
        "problem": "Complex fee splits, staking discounts, yield strategies, and cancellation refunds create edge cases where rounding dust or reentrancy could create an insolvency state.",
        "solution": "Develop formal verification specifications mathematically modeling task escrow lifecycle. Prove balance conservation invariant: sum of user escrows + keeper stakes + undistributed fees <= total token balance held by the contract under all arbitrary state transitions.",
        "criteria": "Certora/K-framework formal verification rules complete with zero counterexamples; mathematical proof of no under-collateralization documented; invariant regression checks in CI."
    },
    {
        "tag": "SC-FINAL-03",
        "title": "[SC-FINAL-03] Instance & Persistent Storage TTL Auto-Bump Mechanism on All Core State-Changing Entrypoints",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Protocol Hardening)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Storage",
            "Reliability"
        ],
        "subtasks": "[Easy: Audit all public contract entrypoints for storage accesses] + [Medium: Define standardized TTL extension constants (MIN_THRESHOLD, EXTEND_TO)] + [Advanced: Implement unified auto-bumping macro extending instance storage and associated persistent task records across register, deposit_gas, cancel, and execute]",
        "target_files": "contract/src/storage.rs, contract/src/lib.rs",
        "problem": "In Soroban protocol 20+, unextended instance and persistent storage entries expire and become archived. Currently extend_instance_ttl is only called in bump_task_ttl and flash_execute, risking contract state expiration under normal usage.",
        "solution": "Embed automated instance and persistent TTL bumping across all core mutating entrypoints. Guarantee contract configuration (admin, token, fees) and task records are extended by at least 100,000 ledgers whenever interacted with.",
        "criteria": "Instance TTL is automatically refreshed on every invocation; persistent task entries stay active without manual keeper pumping; archival test suite validates continuous state retention."
    },
    {
        "tag": "SC-FINAL-04",
        "title": "[SC-FINAL-04] Timelocked Multi-Signature Contract Upgrade Governance with Emergency Veto Authority",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Governance & Security)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Governance",
            "Security"
        ],
        "subtasks": "[Easy: Add upgrade proposal queue in persistent storage] + [Medium: Enforce mandatory 48-hour timelock between upgrade proposal and execution] + [Advanced: Multi-signature guardian quorum veto mechanism capable of halting malicious upgrade transactions before timelock expiry]",
        "target_files": "contract/src/upgrade.rs, contract/src/governance.rs, contract/src/lib.rs",
        "problem": "Instant administrative upgrades introduce severe centralization and rug-pull risks, while unvetoed timelocks cannot prevent malicious proposals if an admin key is compromised.",
        "solution": "Implement a 2-step timelocked upgrade system. Upgrades require initial proposal, emit an on-chain event, and enter a mandatory 48-hour timelock. A decentralized guardian council can exercise emergency veto power during this window.",
        "criteria": "Instant upgrades strictly rejected; 48-hour timelock enforced by ledger timestamp; guardian multi-sig veto successfully cancels pending upgrade proposals."
    },
    {
        "tag": "SC-FINAL-05",
        "title": "[SC-FINAL-05] Reentrancy Guard Hardening with Transient Storage (Protocol 22+) Integration",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Security Hardening)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Security",
            "Optimization"
        ],
        "subtasks": "[Easy: Audit existing ReentrancyGuard implementation in security.rs] + [Medium: Benchmark transient storage vs instance storage for mutex flags] + [Advanced: Upgrade reentrancy guard to utilize native Soroban temporary/transient storage with zero state residue after transaction completion and cross-contract call protection]",
        "target_files": "contract/src/security.rs, contract/src/lib.rs",
        "problem": "Instance-storage reentrancy locks consume unnecessary permanent ledger write footprints and risk leaving stale lock flags if execution panics across non-atomic sub-calls.",
        "solution": "Adopt native temporary/transient storage for reentrancy mutex flags. The mutex automatically clears at ledger close, reducing gas costs and eliminating permanent storage footprint while blocking reentrancy across arbitrary call depths.",
        "criteria": "Zero instance storage writes for reentrancy checks; cross-contract reentrancy attacks fail with ReentrancyGuardActive error; transient flags cleared automatically upon exit."
    },
    {
        "tag": "SC-FINAL-06",
        "title": "[SC-FINAL-06] Dynamic Base Fee & Congestion Pricing via Real-Time Stellar Ledger Congestion Metrics",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Economics & Gas)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Gas",
            "Economics"
        ],
        "subtasks": "[Easy: Expose network ledger sequence and gas fee metrics] + [Medium: Implement moving average base fee tracker] + [Advanced: Dynamic fee multiplier scaling keeper execution rewards non-linearly during network congestion while enforcing strict user-defined max_fee caps]",
        "target_files": "contract/src/gas.rs, contract/src/task.rs",
        "problem": "Static execution fees result in keeper unprofitability during network gas spikes and overpayment during low-traffic periods.",
        "solution": "Implement dynamic on-chain congestion fee calculation. The contract computes a congestion index from recent ledger operations and scales keeper payout dynamically, bounded by creator-specified slippage caps.",
        "criteria": "Keeper rewards scale dynamically with network surge pricing; user maximum gas cap is never exceeded; task execution resumes smoothly post-congestion."
    },
    {
        "tag": "SC-FINAL-07",
        "title": "[SC-FINAL-07] Constant-Time O(1) VRF Request Indexing & Lottery Fulfillment Architecture",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Performance & Scaling)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "VRF",
            "Performance"
        ],
        "subtasks": "[Easy: Replace linear loop over global VrfRequestCounter in execute_internal] + [Medium: Introduce TaskVrfRequest(task_id) direct index key] + [Advanced: O(1) fulfillment state check and automated cleanup of expired VRF seeds preventing memory and gas bloat]",
        "target_files": "contract/src/vrf/mod.rs, contract/src/lib.rs",
        "problem": "Currently, execute_internal iterates over every historic VRF request (1..=request_counter) in a linear O(N) loop. Under high request volumes, this exhausts Soroban CPU/IO gas budget and halts all VRF-dependent task executions.",
        "solution": "Replace the unbounded loop with an O(1) direct mapping: DataKey::TaskVrfRequest(task_id). Fetch VRF response in a single persistent storage read.",
        "criteria": "Storage lookup for VRF status is strictly O(1); gas consumption remains constant regardless of total cumulative VRF requests; benchmarks verify zero degradation at 100,000 requests."
    },
    {
        "tag": "SC-FINAL-08",
        "title": "[SC-FINAL-08] Per-Task Scoped Oracle Freshness & Volatility Circuit Breaker Isolation",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Security & Reliability)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Oracle",
            "Architecture"
        ],
        "subtasks": "[Easy: Decouple global oracle loop from general execute_internal path] + [Medium: Add oracle_feed_id requirement to task configuration] + [Advanced: Isolated circuit breaker halting only tasks explicitly relying on a compromised or stale feed without affecting unrelated timer/yield automations]",
        "target_files": "contract/src/oracle.rs, contract/src/circuit_breaker.rs, contract/src/lib.rs",
        "problem": "Currently, if any single oracle feed in contract storage becomes stale, execute_internal panics globally, halting all tasks across the platform even if they have no dependency on that price feed.",
        "solution": "Scope oracle validation strictly to tasks that define oracle condition parameters. Isolate circuit breakers so that an anomalous or stale ETH/USD feed only suspends ETH/USD liquidation tasks, leaving other automations unaffected.",
        "criteria": "Stale oracle feed only halts dependent tasks; non-oracle tasks execute normally during feed outages; isolation verified under simulated feed degradation."
    },
    {
        "tag": "SC-FINAL-09",
        "title": "[SC-FINAL-09] Role-Based Access Control (RBAC) Explicit Caller Authentication & Signature Verification",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Security Hardening)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Security",
            "RBAC"
        ],
        "subtasks": "[Easy: Remove bogus Address::generate(&env) mock calls from assign_role and revoke_role] + [Medium: Accept explicit caller: Address parameter and invoke caller.require_auth()] + [Advanced: Cryptographic permission grant validation with expiration timestamps and delegator signature verification]",
        "target_files": "contract/src/access/mod.rs, contract/src/lib.rs",
        "problem": "assign_role, revoke_role, and grant_permission currently invoke Address::generate(&env) to simulate caller authentication, causing all RBAC operations to fail permanently in production environments.",
        "solution": "Refactor all RBAC methods to accept explicit caller: Address arguments, enforce caller.require_auth(), and verify that caller has AdminAccess permission in instance storage.",
        "criteria": "RBAC functions require real cryptographic authentication; unauthorized callers rejected with Error::Unauthorized; permission expiration dates enforced."
    },
    {
        "tag": "SC-FINAL-10",
        "title": "[SC-FINAL-10] Groth16 / UltraPlonk Verifier Gas Optimization via Precompiled Elliptic Curve Arithmetic",
        "category": "Smart Contract",
        "eta": "5-6 Days (Sprint: ZK & Cryptography)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "ZK",
            "Gas"
        ],
        "subtasks": "[Easy: Optimize verification key storage packing] + [Medium: Leverage BN254 / BLS12-381 pairing precompiles] + [Advanced: Compact Groth16 zero-knowledge verifier executing under 2,500,000 CPU instructions enabling private task execution within normal ledger limits]",
        "target_files": "contract/src/zk.rs, contract/src/snark-aggregator.rs",
        "problem": "Standard on-chain zero-knowledge pairing checks can exceed transaction CPU budgets, restricting private task verification to isolated or subsidized testnet environments.",
        "solution": "Optimize the on-chain zk-SNARK verifier. Utilize compact representation for G1/G2 proof points, minimize heap allocations, and batch scalar multiplications to fit proof verification comfortably inside mainnet gas allowances.",
        "criteria": "Groth16 proof verification consumes < 2.5M CPU instructions; invalid proof inputs fail validation cleanly; gas benchmarks documented for mainnet readiness."
    },
    {
        "tag": "SC-FINAL-11",
        "title": "[SC-FINAL-11] MEV-Resistant Fair-Sequencing via Threshold Encrypted Task Payloads & Batch Commits",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: MEV & Consensus)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "MEV",
            "Security"
        ],
        "subtasks": "[Easy: Store encrypted commitment hashes in mempool ring buffer] + [Medium: Enforce commit-reveal ledger delay window] + [Advanced: Threshold decryption key revelation unlocking task execution arguments only after block ordering is finalized, preventing sandwiching and front-running]",
        "target_files": "contract/src/mempool.rs, contract/src/mev_protection.rs, contract/src/lib.rs",
        "problem": "Keepers and arbitrage bots can inspect public execution payloads in the mempool to front-run profitable liquidations, DEX rebalancings, and limit orders.",
        "solution": "Implement a commit-reveal threshold encryption scheme. Users register tasks with encrypted parameters; keepers commit block ordering without knowing transaction contents; payloads decrypt atomically during execution.",
        "criteria": "Encrypted tasks cannot be decoded prior to revelation phase; sandwich attacks become mathematically impossible; missed reveal penalties enforced."
    },
    {
        "tag": "SC-FINAL-12",
        "title": "[SC-FINAL-12] Flash-Loan Reentrancy & Re-Entrant Liquidation Proof Guards in Multi-Asset Swaps",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Security & DeFi)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Security",
            "DeFi"
        ],
        "subtasks": "[Easy: Add flash-loan active execution status flag] + [Medium: Lock task escrow state during external flash-swap callback] + [Advanced: Atomic balance differential verification ensuring flash loans are fully repaid with accrued premium before execution state resolves]",
        "target_files": "contract/src/security.rs, contract/src/lib.rs",
        "problem": "Complex liquidation tasks utilizing flash liquidity from external DEX pools can be exploited via reentrant callbacks to drain task gas escrows or trigger double-liquidations.",
        "solution": "Deploy specialized flash-loan execution wrappers. Enforce strict invariant checks ensuring contract balance delta matches or exceeds borrowed amount plus fee before completing state finalization.",
        "criteria": "Reentrant calls during flash loan callbacks immediately revert; under-repayment reverts entire transaction atomically; zero loss of protocol liquidity."
    },
    {
        "tag": "SC-FINAL-13",
        "title": "[SC-FINAL-13] Cross-Contract Call Error Propagation & Granular Execution Revert Decoding",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Core Protocol)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Error-Handling",
            "Architecture"
        ],
        "subtasks": "[Easy: Audit catch-all Error::ReentrantCall in invoke_contract_with_guard] + [Medium: Parse target contract custom error discriminants] + [Advanced: Structured ExecutionStepRecord emission containing exact target revert codes (OutOfGas, CustomError, AssertionFailed) for keeper telemetry]",
        "target_files": "contract/src/events.rs, contract/src/security.rs, contract/src/lib.rs",
        "problem": "Target contract invocation failures currently panic with a false Error::ReentrantCall regardless of whether the actual cause was an assertion failure, out-of-gas, or invalid arguments, blinding off-chain diagnostic engines.",
        "solution": "Refactor security::invoke_contract_with_guard to capture and bubble up real Soroban error codes. Distinguish between actual reentrancy violations, target contract logic reverts, and parameter mismatches.",
        "criteria": "Real error codes preserved in execution traces; ReentrantCall only returned on true reentrancy violations; indexer successfully captures detailed failure reasons."
    },
    {
        "tag": "SC-FINAL-14",
        "title": "[SC-FINAL-14] Optimistic State Channel Challenge Window & Interactive Merkle Tree Bisection Refactor",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Layer 2 & Scaling)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "State-Channels",
            "Layer2"
        ],
        "subtasks": "[Easy: Define Merkle state channel challenge parameters] + [Medium: Implement challenge timelock countdown logic] + [Advanced: Logarithmic round bisection contract validating off-chain state transition roots and slashing dishonest channel participants]",
        "target_files": "contract/src/merkle_state_channel.rs, contract/src/state_channel.rs",
        "problem": "Off-chain micro-task execution channels require an infallible dispute resolution protocol to prevent malicious keepers from committing invalid state roots on-chain.",
        "solution": "Build an interactive verification game. If a committed state root is contested, the contract coordinates a logarithmic bisection dispute to isolate the single contentious instruction and executes it on-chain.",
        "criteria": "Bisection converges within ceil(log2(N)) rounds; honest challenger receives slashed bond of dishonest submitter; final state settles correctly on L1."
    },
    {
        "tag": "SC-FINAL-15",
        "title": "[SC-FINAL-15] Sybil-Resistant Keeper Slashing Engine with Proof-of-Misbehavior Penalties",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Staking & Security)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Slashing",
            "Staking"
        ],
        "subtasks": "[Easy: Track keeper active bonded stakes] + [Medium: Implement automated missed execution penalty calculation] + [Advanced: Cryptographic double-execution proof verification triggering instant 50% stake slashing and burning with remaining 50% paid as bounty to whistleblower]",
        "target_files": "contract/src/governance.rs, contract/src/escrow_pool.rs, contract/src/lib.rs",
        "problem": "Unbonded or unpenalized keepers can front-run honest keepers, hoard task assignments, or fail to execute tasks during market volatility without economic consequence.",
        "solution": "Enforce minimum bonded stake for keeper registration. Implement an objective slashing mechanism where cryptographically provable misbehavior (double-signing, skipped priority windows) slashes bonded funds.",
        "criteria": "Misbehaving keepers slashed deterministically; slashed tokens distributed to insurance vault and whistleblower; bonded balance constraints strictly enforced."
    },
    {
        "tag": "SC-FINAL-16",
        "title": "[SC-FINAL-16] Automated Gas Refund Calculation with Sub-Satoshi Dust Prevention & Underflow Checks",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Math & Gas)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Math",
            "Gas"
        ],
        "subtasks": "[Easy: Audit gas refund calculation formulas in gas_refund.rs] + [Medium: Implement zero-dust fee splitting helper using div_ceil and div_floor] + [Advanced: Math invariant verification guaranteeing exact balance conservation across millions of fractional reward splits]",
        "target_files": "contract/src/math.rs, contract/src/gas_refund.rs",
        "problem": "Integer division truncation in fee splitting and escrow refunds can accumulate unaccounted dust balances over millions of executions, slowly drifting contract solvency.",
        "solution": "Implement a zero-dust math library for fee splitting. Ensure protocol fee + keeper reward + refunded balance precisely equals total consumed gas escrow down to the single stroop.",
        "criteria": "Zero dust tokens lost across 1,000,000 simulated refund splits; underflow and overflow mathematically impossible; proptest invariant suites pass."
    },
    {
        "tag": "SC-FINAL-17",
        "title": "[SC-FINAL-17] SEP-41 Dynamic Multi-Token Escrow Liquidation & Slippage-Bounded DEX Routing",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: DeFi Integration)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "DeFi",
            "Tokens"
        ],
        "subtasks": "[Easy: Add token whitelist registry in persistent storage] + [Medium: Interface with Phoenix and Soroswap DEX router contracts] + [Advanced: Multi-hop atomic token swap converting non-XLM fees to native gas with strict minimum output assertions and fallback unwinds]",
        "target_files": "contract/src/dex_router.rs, contract/src/gas.rs",
        "problem": "Creators who fund tasks with USDC or other assets face task halts if the contract cannot dynamically swap collateral to native XLM required for underlying Soroban ledger fees.",
        "solution": "Integrate an on-chain DEX router module. When a task requires XLM replenishment, the contract routes approved SEP-41 tokens through decentralized liquidity pools with slippage checks.",
        "criteria": "Approved SEP-41 tokens successfully converted to XLM during execution; slippage breaches revert cleanly without loss of principal; router failures degrade gracefully."
    },
    {
        "tag": "SC-FINAL-18",
        "title": "[SC-FINAL-18] Native Soroban Event Schema Standardization & Versioned Canonical Topics",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Observability)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Events",
            "Indexer"
        ],
        "subtasks": "[Easy: Catalog all event symbols in events.rs] + [Medium: Standardize event topic structure to (Symbol('SoroTask'), Symbol(EventName), Symbol('v1'), id)] + [Advanced: Comprehensive event payload packing optimizing indexer parsing and emitting complete state deltas]",
        "target_files": "contract/src/events.rs, contract/src/lib.rs",
        "problem": "Non-standardized or unversioned event topics cause indexer deserialization errors whenever contract schemas are updated, corrupting historical analytics.",
        "solution": "Standardize all emitted contract events to follow a strict 4-tuple topic format with explicit versioning (v1, v2) and structured data payloads.",
        "criteria": "Every event conforms to the canonical topic schema; indexer parses 100% of emitted events without fallback heuristics; event schema documentation published."
    },
    {
        "tag": "SC-FINAL-19",
        "title": "[SC-FINAL-19] Decentralized Autonomous Keeper Registry with Bonded Staking & Delegation Multipliers",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Staking & Governance)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Keepers",
            "Staking"
        ],
        "subtasks": "[Easy: Add keeper registration struct and minimum bond threshold] + [Medium: Track community stake delegation to top-performing keepers] + [Advanced: Time-weighted average stake (TWAS) multiplier increasing execution priority for long-term staked keeper nodes]",
        "target_files": "contract/src/governance.rs, contract/src/lib.rs",
        "problem": "Without bonded stakes, malicious or under-resourced nodes can flood the keeper pool, spam transactions, and degrade task execution reliability.",
        "solution": "Deploy a decentralized keeper registry. Keepers must bond minimum protocol tokens; community token holders can delegate stake to reputable keepers, earning a share of execution bounties.",
        "criteria": "Unbonded nodes cannot execute tasks; delegation rewards accrue and distribute accurately; unbonding timelocks prevent flash-stake manipulation."
    },
    {
        "tag": "SC-FINAL-20",
        "title": "[SC-FINAL-20] On-Chain Quadratic Voting Engine for Protocol Parameter Governance Proposals",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Governance)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Governance",
            "Voting"
        ],
        "subtasks": "[Easy: Store parameter change proposal structs] + [Medium: Implement quadratic cost calculation (votes = sqrt(tokens))] + [Advanced: Quorum verification and automated proposal execution applying approved fee and limit changes directly to contract instance storage]",
        "target_files": "contract/src/governance.rs, contract/src/lib.rs",
        "problem": "Simple token-weighted voting allows whales to monopolize protocol fee parameters and centralized governance configurations.",
        "solution": "Implement on-chain quadratic voting for protocol parameter updates (e.g. protocol_fee_bps, max_tasks_per_block). Voting power scales with the square root of staked tokens.",
        "criteria": "Quadratic voting calculations prevent plutocratic capture; quorum thresholds strictly enforced; passed proposals apply state updates automatically upon timelock expiry."
    },
    {
        "tag": "SC-FINAL-21",
        "title": "[SC-FINAL-21] Zero-Knowledge Membership Proof Verification for Private Automation Execution",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: ZK & Privacy)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "ZK",
            "Privacy"
        ],
        "subtasks": "[Easy: Store sparse Merkle tree root of eligible private task creators] + [Medium: Verify zk-SNARK proof of set membership] + [Advanced: Execute private automated calls where creator identity and trigger conditions remain completely shielded on-chain]",
        "target_files": "contract/src/private_tasks.rs, contract/src/zk.rs",
        "problem": "Public contract storage exposes which institutional accounts are triggering private DeFi strategies, allowing competitors to track trading signals.",
        "solution": "Incorporate zero-knowledge membership proofs. Creators deposit into a shielded anonymity set; keepers execute tasks by verifying a zk-SNARK proof of authorized membership without revealing creator address.",
        "criteria": "Zero creator address data logged on-chain; nullifier tracking prevents double-spend/double-execution; proof verification adheres to gas caps."
    },
    {
        "tag": "SC-FINAL-22",
        "title": "[SC-FINAL-22] Cross-Chain CCIP State Proof Relay & Cryptographic Merkle Root Verification",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Cross-Chain)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Cross-Chain",
            "Security"
        ],
        "subtasks": "[Easy: Define cross-chain state message data format] + [Medium: Track trusted foreign chain block header roots] + [Advanced: Verify cryptographic Merkle Patricia Trie proofs validating that an EVM contract event occurred before triggering Soroban task]",
        "target_files": "contract/src/ccip.rs, contract/src/task.rs",
        "problem": "Cross-chain automations reliant on centralized relayers risk executing unauthorized tasks if the relayer is compromised.",
        "solution": "Implement cryptographic state proof validation. Accept Merkle proofs of foreign chain state events (EVM/Solana) and verify inclusion against trusted state roots before triggering local contract execution.",
        "criteria": "Cryptographic proof validation eliminates centralized relayer trust; invalid state roots rejected; end-to-end foreign event trigger passes integration tests."
    },
    {
        "tag": "SC-FINAL-23",
        "title": "[SC-FINAL-23] Dynamic Carbon Emission Offset Accounting & Automatic Green Credit Retirement",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Sustainability)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Carbon",
            "ESG"
        ],
        "subtasks": "[Easy: Record CPU instruction gas consumption per execution] + [Medium: Calculate estimated carbon emissions using network energy coefficients] + [Advanced: Deduct fraction of execution fee into carbon vault and trigger periodic retirement of verified on-chain carbon offset tokens]",
        "target_files": "contract/src/carbon.rs, contract/src/lib.rs",
        "problem": "Enterprise institutional clients require verifiably net-zero blockchain automation infrastructure to comply with environmental sustainability mandates.",
        "solution": "Deploy real-time carbon offset accounting. Calculate estimated energy consumption from CPU/instruction counters and allocate a micro-fee to retire verified environmental credits atomically.",
        "criteria": "Carbon emissions accurately calculated per transaction; offset ledger transparently auditable on-chain; institutional compliance certificates verifiable."
    },
    {
        "tag": "SC-FINAL-24",
        "title": "[SC-FINAL-24] Decentralized CoW Swap Clearing Solver with Fair Clearing Price Determination",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: DeFi)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Batching",
            "DeFi"
        ],
        "subtasks": "[Easy: Parse batch swap intent orders] + [Medium: Match opposing buy/sell token amounts] + [Advanced: Uniform clearing price calculation settling overlapping volume peer-to-peer with zero AMM slippage and routing only net residual imbalance to external pools]",
        "target_files": "contract/src/batch.rs, contract/src/lib.rs",
        "problem": "Executing individual recurring swap tasks on AMMs incurs high fees, negative price impact, and exposes users to maximal extractable value (MEV).",
        "solution": "Construct an on-chain Coincident of Wants (CoW) batch clearing solver. Match opposing orders within the same ledger block at a single fair clearing price, bypassing liquidity pool fees.",
        "criteria": "Opposing orders settle peer-to-peer at uniform prices; zero AMM fee charged on matched volume; residual liquidity routed safely."
    },
    {
        "tag": "SC-FINAL-25",
        "title": "[SC-FINAL-25] Protocol Insurance Pool Tranche Waterfall with Automatic Insolvency Haircuts",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Insurance & Risk)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Insurance",
            "Risk"
        ],
        "subtasks": "[Easy: Define Junior and Senior insurance tranches] + [Medium: Implement loss absorption waterfall logic] + [Advanced: Automated claims processing settling validated task execution failures with proportional tranche haircuts while maintaining senior solvency]",
        "target_files": "contract/src/protocol_insurance.rs, contract/src/insurance.rs",
        "problem": "Extreme market volatility or catastrophic oracle failures can trigger multiple simultaneous insurance claims, threatening protocol-wide liquidity.",
        "solution": "Design a tranched risk waterfall insurance vault. Junior tranches absorb first-loss risk in exchange for higher premium yields; Senior tranches provide reserve capital with liquidation protection.",
        "criteria": "Waterfall risk absorption functions under simulated 100% loss stress tests; claims settle automatically upon validated proof of failure; senior tranche capital protected."
    },
    {
        "tag": "SC-FINAL-26",
        "title": "[SC-FINAL-26] Deterministic DAG Dependency Cycle Prevention & Execution Topology Ordering",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: DAG & Architecture)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "DAG",
            "Architecture"
        ],
        "subtasks": "[Easy: Store task parent/child dependency links] + [Medium: Enforce MAX_DEPENDENCY_DEPTH limit of 5] + [Advanced: On-chain Tarjan / DFS cycle detection preventing circular dependencies and guaranteeing deterministic execution order]",
        "target_files": "contract/src/dag.rs, contract/src/task.rs",
        "problem": "Circular task dependencies (Task A depends on B which depends on A) deadlock keeper execution pipelines and permanently lock gas escrows.",
        "solution": "Implement deterministic on-chain cycle detection. Reject any dependency addition that introduces a closed loop or exceeds maximum pipeline depth using an efficient depth-first validation algorithm.",
        "criteria": "Circular dependency graphs rejected with Error::CircularDependency; valid multi-stage DAGs execute in topological order; gas consumption for graph validation bounded."
    },
    {
        "tag": "SC-FINAL-27",
        "title": "[SC-FINAL-27] Trailing Stop-Loss & Dynamic Slippage Oracle Engine for Automated DEX Orders",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Trading Automations)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Trading",
            "Oracles"
        ],
        "subtasks": "[Easy: Track peak asset price in persistent storage] + [Medium: Calculate trailing stop trigger price = peak_price * (1 - trail_pct)] + [Advanced: Automated order execution when oracle price drops below trailing threshold with dynamic slippage bounding based on pool depth]",
        "target_files": "contract/src/trailing_stop_loss.rs, contract/src/lib.rs",
        "problem": "Static stop-loss automations fail to lock in profits as asset prices rise, forcing traders to manually update stop-loss levels continuously.",
        "solution": "Deploy an on-chain trailing stop-loss manager. The contract tracks high-water mark prices from authenticated oracle feeds and automatically ratchets trigger thresholds upwards as prices appreciate.",
        "criteria": "Stop-loss trigger price ratchets up with new price peaks; triggers execution when price breaches threshold; slippage bounds protect against flash crashes."
    },
    {
        "tag": "SC-FINAL-28",
        "title": "[SC-FINAL-28] Verifiable Delay Function (VDF) Proof Verification for Anti-Frontrunning Timelocks",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Cryptography)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "VDF",
            "Security"
        ],
        "subtasks": "[Easy: Define VDF challenge parameters and difficulty iterations] + [Medium: Parse Wesolowski / Pietrzak VDF proof inputs] + [Advanced: On-chain modular exponentiation proof verification ensuring verifiable sequential delay elapsed before critical task unlocks]",
        "target_files": "contract/src/resolver.rs, contract/src/lib.rs",
        "problem": "Clock manipulation by network validators or miner front-running can circumvent timestamp-based timelocks in high-stakes auctions or liquidations.",
        "solution": "Integrate Verifiable Delay Function (VDF) verification. Require a mathematically verifiable non-parallelizable sequential computation proof to prove true wall-clock delay has elapsed.",
        "criteria": "VDF proofs verified in sub-second contract execution time; forged proofs rejected; front-running attacks rendered ineffective."
    },
    {
        "tag": "SC-FINAL-29",
        "title": "[SC-FINAL-29] Dynamic Protocol Fee Sharing with Staking Vaults & Fee Burning Sink",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Tokenomics)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Tokenomics",
            "Economics"
        ],
        "subtasks": "[Easy: Configure fee split ratios (Stakers, Treasury, Burn)] + [Medium: Implement automatic token burn via Stellar asset burn mechanism] + [Advanced: Pro-rata reward distribution streaming fees to staking vault without requiring manual claim transactions]",
        "target_files": "contract/src/gas.rs, contract/src/escrow_pool.rs, contract/src/lib.rs",
        "problem": "Centralized fee accumulation in an admin treasury creates single-point-of-failure regulatory liabilities and fails to incentivize decentralized community staking.",
        "solution": "Implement an automated fee waterfall. Execution fees split deterministically: 50% to active keeper, 30% to staking reward pool, 10% permanently burned (deflationary sink), and 10% to community treasury.",
        "criteria": "Fee splits execute atomically on every transaction; burn transactions provably reduce circulating supply; staker rewards accrue correctly."
    },
    {
        "tag": "SC-FINAL-30",
        "title": "[SC-FINAL-30] Safe Batch Execution Multicall with Atomic Rollback & Partial Execution Policies",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Batch Execution)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Batching",
            "Architecture"
        ],
        "subtasks": "[Easy: Parse batch task execution requests] + [Medium: Implement All-or-Nothing vs Best-Effort execution modes] + [Advanced: Atomic rollback ensuring a single reverted sub-task does not leave partial state modifications while refunding unused gas escrows]",
        "target_files": "contract/src/batch.rs, contract/src/lib.rs",
        "problem": "Executing multiple tasks sequentially across individual transactions wastes base ledger fees and leaves dependent tasks in inconsistent states if intermediate calls fail.",
        "solution": "Deploy an advanced Multicall batch executor. Allow keepers to bundle up to 20 ready tasks in a single atomic transaction, supporting both strict atomic rollback and resilient best-effort execution modes.",
        "criteria": "Atomic mode reverts all sub-calls if any single call fails; best-effort mode executes valid tasks and logs detailed failure diagnostics; gas savings > 30% over single transactions."
    },
    {
        "tag": "SC-FINAL-31",
        "title": "[SC-FINAL-31] Keeper Inactivity Detection & Automated Stake Forfeiture via Epoch Heartbeats",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Keepers & Staking)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Keepers",
            "Reliability"
        ],
        "subtasks": "[Easy: Store keeper last-active ledger timestamp] + [Medium: Define max inactivity epoch window] + [Advanced: Permissionless trigger allowing anyone to challenge and slash inactive keeper nodes who retain task reservations without submitting executions]",
        "target_files": "contract/src/governance.rs, contract/src/lib.rs",
        "problem": "Keepers can register, lock priority execution assignments, and go offline, starving tasks of execution while preventing fallback keepers from stepping in.",
        "solution": "Implement an on-chain heartbeat and inactivity monitor. If a designated keeper fails to submit a heartbeat or execution within the epoch window, their priority window expires and bonded stake is penalized.",
        "criteria": "Inactive keepers flagged automatically; task reservations released immediately to secondary keepers; repeat offenders de-registered."
    },
    {
        "tag": "SC-FINAL-32",
        "title": "[SC-FINAL-32] Cross-Contract Flash Swap Arbitrageur with Guaranteed Profit Margin Assertion",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: DeFi & MEV)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Arbitrage",
            "DeFi"
        ],
        "subtasks": "[Easy: Define cross-pool price discrepancy triggers] + [Medium: Borrow flash liquidity from AMM Pool A] + [Advanced: Execute swap in Pool B, repay Pool A flash loan, and enforce min_profit_threshold >= flash_fee + keeper_reward or revert atomically]",
        "target_files": "contract/src/synthetic_arbitrageur.rs, contract/src/lib.rs",
        "problem": "Automated arbitrage tasks risk losing funds if pool reserves shift during execution, resulting in net negative transactions that drain creator escrows.",
        "solution": "Build an atomic arbitrage enforcement engine. The contract evaluates execution profitability before and after pool hops, strictly reverting if net proceeds do not exceed the minimum profit threshold.",
        "criteria": "Unprofitable arbitrage attempts revert atomically with zero capital loss; positive profits deposit directly into task gas escrow; slippage assertions enforced."
    },
    {
        "tag": "SC-FINAL-33",
        "title": "[SC-FINAL-33] Dynamic NFT Soulbound Reputation Badges Minted via Keeper Performance Milestones",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Reputation & NFTs)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "NFT",
            "Reputation"
        ],
        "subtasks": "[Easy: Track keeper lifetime success count and uptime metrics] + [Medium: Define tiered metadata milestones (Bronze, Silver, Gold, Platinum)] + [Advanced: Non-transferable Soulbound NFT minted to keeper address updating dynamic SVG visual metadata on-chain upon reaching execution milestones]",
        "target_files": "contract/src/dynamic_nft.rs, contract/src/lib.rs",
        "problem": "Task creators lack on-chain verifiable proof of a keeper's historical reliability and performance quality when assigning high-value private execution jobs.",
        "solution": "Deploy a non-transferable Soulbound token reputation system. The contract dynamically mints and upgrades keeper tier badges based on verified execution volume, uptime, and low latency records.",
        "criteria": "Tokens are non-transferable (soulbound); metadata upgrades automatically on milestone completion; creator whitelist filters can require minimum reputation badge."
    },
    {
        "tag": "SC-FINAL-34",
        "title": "[SC-FINAL-34] Decentralized Rate Limiting via Leaky-Bucket Token Metering per Target Contract",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Rate Limiting)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Rate-Limiting",
            "Security"
        ],
        "subtasks": "[Easy: Store target invocation timestamp and capacity counters] + [Medium: Implement continuous leak rate based on elapsed ledger sequences] + [Advanced: Atomic capacity deduction rejecting calls exceeding target contract burst limits without corrupting task state]",
        "target_files": "contract/src/rate_limiter.rs, contract/src/lib.rs",
        "problem": "Automated keeper tasks can unintentionally DDoS a target downstream protocol contract by submitting dozens of simultaneous invocations in the same ledger.",
        "solution": "Integrate an on-chain leaky bucket rate limiter per target address. Tasks targeting congested contracts are throttled and requeued without slashing keeper stake or wasting creator gas.",
        "criteria": "Target invocation rate strictly throttled to configured capacity; excess calls skip gracefully without transaction failure; bucket refills smoothly over time."
    },
    {
        "tag": "SC-FINAL-35",
        "title": "[SC-FINAL-35] Secure Signature Permitted Task Registration (EIP-2612 / SEP Equivalent Off-Chain Signatures)",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: UX & Security)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Gasless",
            "Signatures"
        ],
        "subtasks": "[Easy: Define PermitRegistration typed signature struct] + [Medium: Verify ED25519 / Secp256k1 cryptographic signature against creator address] + [Advanced: Nonce-based replay protection allowing gasless task creation sponsored by dApp relayers]",
        "target_files": "contract/src/lib.rs, contract/src/task.rs",
        "problem": "New web3 users must acquire XLM and submit on-chain transactions just to register their first recurring task, creating massive onboarding friction.",
        "solution": "Implement gasless task registration via cryptographic authorization signatures. Users sign an off-chain structured intent; a sponsoring relayer submits the transaction on-chain.",
        "criteria": "Signature authentication verifies creator address cryptographically; sequential nonces prevent replay attacks; tasks initialize with identical security guarantees."
    },
    {
        "tag": "SC-FINAL-36",
        "title": "[SC-FINAL-36] Automated Staking Yield Compounding & Auto-Refill Engine for Depleted Gas Escrows",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Yield & Escrow)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Yield",
            "Escrow"
        ],
        "subtasks": "[Easy: Interface with external Soroban yield vault contracts] + [Medium: Accrue proportional yield shares on idle task escrow balances] + [Advanced: Automated yield harvesting harvesting accrued interest to top off task gas reserves, achieving self-sustaining perpetual automations]",
        "target_files": "contract/src/escrow_pool.rs, contract/src/lib.rs",
        "problem": "Recurring tasks eventually halt when their gas balance depletes, requiring continuous manual deposit maintenance from creators.",
        "solution": "Build an escrow yield optimizer. Idle task escrow funds deposit into approved liquidity or staking strategies; accrued rewards automatically replenish the task's gas balance.",
        "criteria": "Idle balances generate verifiable yield; harvested yield credited to task escrow; tasks maintain indefinite runtime without manual top-ups."
    },
    {
        "tag": "SC-FINAL-37",
        "title": "[SC-FINAL-37] Multi-Oracle Medianizer with Outlier Rejection & Byzantine Fault Tolerance",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Oracles & Security)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Oracles",
            "Security"
        ],
        "subtasks": "[Easy: Accept feeds from Chainlink, Band, Pyth, and Reflector oracles] + [Medium: Sort reported prices and calculate median] + [Advanced: Outlier rejection discarding feeds deviating > 5% from cluster and circuit-breaking if fewer than 3 valid sources report]",
        "target_files": "contract/src/oracle.rs, contract/src/lib.rs",
        "problem": "Relying on a single price oracle introduces catastrophic vulnerability to flash loan oracle exploits, stale data, and API downtime.",
        "solution": "Implement an on-chain medianizer oracle aggregator. Aggregate price feeds across minimum 3 independent providers, discard extreme outliers, and compute the mathematical median.",
        "criteria": "Price calculation immune to single-oracle compromise; rogue feeds rejected automatically; median calculation accurate to 8 decimal places."
    },
    {
        "tag": "SC-FINAL-38",
        "title": "[SC-FINAL-38] Cryptographic Time-Lock Puzzle Decryption Gate for Secret-Condition Automations",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Cryptography)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Cryptography",
            "Privacy"
        ],
        "subtasks": "[Easy: Store RSA time-lock puzzle parameters (N, a, t, enc_key)] + [Medium: Accept solution proof from keeper] + [Advanced: On-chain proof verification verifying solution key decrypts confidential task instructions precisely at the predetermined future time]",
        "target_files": "contract/src/security.rs, contract/src/private_tasks.rs",
        "problem": "Creators cannot schedule future executions based on confidential triggers (e.g. sealed-bid auction closes or private release schedules) without revealing trigger data in advance.",
        "solution": "Integrate cryptographic time-lock puzzles (Rivest-Shamir-Wagner). Encrypt task details such that no party can decrypt the payload before a fixed number of sequential operations have completed.",
        "criteria": "Payloads remain confidential until puzzle is solved; puzzle solution verified on-chain in constant time; tasks execute cleanly upon decryption."
    },
    {
        "tag": "SC-FINAL-39",
        "title": "[SC-FINAL-39] Emergency Circuit Breaker Unpause Multi-Signature Quorum with Delay Cooldown",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Emergency Response)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Security",
            "CircuitBreaker"
        ],
        "subtasks": "[Easy: Require M-of-N guardian signatures to propose unpause] + [Medium: Implement mandatory 24-hour unpause observation cooldown] + [Advanced: Automated sanity check validating all balances, invariants, and oracles before protocol resumes full execution mode]",
        "target_files": "contract/src/circuit_breaker.rs, contract/src/lib.rs",
        "problem": "Unpausing a halted protocol prematurely after a security incident risks exposing funds to recurring exploits before patches are fully verified.",
        "solution": "Implement a formal unpause protocol requiring multi-signature approval from at least 3-of-5 independent security guardians, followed by an automated invariant verification check.",
        "criteria": "Unpause requires multi-sig threshold; 24-hour cooldown enforced; invariant validation must pass before execution unlocks."
    },
    {
        "tag": "SC-FINAL-40",
        "title": "[SC-FINAL-40] Granular Gas Token Allowance Spending via Explicit Contract Transfer Approvals",
        "category": "Smart Contract",
        "eta": "2-3 Days (Sprint: Tokens & Security)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Tokens",
            "Security"
        ],
        "subtasks": "[Easy: Audit token client transfer calls across register and deposit] + [Medium: Implement exact-amount pull patterns using token allowance] + [Advanced: Strict validation ensuring contract never pulls more than creator authorized, preventing allowance over-drain exploits]",
        "target_files": "contract/src/gas.rs, contract/src/lib.rs",
        "problem": "Loose token transfer approvals can allow buggy contract logic to drain creator balances beyond intended escrow amounts.",
        "solution": "Enforce strict allowance verification. Verify that contract only pulls the exact gas amount requested for the task, immediately recording received funds into persistent escrow records.",
        "criteria": "No excess tokens pulled from creator; transfer failures revert cleanly with InsufficientAllowance; zero lingering transfer approvals."
    },
    {
        "tag": "SC-FINAL-41",
        "title": "[SC-FINAL-41] Decentralized Dispute Arbitration Court with Staked Juror Consensus",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Governance & Disputes)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Disputes",
            "Governance"
        ],
        "subtasks": "[Easy: Register juror staking pool] + [Medium: Commit-reveal voting on disputed task outcomes] + [Advanced: Schelling point reward distribution rewarding jurors who voted with the majority and slashing dishonest outliers]",
        "target_files": "contract/src/governance.rs, contract/src/lib.rs",
        "problem": "Subjective automated tasks (e.g. AI-generated data validation, real-world delivery confirmation) cannot be verified purely via deterministic math.",
        "solution": "Deploy a decentralized arbitration court module. Randomly selected staked jurors vote on execution validity via commit-reveal Schelling point consensus.",
        "criteria": "Juror selection weighted by stake; majority voters earn arbitration fees; dissenting outliers penalized; disputed escrows resolved fairly."
    },
    {
        "tag": "SC-FINAL-42",
        "title": "[SC-FINAL-42] Cross-Ledger State Snapshots for Historical Execution State Channel Disputes",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: State Channels)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Snapshots",
            "Storage"
        ],
        "subtasks": "[Easy: Store circular buffer of recent ledger hashes] + [Medium: Validate historical state proof against recorded snapshot] + [Advanced: Dispute resolution referencing verified past ledger states up to 10,000 ledgers prior]",
        "target_files": "contract/src/storage.rs, contract/src/state_channel.rs",
        "problem": "State channel disputes often require proving past ledger state transitions that are no longer accessible in the immediate active ledger context.",
        "solution": "Store an on-chain rolling ring buffer of historical state roots. Enable disputants to prove past account states and balances using Merkle inclusion proofs.",
        "criteria": "Historical roots retained across configurable epoch; inclusion proofs verify in sub-linear time; expired snapshots pruned safely."
    },
    {
        "tag": "SC-FINAL-43",
        "title": "[SC-FINAL-43] Zero-Knowledge Rollup Batch Verification for L2 High-Frequency Keeper Tasks",
        "category": "Smart Contract",
        "eta": "5-6 Days (Sprint: ZK & L2)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "ZK",
            "Rollup"
        ],
        "subtasks": "[Easy: Define ZK rollup batch header struct] + [Medium: Aggregate 100 off-chain micro-task state transitions into single proof] + [Advanced: Verify recursive SNARK proof on-chain settling 100 tasks in a single 500,000 CPU transaction]",
        "target_files": "contract/src/zk.rs, contract/src/batch.rs",
        "problem": "Sub-second gaming and trading loops congest L1 ledgers if individual executions are submitted independently.",
        "solution": "Implement a specialized ZK-Rollup verifier contract. Keepers execute hundreds of high-frequency tasks off-chain and commit an aggregated succinct recursive proof settling all state changes simultaneously.",
        "criteria": "100 tasks settle in a single transaction; gas per task reduced by > 90%; proof validation strictly asserts off-chain state tree integrity."
    },
    {
        "tag": "SC-FINAL-44",
        "title": "[SC-FINAL-44] Task Portfolio Escrow Pooling with Priority Gas Allocation per Sub-Task",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Portfolio Management)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Portfolio",
            "Gas"
        ],
        "subtasks": "[Easy: Define Portfolio struct grouping multiple task IDs under single creator] + [Medium: Maintain shared escrow balance pool] + [Advanced: Dynamic gas allocation prioritizing critical tasks (liquidations) over routine tasks when portfolio balance approaches depletion]",
        "target_files": "contract/src/task.rs, contract/src/gas.rs",
        "problem": "Enterprise protocols managing dozens of tasks must fund each escrow individually, leading to stranded capital in low-frequency tasks while critical tasks run dry.",
        "solution": "Create pooled portfolio escrows. Creators deposit into a single master escrow; the contract dynamically routes gas to any active sub-task according to user-defined priority tiers.",
        "criteria": "Single deposit funds multiple tasks; high-priority tasks execute reliably when funds are low; depleted portfolio halts safely without debt."
    },
    {
        "tag": "SC-FINAL-45",
        "title": "[SC-FINAL-45] Byzantine Keeper Committee Consensus Verification for High-Value Executions",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Security & Consensus)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Consensus",
            "Security"
        ],
        "subtasks": "[Easy: Configure high-value threshold (e.g. > 100,000 XLM)] + [Medium: Require threshold BLS/Ed25519 signature aggregate from keeper committee] + [Advanced: Multi-signature committee attestation confirming execution parameters before triggering high-value transaction]",
        "target_files": "contract/src/governance.rs, contract/src/lib.rs",
        "problem": "For high-value automations (such as multi-million dollar treasury transfers), relying on a single keeper creates severe rogue-agent and extortion risks.",
        "solution": "Enforce Byzantine Committee Consensus for executions above a configurable value threshold. Require at least 2/3 + 1 cryptographic signatures from staked committee keepers.",
        "criteria": "Single keeper cannot trigger high-value execution alone; threshold aggregate signature verified on-chain; invalid committees rejected."
    },
    {
        "tag": "SC-FINAL-46",
        "title": "[SC-FINAL-46] Dynamic TWAS (Time-Weighted Average Stake) Calculation for Keeper Slashing Resistance",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Staking & Economics)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Staking",
            "Math"
        ],
        "subtasks": "[Easy: Record keeper stake modification history with timestamps] + [Medium: Compute time-weighted average stake over 30-day window] + [Advanced: Weight keeper assignment probability by TWAS, preventing flash-loan staking attacks]",
        "target_files": "contract/src/governance.rs, contract/src/escrow_pool.rs",
        "problem": "Attackers can borrow massive token amounts via flash loans, register as keepers, seize task execution priority, and attack the protocol within a single block.",
        "solution": "Implement Time-Weighted Average Stake (TWAS) scoring. Execution priority and governance rights scale with the duration stake has been bonded, rendering flash-loan staking useless.",
        "criteria": "Instantaneous stake increases provide zero immediate priority boost; 30-day TWAS calculation matches mathematical integral; flash-loan attacks defeated."
    },
    {
        "tag": "SC-FINAL-47",
        "title": "[SC-FINAL-47] Cross-Shard Task Invocation Interface for Scaled Soroban State Architectures",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: Protocol Architecture)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Scaling",
            "Architecture"
        ],
        "subtasks": "[Easy: Define asynchronous cross-shard invocation message format] + [Medium: Implement two-phase commit protocol (Prepare / Commit)] + [Advanced: Atomic state reconciliation guaranteeing cross-shard automations execute without ghost state anomalies]",
        "target_files": "contract/src/storage.rs, contract/src/lib.rs",
        "problem": "As Soroban scales to multi-shard execution, synchronous cross-contract calls between contracts residing on distinct state shards will fail.",
        "solution": "Design an asynchronous two-phase cross-shard execution interface. The contract prepares the task execution locally, emits a shard invocation intent, and finalizes upon receipt of the execution receipt.",
        "criteria": "Cross-shard messages formatted to future Soroban specifications; two-phase commit guarantees atomicity; timeout refunds locked funds safely."
    },
    {
        "tag": "SC-FINAL-48",
        "title": "[SC-FINAL-48] Automated Collateral Rebalancing Trigger via Multi-DEX Liquidity Depth Evaluation",
        "category": "Smart Contract",
        "eta": "4-5 Days (Sprint: DeFi Automations)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "DeFi",
            "Liquidity"
        ],
        "subtasks": "[Easy: Query liquidity pool reserves across Phoenix and Soroswap] + [Medium: Calculate optimal rebalance swap size using constant-product formula] + [Advanced: Trigger atomic collateral rebalance when position health factor drops within 10% of liquidation threshold]",
        "target_files": "contract/src/dex_router.rs, contract/src/lib.rs",
        "problem": "Borrowers in lending protocols suffer punitive liquidation penalties when collateral ratios breach limits before they can manually post additional assets.",
        "solution": "Build an automated defensive collateral rebalancer. The contract monitors debt health factors and automatically swaps secondary reserves to pay down debt before liquidators can strike.",
        "criteria": "Rebalance triggers before liquidation threshold is reached; slippage optimized across DEX pools; loan health restored to safe buffer."
    },
    {
        "tag": "SC-FINAL-49",
        "title": "[SC-FINAL-49] Formal Fuzzing & Mutation Testing Suite for Arithmetic Invariants & Overflow Defenses",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: QA & Testing)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Testing",
            "Security"
        ],
        "subtasks": "[Easy: Set up cargo-fuzz and proptest harnesses] + [Medium: Define mutation properties for all math and fee division operations] + [Advanced: 10,000,000 iteration fuzz test suite executing arbitrary sequence of deposits, cancellations, and executions with zero panics or invariant violations]",
        "target_files": "contract/src/proptest.rs, contract/src/test.rs",
        "problem": "Subtle arithmetic edge cases (e.g. division by zero on 0 bps fees, overflow on extreme timestamp intervals) can slip past basic unit tests.",
        "solution": "Deploy an industrial-grade property-based fuzzing suite. Stress test every entrypoint with randomized inputs, boundary values (0, u64::MAX, i128::MAX), and adversarial call sequences.",
        "criteria": "10 million fuzz iterations pass with zero panics; 100% mutation kill rate on critical math routines; property test regression reports published in CI."
    },
    {
        "tag": "SC-FINAL-50",
        "title": "[SC-FINAL-50] Mainnet Genesis Contract Deployment, Genesis State Initialization & Key Revocation Protocol",
        "category": "Smart Contract",
        "eta": "3-4 Days (Sprint: Production Launch)",
        "labels": [
            "contract",
            "advanced",
            "production-readiness",
            "Deployment",
            "Mainnet"
        ],
        "subtasks": "[Easy: Prepare mainnet genesis configuration script with production addresses] + [Medium: Deploy optimized WASM to Stellar Mainnet via stellar-cli] + [Advanced: Execute init_proxy with multi-sig governance address and irrevocably revoke initial deployer bootstrap keys]",
        "target_files": "contract/Cargo.toml, scripts/setup-contracts.sh, contract/src/lib.rs",
        "problem": "Deploying to mainnet with temporary developer admin keys or uninitialized parameters creates critical security vulnerabilities on day one.",
        "solution": "Establish a bulletproof mainnet deployment procedure. Deploy optimized bytecode, initialize proxy governance with the hardware-backed multi-sig treasury, verify on-chain bytecode hashes, and burn deployer bootstrap privileges.",
        "criteria": "Contract deployed and verified on Stellar Mainnet; governance transferred to multi-sig; deployer privileges permanently revoked; genesis audit verified."
    },
    {
        "tag": "BE-FINAL-01",
        "title": "[BE-FINAL-01] backend-abi-registry Complete Architectural Refactor, Syntax Error Resolution & Module Isolation",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "backend",
            "advanced",
            "production-readiness",
            "Bug",
            "Architecture"
        ],
        "subtasks": "[Easy: Analyze current backend-abi-registry/index.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "backend-abi-registry/index.js, backend-abi-registry/server.js, backend-abi-registry/package.json",
        "problem": "backend-abi-registry crashes on startup due to missing closing brace at line 321, dangling 'main' token at line 159, non-existent requires (./taskFlowGraph, ./envValidator, ./signer), and module.exports overwrite wiping out helper exports.",
        "solution": "Refactor backend-abi-registry: fix syntax errors, remove orphan requires, restore helper exports, and provide clean standalone service architecture with 100% unit test coverage.",
        "criteria": "npm test --prefix backend-abi-registry passes with 0 errors; server starts up cleanly on port 3002; OpenAPI docs accessible; helper exports intact."
    },
    {
        "tag": "BE-FINAL-02",
        "title": "[BE-FINAL-02] Distributed Redlock Fencing Token Synchronization Across Multi-Region Keeper Clusters",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Distributed-Systems",
            "Reliability"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/lock.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/lock.js, keeper/src/distributedIdempotency.js",
        "problem": "Multiple keeper processes across different geographical regions risk executing the same task concurrently during split-brain network partitions.",
        "solution": "Implement Redlock distributed locking with monotonically increasing fencing tokens across 5 independent Redis instances. Verify fencing token validity on-chain before execution.",
        "criteria": "Zero dual-execution races during simulated network partition; lock acquisition latency < 25ms; automatic release on process crash."
    },
    {
        "tag": "BE-FINAL-03",
        "title": "[BE-FINAL-03] Keeper Distributed Rate Limiter Redis Fail-Safe Clustering & Token Bucket Synchronization",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Rate-Limiting",
            "Infrastructure"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/distributedRateLimiter.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/distributedRateLimiter.js, keeper/src/concurrency.js",
        "problem": "When Redis cluster experiences intermittent failovers, distributed rate limiters degrade abruptly, risking exceeding Soroban RPC node throttling thresholds.",
        "solution": "Enhance DistributedRateLimiter with local in-memory sliding window fallback, asynchronous token synchronization, and exponential backoff retry during Redis cluster reconnects.",
        "criteria": "RPC limits never exceeded during Redis outages; cluster-wide token synchronization within 50ms; automatic recovery upon Redis reconnection."
    },
    {
        "tag": "BE-FINAL-04",
        "title": "[BE-FINAL-04] Machine Learning Task Readiness Predictor Latency Decoupling & Benchmark Normalization",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Testing",
            "Performance"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/ml-execution-predictor.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/ml-execution-predictor.js, keeper/__tests__/ml_readiness_predictor.test.js",
        "problem": "Wall-clock latency assertions (< 2ms) in ml_readiness_predictor.test.js fail intermittently in CI under multi-core parallel CPU contention.",
        "solution": "Decouple inference benchmarking from wall-clock system time using high-resolution performance counters (process.hrtime.bigint) and calibrate variance thresholds for CI environments.",
        "criteria": "Unit tests pass reliably across both local machines and CI runners; inference execution remains strictly sub-millisecond; zero flakiness."
    },
    {
        "tag": "BE-FINAL-05",
        "title": "[BE-FINAL-05] Real-Time Flash Loan & Isolation Forest Anomaly Detection Engine Benchmark Hardening",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Security",
            "ML"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/fraudDetection.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/fraudDetection.js, keeper/__tests__/fraudDetection.test.js",
        "problem": "Anomaly detection latency SLA check (< 10ms) causes flaky CI test runs when CPU resources spike during Jest test suite execution.",
        "solution": "Optimize Isolation Forest tree traversal and feature matrix computations with vector caching. Decouple SLA tests into dedicated non-flaky benchmark suites.",
        "criteria": "Anomaly detection executes in < 3ms average; test suite achieves 100% pass rate in CI; auto-pause triggers reliably on simulated flash loan attacks."
    },
    {
        "tag": "BE-FINAL-06",
        "title": "[BE-FINAL-06] Indexer High-Availability Active-Passive Failover with PostgreSQL Consensus Leader Election",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "High-Availability",
            "Database"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/ha.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/ha.js, indexer/src/dbRouter.js",
        "problem": "Single indexer instance creates a single point of failure; an indexer crash leaves user dashboards stale and stops webhook notifications.",
        "solution": "Implement active-passive high availability using PostgreSQL advisory locks and heartbeat pinging. Standby indexer seamlessly takes over event ingestion within 3 seconds of leader failure.",
        "criteria": "Zero dropped events during leader node termination; failover completes in < 3 seconds; database lock ownership transfers safely."
    },
    {
        "tag": "BE-FINAL-07",
        "title": "[BE-FINAL-07] Native SQLite/PostgreSQL Dual Driver Optimization & C++ Addon ABI Compatibility for Node v24/v26",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "NodeJS",
            "Cross-Platform"
        ],
        "subtasks": "[Easy: Analyze current indexer/package.json architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/package.json, indexer/knexfile.js",
        "problem": "Native node_sqlite3.node bindings fail to load under Node v26 environments, breaking ledgerAuditor and merkle tests due to C++ ABI mismatch.",
        "solution": "Configure cross-compiled prebuild binaries and introduce pure JavaScript / WASM SQLite fallback (sql.js / better-sqlite3) when native compilation is unavailable.",
        "criteria": "All indexer tests execute cleanly under Node v20, v22, v24, and v26; zero native binding missing errors; dual database driver verified."
    },
    {
        "tag": "BE-FINAL-08",
        "title": "[BE-FINAL-08] Complete Indexer Test Suite Harmonization & Automated CI Migration Runner Verification",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "CI/CD",
            "Testing"
        ],
        "subtasks": "[Easy: Analyze current indexer/package.json architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/package.json, indexer/test/",
        "problem": "13 indexer test files (merkle.test.js, crossChain.indexing.test.js, wsServer.test.js, etc.) are omitted from indexer/package.json test script, hiding regressions.",
        "solution": "Harmonize all test files into a unified test script runner with automated Knex migration rollback and teardown sandboxing.",
        "criteria": "All 27 indexer test suites execute in npm test; 100% pass rate; migrations cleanly rollback and migrate forward without orphan state."
    },
    {
        "tag": "BE-FINAL-09",
        "title": "[BE-FINAL-09] Zero-Knowledge Proof Generation Worker Pool Autoscaling with KEDA & GPU/WASM Offloading",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "zk-service",
            "advanced",
            "production-readiness",
            "Scaling",
            "ZK"
        ],
        "subtasks": "[Easy: Analyze current zk-proof-service/server.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "zk-proof-service/server.js, zk-proof-service/lib/proof-cache.js",
        "problem": "High concurrency bursts of private task registrations cause memory saturation and timeouts on fixed-capacity ZK prover instances.",
        "solution": "Deploy a dynamic KEDA worker pool autoscaling based on pending proof queue length. Offload witness generation to multithreaded WASM/Rust workers.",
        "criteria": "Proof queue latency remains < 5 seconds under 100 concurrent requests; workers scale from 2 to 20 dynamically; memory limits respected."
    },
    {
        "tag": "BE-FINAL-10",
        "title": "[BE-FINAL-10] Real-Time Soroban RPC Node Round-Robin Failover & Dynamic Health Score Circuit Breaker",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "RPC",
            "Reliability"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/rpcWrapper.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/rpcWrapper.js, keeper/src/poller.js",
        "problem": "Relying on a single Stellar RPC endpoint causes keepers to miss execution deadlines when the public RPC rate-limits or falls behind ledgers.",
        "solution": "Implement an intelligent multi-RPC pool manager. Continuously benchmark endpoint latency, track ledger synchronization height, and route traffic to the healthiest node.",
        "criteria": "Instant failover when an RPC node returns 429 or 503; traffic steered by latency weights; zero missed task executions during provider outages."
    },
    {
        "tag": "BE-FINAL-11",
        "title": "[BE-FINAL-11] Cryptographic HSM/KMS Cloud Key Management Integration for Keeper Signer Wallets",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Security",
            "Key-Management"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/signers/kmsSigner.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/signers/kmsSigner.js, keeper/src/keyManager.js",
        "problem": "Storing keeper private keys in local environment variables or plaintext disk files exposes funds to host compromise or container escape vulnerabilities.",
        "solution": "Integrate AWS KMS and Google Cloud KMS signing adapters. Private keys never leave hardware security modules; keepers request cryptographic signatures via IAM roles.",
        "criteria": "Zero plaintext keys stored in memory or disk; signatures generated within 50ms; audit logs record every signing event in CloudTrail."
    },
    {
        "tag": "BE-FINAL-12",
        "title": "[BE-FINAL-12] Comprehensive OpenTelemetry Distributed Tracing & W3C Trace Context Propagation across Services",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "observability",
            "advanced",
            "production-readiness",
            "OpenTelemetry",
            "Monitoring"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/otel.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/otel.js, indexer/src/otel.js, backend-abi-registry/index.js",
        "problem": "Debugging delayed task executions across Keeper -> RPC -> Contract -> Indexer is difficult without end-to-end trace correlation.",
        "solution": "Instrument all backend microservices with OpenTelemetry W3C traceparent context propagation. Export trace trees to Jaeger / Honeycomb.",
        "criteria": "Unified trace ID tracks task from keeper polling to blockchain confirmation and frontend indexing; spans capture exact microsecond latencies."
    },
    {
        "tag": "BE-FINAL-13",
        "title": "[BE-FINAL-13] Kafka / RabbitMQ Event Ingestion Pipeline for Sub-Second Indexer Throughput at 10,000 TPS",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Streaming",
            "Performance"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/kafka.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/kafka.js, indexer/src/eventConsumer.js",
        "problem": "Direct database insertion of blockchain events becomes a bottleneck during high-throughput network activity, blocking event processing.",
        "solution": "Decouple event ingestion from database persistence using a partitioned message queue. Ingest events into Kafka topics and process with consumer workers.",
        "criteria": "Sustained throughput of 10,000 events/second; zero database write-lock contention; backpressure buffer prevents service crashes."
    },
    {
        "tag": "BE-FINAL-14",
        "title": "[BE-FINAL-14] GraphQL API Query Complexity Engine & Deep Field Depth Limiter Rate Throttling",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "GraphQL",
            "Security"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/graphql/api.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/graphql/api.js, indexer/src/graphql/complexity.js",
        "problem": "Adversarial clients can submit nested circular GraphQL queries (tasks -> events -> task -> events) to exhaust indexer memory and CPU.",
        "solution": "Deploy strict query complexity scoring and AST depth validation. Reject any query exceeding depth > 5 or total calculated complexity points > 250.",
        "criteria": "Malicious recursive queries rejected with 400 Bad Request; complexity calculated before execution; authorized clients query complex graphs safely."
    },
    {
        "tag": "BE-FINAL-15",
        "title": "[BE-FINAL-15] Real-Time WebSocket Multiplexing Hub with Client Topic Subscriptions & Backpressure Control",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "WebSockets",
            "Scaling"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/wsServer.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/wsServer.js, keeper/src/streamHub.js",
        "problem": "Thousands of simultaneous frontend dashboard connections overwhelm WebSocket memory buffers if all clients receive the full firehose of network events.",
        "solution": "Implement topic-based WebSocket multiplexing. Clients subscribe only to specific task IDs, creator addresses, or keeper channels with backpressure buffering.",
        "criteria": "Server supports 50,000 concurrent WebSocket connections; message delivery latency < 30ms; disconnected clients cleaned up without socket leaks."
    },
    {
        "tag": "BE-FINAL-16",
        "title": "[BE-FINAL-16] Automated Database Partitioning & Parquet Archival Strategy with AWS S3 / DuckDB Querying",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Database",
            "Archival"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/archival.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/archival.js, indexer/migrations/005_partitioning.js",
        "problem": "Unbounded growth of historical execution records degrades primary PostgreSQL index performance and escalates database hosting expenses.",
        "solution": "Implement monthly range partitioning on execution tables. Automatically compress records older than 90 days into columnar Parquet files on S3 queryable via DuckDB.",
        "criteria": "Primary DB storage footprint reduced by 70%; historical analytics remain queryable via S3 DuckDB in < 500ms; automated monthly partition maintenance."
    },
    {
        "tag": "BE-FINAL-17",
        "title": "[BE-FINAL-17] SSRF Defense & Webhook Dispatcher Circuit Breaker for User Event Notifications",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Security",
            "Webhooks"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/webhooks/dispatcher.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/webhooks/dispatcher.js, indexer/src/webhooks/ssrfGuard.js",
        "problem": "User-registered webhook URLs can target internal infrastructure (127.0.0.1, 169.254.169.254 AWS metadata) or stall dispatch workers on unresponsive endpoints.",
        "solution": "Implement strict SSRF protection resolving DNS and blocking private/internal IP ranges. Wrap dispatcher in an automated circuit breaker with exponential backoff and dead-letter queuing.",
        "criteria": "All internal and loopback IP destinations rejected; unresponsive webhooks trip breaker and route to DLQ; HMAC-SHA256 signatures verify authenticity."
    },
    {
        "tag": "BE-FINAL-18",
        "title": "[BE-FINAL-18] Off-Chain CoW Swap Batching Solver Engine for Clearing Opposing Limit Order Intents",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "DeFi",
            "Optimization"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/cow-swap-settlement.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/cow-swap-settlement.js, keeper/src/batchSolver.js",
        "problem": "Opposing recurring swap tasks submitted by different users are currently executed independently, paying double AMM pool fees and incurring slippage.",
        "solution": "Move cow-swap-settlement into keeper/src and implement a linear programming solver that pairs complementary buy/sell orders into atomic batch transactions.",
        "criteria": "Batch clearing reduces user swap fees by 40%; uniform price settlement prevents MEV; residual imbalances route seamlessly to DEX AMMs."
    },
    {
        "tag": "BE-FINAL-19",
        "title": "[BE-FINAL-19] P2P Gossip Network v2 (libp2p) for Decentralized Keeper Coordination without Single Point of Failure",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "P2P",
            "Decentralization"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/p2p-gossip-v2.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/p2p-gossip-v2.js, keeper/src/p2pNetwork.js",
        "problem": "Centralized keeper coordination servers create single points of failure and censorship vectors for protocol task execution.",
        "solution": "Deploy a decentralized libp2p gossipsub network. Keepers discover peers via DHT, exchange task execution claims, and coordinate priority without centralized relays.",
        "criteria": "P2P mesh operates reliably with 100+ nodes; message propagation < 100ms globally; network survives 50% node churn without dropping tasks."
    },
    {
        "tag": "BE-FINAL-20",
        "title": "[BE-FINAL-20] Gas Price Forecasting Engine using Multi-Step Autoregressive Moving Average (ARIMA)",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "AI",
            "Economics"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/gasForecaster.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/gasForecaster.js, keeper/src/gasPriceTrend.js",
        "problem": "Submitting keeper transactions based solely on instantaneous gas prices results in overpaying right before fee drops or failing during sudden fee surges.",
        "solution": "Build a predictive gas forecasting engine utilizing ARIMA and moving average models. Forecast fee movements 1\u20135 ledgers in advance to schedule executions at optimal cost.",
        "criteria": "Average transaction gas costs reduced by 18%; execution success rate during fee spikes increases to > 99%; forecasting model updates continuously."
    },
    {
        "tag": "BE-FINAL-21",
        "title": "[BE-FINAL-21] Keeper Vault Auto-Refill Engine with Multi-Sig Cold-to-Hot Treasury Relaying",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Treasury",
            "Automation"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/gasVaultRefill.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/gasVaultRefill.js, keeper/src/walletBalanceMonitor.js",
        "problem": "High-frequency keeper worker hot wallets run out of native XLM gas unexpectedly during heavy execution sprees, halting automations.",
        "solution": "Implement automated hot wallet monitoring. When balances drop below the low-water mark, automatically request cryptographic top-off transfers from treasury vaults.",
        "criteria": "Hot wallets never run out of gas; multi-sig security constraints maintained; automated alerting triggers if treasury reserves reach warning thresholds."
    },
    {
        "tag": "BE-FINAL-22",
        "title": "[BE-FINAL-22] Dead Letter Queue (DLQ) Auto-Reconciliation & Alerting with PagerDuty / Opsgenie Webhooks",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Operations",
            "SRE"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/deadLetter.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/deadLetter.js, keeper/src/alerts.js",
        "problem": "Failed tasks pushed to the Dead Letter Queue currently require manual operator inspection, delaying remediation of persistent smart contract errors.",
        "solution": "Build an automated DLQ inspector. Categorize failure causes (contract panic, gas depletion, network timeout), attempt intelligent retries, and escalate unresolvable faults to PagerDuty.",
        "criteria": "Transient failures auto-recover without human intervention; actionable alerts dispatched with complete execution traces; zero silent task drops."
    },
    {
        "tag": "BE-FINAL-23",
        "title": "[BE-FINAL-23] Multi-Tenant API Gateway with JWT Role-Based Access Control & Rate Limiting per Project",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "backend",
            "advanced",
            "production-readiness",
            "API-Gateway",
            "Security"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/apiGateway.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/apiGateway.js, keeper/src/auth.js",
        "problem": "Enterprise institutional clients require isolated API keys, project-scoped rate limits, and granular read/write permissions to integrate SoroTask into internal workflows.",
        "solution": "Implement a multi-tenant API gateway with JWT authorization, HMAC request signing, and per-project usage quotas enforced via Redis sliding window token buckets.",
        "criteria": "API keys authenticate with sub-millisecond overhead; rate limits enforced strictly per project tier; usage metrics scraped by Prometheus."
    },
    {
        "tag": "BE-FINAL-24",
        "title": "[BE-FINAL-24] Zero-Knowledge Trusted Setup Ceremony Coordinator & ZKey Integrity Checksum Validator",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "zk-service",
            "advanced",
            "production-readiness",
            "ZK",
            "Security"
        ],
        "subtasks": "[Easy: Analyze current zk-proof-service/lib/ceremonyCoordinator.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "zk-proof-service/lib/ceremonyCoordinator.js, zk-proof-service/index.js",
        "problem": "Using unverified or corrupt proving keys (.zkey) can compromise the privacy or soundness of all zero-knowledge task validations.",
        "solution": "Develop an automated cryptographic integrity validator. At startup, audit SHA-256 checksums of all circuit proving keys against an immutable on-chain registry.",
        "criteria": "Corrupted or tampered .zkey files rejected immediately at startup; cryptographic verification logs emitted; zero vulnerability to proving key tampering."
    },
    {
        "tag": "BE-FINAL-25",
        "title": "[BE-FINAL-25] Automated Database Drift Detection & Dual-State Reconciliation with On-Chain Ledger States",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Reconciliation",
            "Integrity"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/reconciliation.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/reconciliation.js, indexer/src/staleTasks.js",
        "problem": "Network reorgs, RPC timeouts, or indexer restarts can cause off-chain indexed database state to diverge from true on-chain contract state.",
        "solution": "Implement an automated dual-state reconciliation worker. Continuously sample on-chain task states, detect discrepancies, and execute automated non-destructive repair jobs.",
        "criteria": "Zero state drift between database and blockchain; reorgs detected and corrected within 2 ledgers; repair actions logged with audit trails."
    },
    {
        "tag": "BE-FINAL-26",
        "title": "[BE-FINAL-26] Stale Task Purge & Auto-Cancel Daemon with Safe Creator Escrow Refund Tracking",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Maintenance",
            "Cleanup"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/staleTasks.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/staleTasks.js, keeper/src/taskValidator.js",
        "problem": "Tasks whose target contracts have been destroyed or whose intervals have lapsed for over a year clutter the active index and consume keeper polling bandwidth.",
        "solution": "Build an automated lifecycle auditor. Identify permanently inactive tasks, trigger contract cancellation to refund locked escrows to creators, and archive records.",
        "criteria": "Dead tasks safely retired; creator escrows returned; active polling index size reduced by 25%, boosting keeper scan efficiency."
    },
    {
        "tag": "BE-FINAL-27",
        "title": "[BE-FINAL-27] Cross-Chain State Observer for EVM, Cosmos, and Solana Light Client State Proof Feeds",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Cross-Chain",
            "Interoperability"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/crossChainObserver.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/crossChainObserver.js, indexer/src/crossChain.js",
        "problem": "Executing cross-chain conditional tasks requires reliable real-time observation of foreign blockchains without relying on centralized oracle vendors.",
        "solution": "Deploy multi-chain light client event listeners tracking EVM, Cosmos, and Solana finality. Construct cryptographic Merkle inclusion proofs for on-chain submission.",
        "criteria": "Sub-second event detection across foreign chains; cryptographic proofs generated accurately; automated Soroban task trigger executes within 1 ledger of foreign finality."
    },
    {
        "tag": "BE-FINAL-28",
        "title": "[BE-FINAL-28] Keeper Dynamic Concurrency Governor Adjusting In-Flight Executions Based on Memory/CPU Pressure",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Performance",
            "Optimization"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/concurrency.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/concurrency.js, keeper/src/resourceEstimator.js",
        "problem": "Fixed concurrency limits cause keepers to underutilize resources during light tasks and crash with out-of-memory errors during heavy cryptographic batches.",
        "solution": "Implement an adaptive PID concurrency controller. Continuously monitor Node.js event loop lag, memory RSS, and CPU utilization, dynamically scaling parallel execution workers.",
        "criteria": "Keeper node memory remains bounded under 1.5 GB; throughput maximizes dynamically based on host specs; zero out-of-memory crashes."
    },
    {
        "tag": "BE-FINAL-29",
        "title": "[BE-FINAL-29] Microsecond Transaction Mempool Sniffer for Front-Running & Sandwich Attack Detection",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "MEV",
            "Trading"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/mempoolSniffer.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/mempoolSniffer.js, keeper/src/mempool.js",
        "problem": "Predatory arbitrageurs can monitor Stellar transaction queues to front-run keeper liquidation transactions, stealing execution bounties.",
        "solution": "Deploy a low-latency mempool sniffer connected to Stellar Core overlay peers. Detect competing transactions in flight and trigger fee bumping (RBF) to preserve priority.",
        "criteria": "Competing transactions detected within 15ms; automated fee bump protects profitable liquidations; keeper bounty retention increases by 35%."
    },
    {
        "tag": "BE-FINAL-30",
        "title": "[BE-FINAL-30] Automated Chaos Engineering & Network Partition Simulation Harness for Keeper Resiliency",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "testing",
            "advanced",
            "production-readiness",
            "Chaos-Engineering",
            "SRE"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/chaosTestHarness.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/chaosTestHarness.js, keeper/src/chaosRpcServer.js",
        "problem": "Untested network edge cases (e.g. 50% packet drop, 10-second RPC latency spikes) cause unhandled promise rejections and state desynchronization in production.",
        "solution": "Build an automated Chaos Engineering harness. Inject latency, drop packets, simulate RPC forks, and randomly terminate leader nodes during test runs.",
        "criteria": "Keeper cluster survives 100% of injected chaos scenarios without data corruption; unhandled rejections eliminated; SRE resilience score verified."
    },
    {
        "tag": "BE-FINAL-31",
        "title": "[BE-FINAL-31] Secure Webhook HMAC-SHA256 Signing & Replay Attack Defense with Nonce Windows",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Security",
            "Webhooks"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/webhooks/dispatcher.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/webhooks/dispatcher.js, indexer/src/webhookAuth.js",
        "problem": "Unsigned webhook payloads allow man-in-the-middle attackers to spoof execution success notifications to user backends, triggering invalid off-chain operations.",
        "solution": "Sign all outbound webhook requests with HMAC-SHA256 using a shared secret. Include X-SoroTask-Timestamp and X-SoroTask-Signature headers with a 5-minute validity window.",
        "criteria": "Payload tampering mathematically detected; replay attacks rejected by timestamp window; client verification libraries provided in Python, Node, and Go."
    },
    {
        "tag": "BE-FINAL-32",
        "title": "[BE-FINAL-32] Prometheus SLA/SLO Custom Exporter Tracking MTTR, Error Budget, and Execution Latency",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "monitoring",
            "advanced",
            "production-readiness",
            "Metrics",
            "SLO"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/sloMetrics.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/sloMetrics.js, keeper/src/metrics.js",
        "problem": "Enterprise contracts require contractual Service Level Agreements (99.99% execution reliability within 60s of trigger criteria satisfaction).",
        "solution": "Develop a specialized Prometheus SLO exporter. Track Error Budget consumption, Mean Time to Recovery (MTTR), 95th/99th percentile execution delays, and keeper uptime.",
        "criteria": "Real-time Grafana dashboard tracking SLOs; automated alerting when Error Budget burns > 2% per hour; compliance reports generated automatically."
    },
    {
        "tag": "BE-FINAL-33",
        "title": "[BE-FINAL-33] Distributed Idempotency Key Engine with Redis TTL & Transaction Fingerprinting",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Idempotency",
            "Reliability"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/distributedIdempotency.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/distributedIdempotency.js, keeper/src/idempotency.js",
        "problem": "Network retries on ambiguous RPC timeouts can accidentally trigger duplicate contract transactions, consuming double gas or executing tasks twice.",
        "solution": "Implement distributed idempotency key management. Compute unique deterministic transaction fingerprints (hash of task ID, interval, block height, and payload).",
        "criteria": "Duplicate transaction submissions prevented across all worker threads; idempotent requests return original receipt; zero accidental double-executions."
    },
    {
        "tag": "BE-FINAL-34",
        "title": "[BE-FINAL-34] PostgreSQL TimescaleDB Hypertable Optimization for Microsecond Historical Execution Logs",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Database",
            "Performance"
        ],
        "subtasks": "[Easy: Analyze current indexer/migrations/002_timescaledb.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/migrations/002_timescaledb.js, indexer/src/db.js",
        "problem": "Querying execution history across millions of past task runs causes high index latency and slow dashboard page loads.",
        "solution": "Convert execution log storage to TimescaleDB Hypertables. Implement automatic chunking, native columnstore compression, and materialized continuous aggregates for hourly metrics.",
        "criteria": "Historical query response times drop from 2.5s to < 80ms; database disk footprint compressed by 85%; hourly rollup queries execute instantaneously."
    },
    {
        "tag": "BE-FINAL-35",
        "title": "[BE-FINAL-35] Disaster Recovery Orchestrator with RPO < 10s and RTO < 60s Cross-Region Backup Replication",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "infra",
            "advanced",
            "production-readiness",
            "Disaster-Recovery",
            "Infrastructure"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/dr-orchestrator.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/dr-orchestrator.js, scripts/backup/dr_failover.sh",
        "problem": "A regional AWS/GCP datacenter outage must not take down the SoroTask autonomous network or result in lost indexing data.",
        "solution": "Build an automated Disaster Recovery orchestrator with cross-region active database replication, automated DNS failover via Cloudflare, and automated keeper cluster revival.",
        "criteria": "Recovery Point Objective (RPO) < 10 seconds; Recovery Time Objective (RTO) < 60 seconds; DR drills pass with zero operator intervention."
    },
    {
        "tag": "BE-FINAL-36",
        "title": "[BE-FINAL-36] Edge CDN Cache Purge Pipeline on Smart Contract Invalidation & Upgrade Events",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "CDN",
            "Caching"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/cacheInvalidator.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/cacheInvalidator.js, indexer/test/cacheInvalidator.test.js",
        "problem": "Edge CDN proxies (Cloudflare/Fastly) caching contract ABIs and task states serve stale responses after contract upgrades or task cancellations.",
        "solution": "Implement instant CDN cache purging via Cloudflare API. When the indexer detects a ContractUpgraded or TaskModified event, purge associated surrogate keys in < 150ms.",
        "criteria": "Edge cache purge latency < 150ms globally; stale read rate < 0.01%; API cache hit ratio maintains > 95% on public read endpoints."
    },
    {
        "tag": "BE-FINAL-37",
        "title": "[BE-FINAL-37] Automated Secret Rotation Engine for Database Passwords, RPC Tokens, and Signing Keys",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "security",
            "advanced",
            "production-readiness",
            "Security",
            "DevOps"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/secretsManager.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/secretsManager.js, keeper/src/keyRotation.js",
        "problem": "Static API keys and database credentials remaining unchanged for months violate SOC2 / ISO27001 enterprise compliance standards.",
        "solution": "Implement automated credential rotation integrating AWS Secrets Manager and HashiCorp Vault. Rotate database passwords, RPC keys, and JWT secrets with zero service downtime.",
        "criteria": "Secrets rotate automatically every 30 days; dual-authentication windows prevent connection drops during rotation; compliance audit reports exported."
    },
    {
        "tag": "BE-FINAL-38",
        "title": "[BE-FINAL-38] Cryptographic Merkle Root Prover for Periodic Ledger Audit Trail Publishing",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "indexer",
            "advanced",
            "production-readiness",
            "Audit",
            "Cryptography"
        ],
        "subtasks": "[Easy: Analyze current indexer/src/ledgerAuditor.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "indexer/src/ledgerAuditor.js, indexer/src/merkle.js",
        "problem": "Third-party auditors require immutable proof that historical indexed task records have not been secretly altered or deleted in the SQL database.",
        "solution": "Implement a cryptographic audit logger. Construct hourly Merkle trees of all indexed transactions and publish the Merkle root hash directly onto the Stellar blockchain.",
        "criteria": "Database integrity verifiably provable against on-chain Merkle roots; unauthorized row modification detected immediately; cryptographic audit tools provided."
    },
    {
        "tag": "BE-FINAL-39",
        "title": "[BE-FINAL-39] Multi-Network Keeper Daemon Supporting Concurrent Mainnet, Testnet, and Futurenet Instances",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Architecture",
            "Multi-Network"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/coordinator.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/coordinator.js, keeper/src/config.js",
        "problem": "Running separate keeper codebases for testnet and mainnet creates configuration divergence and increases operational maintenance overhead.",
        "solution": "Refactor keeper coordinator to support multi-network orchestration within a single clustered daemon. Manage isolated network worker threads with independent RPC endpoints and keys.",
        "criteria": "Single keeper cluster concurrently powers Mainnet and Testnet tasks; network isolation prevents cross-network transaction leaks; configuration unified in YAML."
    },
    {
        "tag": "BE-FINAL-40",
        "title": "[BE-FINAL-40] High-Performance Batch Read Dispatcher for Soroban getLedgerEntries Aggregation",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Performance",
            "RPC"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/readBatcher.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/readBatcher.js, keeper/src/poller.js",
        "problem": "Fetching task states individually via single JSON-RPC requests floods nodes and causes keepers to hit RPC rate limits rapidly.",
        "solution": "Implement an intelligent RPC batching layer. Aggregate up to 100 task storage keys into a single Soroban getLedgerEntries RPC call with deduplication.",
        "criteria": "RPC request volume reduced by 85%; polling cycle duration drops from 1200ms to < 180ms; CPU and network bandwidth conserved."
    },
    {
        "tag": "BE-FINAL-41",
        "title": "[BE-FINAL-41] Off-Chain Condition Sandbox Runtime with WebAssembly Isolation & Fuel Metering",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Security",
            "Wasm"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/resolverRuntime.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/resolverRuntime.js, keeper/src/resolver.js",
        "problem": "Complex custom off-chain condition resolvers submitted by users can contain infinite loops, memory leaks, or malicious exploits targeting keeper host processes.",
        "solution": "Execute off-chain condition resolvers within an isolated WebAssembly sandbox (Wasmtime/V8) with strict CPU fuel metering and memory quotas (max 32 MB).",
        "criteria": "Malicious infinite loops halted safely when fuel exhausts; host filesystem and network access completely isolated; resolver execution safe and deterministic."
    },
    {
        "tag": "BE-FINAL-42",
        "title": "[BE-FINAL-42] Synthetic Monitoring Canary Probe Simulating Continuous End-to-End Task Cycles",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "monitoring",
            "advanced",
            "production-readiness",
            "Canary",
            "SRE"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/canaryProber.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/canaryProber.js, scripts/synthetic-monitoring.js",
        "problem": "Subtle infrastructure bugs can go undetected during quiet network hours until a real user's high-value transaction fails.",
        "solution": "Deploy a synthetic canary probe running 24/7. Every 5 minutes, the canary registers a micro-task, verifies keeper pickup, asserts execution, and validates indexer ingestion.",
        "criteria": "Automated canary detects regressions before real users are affected; end-to-end latency graphed continuously; instant SRE alerts on cycle failure."
    },
    {
        "tag": "BE-FINAL-43",
        "title": "[BE-FINAL-43] Zero-Downtime Blue/Green Service Deployment Pipeline with Automated Canary Routing",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "devops",
            "advanced",
            "production-readiness",
            "CI/CD",
            "Kubernetes"
        ],
        "subtasks": "[Easy: Analyze current terraform/services.tf architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "terraform/services.tf, .github/workflows/deploy.yml",
        "problem": "Deploying backend service updates must not disrupt active keeper polling loops or drop in-flight blockchain transactions.",
        "solution": "Configure an enterprise Blue/Green deployment pipeline on Kubernetes/ECS. Gradually shift traffic (10% -> 50% -> 100%) while monitoring error telemetry, with automated rollback on anomaly.",
        "criteria": "Zero dropped transactions during deployment; automated rollback within 15 seconds if 5xx errors breach 0.5%; zero downtime service updates."
    },
    {
        "tag": "BE-FINAL-44",
        "title": "[BE-FINAL-44] Dynamic Gas Escrow Rebalancer Moving Liquidity Between Underfunded and Idle Tasks",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Escrow",
            "Automation"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/reserveRebalancer.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/reserveRebalancer.js, keeper/src/gasTracker.js",
        "problem": "Users with multiple tasks frequently experience failures on high-frequency tasks while low-frequency tasks sit on surplus escrow funds.",
        "solution": "Build an automated escrow rebalancer. With user pre-authorization, intelligently redistribute surplus gas balances from idle tasks to underfunded active tasks.",
        "criteria": "Task halts due to gas depletion decrease by 75%; rebalance transactions executed on-chain with verifiable user delegation proofs; gas utilization optimized."
    },
    {
        "tag": "BE-FINAL-45",
        "title": "[BE-FINAL-45] Byzantine Fault Detection Daemon Identifying Rogue or Censoring Keeper Nodes",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "Consensus",
            "Security"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/consensus/byzantineDetector.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/consensus/byzantineDetector.js, keeper/src/p2pNetwork.js",
        "problem": "Colluding keepers could attempt to censor specific tasks or front-run executions without detection by standard monitors.",
        "solution": "Deploy a Byzantine fault detection daemon. Analyze gossip network messages, compare execution arrival timestamps, and mathematically flag censorship or collusion patterns.",
        "criteria": "Censorship attempts detected within 3 ledgers; evidence compiled cryptographically for on-chain slashing submission; network decentralization preserved."
    },
    {
        "tag": "BE-FINAL-46",
        "title": "[BE-FINAL-46] Structured JSON Log Ingestion Pipeline with Sensitive PII & Secret Redaction Filters",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "observability",
            "advanced",
            "production-readiness",
            "Logging",
            "Security"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/logger.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/logger.js, indexer/src/logger.js",
        "problem": "Accidentally logging private keys, authorization tokens, or sensitive user webhook URLs into Datadog or CloudWatch creates severe compliance violations.",
        "solution": "Implement high-performance regex redaction filters in the root logging pipeline. Automatically mask Stellar seed keys (S...), JWT bearer tokens, and private IP addresses.",
        "criteria": "100% of sensitive secrets redacted before writing to stdout/disk; zero performance overhead (< 0.1ms per log); GDPR and SOC2 compliance satisfied."
    },
    {
        "tag": "BE-FINAL-47",
        "title": "[BE-FINAL-47] Real-Time Prometheus Alertmanager Rules for Escrow Depletion & Consensus Drift",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "monitoring",
            "advanced",
            "production-readiness",
            "Alerting",
            "DevOps"
        ],
        "subtasks": "[Easy: Analyze current monitoring/prometheus/alerts.yml architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "monitoring/prometheus/alerts.yml, monitoring/alertmanager/config.yml",
        "problem": "Missing production alert rules leaves engineering teams blind when protocol-wide escrow levels drop or keeper consensus nodes desynchronize.",
        "solution": "Configure comprehensive Alertmanager rules covering: critical escrow balances, keeper consensus split-brain, RPC latency spikes, and proof queue backpressure.",
        "criteria": "Actionable alerts route to Slack and PagerDuty with severity classification (P1/P2/P3); automated alert deduplication and suppression rules active."
    },
    {
        "tag": "BE-FINAL-48",
        "title": "[BE-FINAL-48] Automated RPC Endpoint Benchmarking & Latency-Weighted Traffic Steering",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "keeper",
            "advanced",
            "production-readiness",
            "RPC",
            "Optimization"
        ],
        "subtasks": "[Easy: Analyze current keeper/src/rpcBenchmark.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "keeper/src/rpcBenchmark.js, keeper/src/rpcWrapper.js",
        "problem": "Stellar RPC providers exhibit variable performance depending on regional peering and server load, causing random spikes in polling duration.",
        "solution": "Build a background benchmarking daemon probing RPC latency, block synchronization delay, and error rates every 30 seconds. Steer traffic dynamically to lowest-latency endpoints.",
        "criteria": "Average RPC response time reduced by 30%; slow or degraded endpoints quarantined automatically; zero disruption to keeper threads."
    },
    {
        "tag": "BE-FINAL-49",
        "title": "[BE-FINAL-49] Production Load & Stress Testing Harness Validating 10,000 Concurrent Keeper Executions",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "testing",
            "advanced",
            "production-readiness",
            "Load-Testing",
            "Performance"
        ],
        "subtasks": "[Easy: Analyze current tests/stress/loadTestHarness.js architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "tests/stress/loadTestHarness.js, tests/stress/scenarios.js",
        "problem": "Before opening the platform to institutional volume, the entire backend infrastructure must be validated under sustained 10,000 TPS load.",
        "solution": "Develop a distributed load test harness using k6 and mock Soroban nodes. Simulate 10,000 concurrent keeper workers polling, acquiring locks, and indexing events.",
        "criteria": "System sustains 10,000 concurrent tasks without deadlock or memory exhaustion; 99th percentile response time stays < 200ms; performance baseline documented."
    },
    {
        "tag": "BE-FINAL-50",
        "title": "[BE-FINAL-50] Mainnet Production Deployment & Verification Runbook for Multi-Node Kubernetes Clusters",
        "category": "Backend",
        "eta": "3-4 Days (Sprint: Backend Production Hardening)",
        "labels": [
            "infra",
            "advanced",
            "production-readiness",
            "Kubernetes",
            "Deployment"
        ],
        "subtasks": "[Easy: Analyze current terraform/cluster.tf architecture] + [Medium: Implement core resilient service logic] + [Advanced: Deploy production hardening with complete unit, integration, and stress tests]",
        "target_files": "terraform/cluster.tf, charts/sorotask-keeper/values.yaml",
        "problem": "Deploying the final production infrastructure to Kubernetes requires a battle-tested, repeatable GitOps runbook with automated secrets injection and readiness probes.",
        "solution": "Finalize production Helm charts, Terraform configurations, and Kubernetes manifests with PodDisruptionBudgets, anti-affinity rules, and sealed secrets integration.",
        "criteria": "1-click reproducible production deployment via GitOps; automated health probes ensure zero-downtime rolling updates; multi-node high availability verified."
    },
    {
        "tag": "FE-FINAL-01",
        "title": "[FE-FINAL-01] Complete TypeScript Strict Mode Compliance & Elimination of Masked Build Errors",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "TypeScript",
            "Code-Quality"
        ],
        "subtasks": "[Easy: Audit existing frontend/tsconfig.json implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/tsconfig.json, frontend/next.config.ts, frontend/app/__tests__/task-sync.test.ts",
        "problem": "next.config.ts has typescript.ignoreBuildErrors: true, masking 51 active TypeScript compilation errors across 17 files in the repository.",
        "solution": "Resolve all 51 TypeScript type errors, add explicit type annotations across tests and components, and remove ignoreBuildErrors to enforce strict type checking in CI.",
        "criteria": "npx tsc --noEmit passes with 0 errors; ignoreBuildErrors removed from next.config.ts; production build compiles cleanly without type warnings."
    },
    {
        "tag": "FE-FINAL-02",
        "title": "[FE-FINAL-02] Proxy Middleware Route Routing Optimization & JSON Error Response for Unauthenticated API Calls",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "NextJS",
            "Auth"
        ],
        "subtasks": "[Easy: Audit existing frontend/proxy.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/proxy.ts, frontend/src/middleware.ts",
        "problem": "frontend/proxy.ts redirects unauthenticated /api/* requests (such as /api/predict-task-failure) to the HTML /auth/signin page, causing client fetch parsing to crash with SyntaxError.",
        "solution": "Update proxy middleware to return structured 401 Unauthorized JSON responses for API routes rather than HTML redirects, and exempt public endpoints.",
        "criteria": "Unauthenticated API calls return clean JSON 401 status; client fetch logic handles auth errors gracefully; browser page routes preserve sign-in redirects."
    },
    {
        "tag": "FE-FINAL-03",
        "title": "[FE-FINAL-03] Keyboard Navigation Accessibility & Fast-Typing Timeout Fix in Task Creation Tests",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Accessibility",
            "Testing"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/__tests__/keyboard-navigation.test.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/__tests__/keyboard-navigation.test.tsx, frontend/app/components/TaskCreationForm.tsx",
        "problem": "userEvent.type in keyboard-navigation.test.tsx types 56-character addresses one key at a time with artificial delay, exceeding the 5-second Jest test timeout in CI.",
        "solution": "Configure userEvent.setup({ delay: null }) in tests and optimize form keyboard focus rings and ARIA accessibility labels across the task creation form.",
        "criteria": "Keyboard navigation test suite passes in < 1.5 seconds; form meets full keyboard accessibility standards; screen reader labels verified."
    },
    {
        "tag": "FE-FINAL-04",
        "title": "[FE-FINAL-04] Next.js 16 Viewport Metadata Migration across All 25+ Application Routes",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "NextJS",
            "DX"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/dashboard/layout.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/dashboard/layout.tsx, frontend/app/keepers/page.tsx, frontend/app/marketplace/page.tsx",
        "problem": "Next.js outputs dozens of warnings during production build: 'Unsupported metadata themeColor is configured in metadata export. Please move it to viewport export instead.'",
        "solution": "Migrate themeColor, width, initialScale, and viewport settings from metadata into dedicated export const viewport: Viewport across all 25+ app router pages.",
        "criteria": "Production build compiles with zero themeColor warnings; responsive viewport behavior verified across desktop, tablet, and mobile browsers."
    },
    {
        "tag": "FE-FINAL-05",
        "title": "[FE-FINAL-05] Product Tour Hydration Mismatch Resolution & Persistent Onboarding State Machine",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "UX",
            "Onboarding"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/ProductTour.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/ProductTour.tsx, frontend/tests/e2e/user-journeys-comprehensive.spec.ts",
        "problem": "ProductTour reads localStorage in useEffect after setting isOpen: true initially, causing hydration mismatch warnings and requiring e2e workarounds.",
        "solution": "Refactor ProductTour into an explicit onboarding state machine. Prevent initial DOM render until mounted and synchronize tour completion state with user account profiles.",
        "criteria": "Zero React hydration mismatch warnings in console; product tour starts smoothly for new users; e2e tests navigate all tour steps without timing hacks."
    },
    {
        "tag": "FE-FINAL-06",
        "title": "[FE-FINAL-06] Real-Time Interactive DAG Task Dependency Flow Visualizer with ReactFlow & Dagre Auto-Layout",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Data-Viz",
            "ReactFlow"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/TaskDependencyGraph.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/TaskDependencyGraph.tsx, frontend/app/graph-demo/page.tsx",
        "problem": "Visualizing complex multi-stage task pipelines in flat lists fails to convey execution dependencies, blocking parent/child status, or failure propagation.",
        "solution": "Construct an interactive Directed Acyclic Graph (DAG) visualizer using ReactFlow and Dagre. Render nodes with real-time execution states, live animated data edges, and pan/zoom controls.",
        "criteria": "DAG graph renders 100+ nodes smoothly at 60 FPS; dependency cycles highlighted in red; clicking a node inspects detailed execution history."
    },
    {
        "tag": "FE-FINAL-07",
        "title": "[FE-FINAL-07] WebAuthn / Passkey Biometric Signature Integration for Hardware-Secured Task Authorization",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "WebAuthn",
            "Security"
        ],
        "subtasks": "[Easy: Audit existing frontend/hooks/useWebAuthn.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/hooks/useWebAuthn.ts, frontend/src/lib/auth/PasskeyProvider.ts",
        "problem": "Relying solely on browser extension wallets limits mobile onboarding and exposes users to browser extension malware or clipboard hijacking.",
        "solution": "Integrate FIDO2 / WebAuthn passkey authentication. Allow users to register FaceID / TouchID biometric keys for approving task creation and emergency pause operations.",
        "criteria": "Biometric passkeys authenticate transactions seamlessly across iOS and Android; passkey credentials encrypted locally; fallback to Freighter supported."
    },
    {
        "tag": "FE-FINAL-08",
        "title": "[FE-FINAL-08] Multi-Wallet Connection Hub Supporting Freighter, xBull, Albedo, Lobstr, and Ledger Hardware",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Web3",
            "Wallet"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/context/WalletContext.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/context/WalletContext.tsx, frontend/app/lib/hardwareWallet.ts",
        "problem": "Supporting only Freighter excludes users who hold funds on mobile wallets (Lobstr, xBull) or require institutional hardware security (Ledger).",
        "solution": "Build a unified multi-wallet connection modal. Integrate Stellar Wallets Kit supporting Freighter, xBull, Albedo, Lobstr WalletConnect, and direct USB/Bluetooth Ledger devices.",
        "criteria": "Seamless wallet switching between 5+ Stellar wallet providers; hardware wallet transactions sign via APDU commands; persistent session reconnection."
    },
    {
        "tag": "FE-FINAL-09",
        "title": "[FE-FINAL-09] Enterprise Role-Based Access Control (RBAC) Dashboard with Granular Permission Delegation",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "RBAC",
            "Enterprise"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/settings/rbac/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/settings/rbac/page.tsx, frontend/src/lib/rbac/engine.ts",
        "problem": "Enterprise teams sharing a multi-sig account cannot delegate task creation or gas deposit rights to junior developers without granting full admin permissions.",
        "solution": "Build a visual RBAC administration dashboard. Account owners can invite team members, assign predefined roles (Operator, Auditor, Admin), and configure custom permission policies.",
        "criteria": "Granular permissions enforced client-side and verified against on-chain RBAC contracts; audit log records every permission modification; team invites functional."
    },
    {
        "tag": "FE-FINAL-10",
        "title": "[FE-FINAL-10] Real-Time System Health & Keeper Matrix Status Dashboard with Live WebSocket Updates",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Dashboard",
            "Observability"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/status/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/status/page.tsx, frontend/components/keeper/KeeperHealthIndicator.tsx",
        "problem": "Users cannot see whether the decentralized keeper network is actively online, creating anxiety over whether scheduled tasks will execute on time.",
        "solution": "Develop a real-time Keeper Network Status dashboard. Stream live ping latency, active keeper node counts, recent block throughput, and network health scores via WebSockets.",
        "criteria": "Dashboard updates live without page refreshes; latency matrix visualizes geographical health; degraded keeper warnings trigger proactively."
    },
    {
        "tag": "FE-FINAL-11",
        "title": "[FE-FINAL-11] In-Browser Client-Side Zero-Knowledge Groth16 Proof Generation with Web Workers & SnarkJS",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "ZK",
            "WebWorkers"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/zk-proof/browser-prover.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/zk-proof/browser-prover.ts, frontend/src/lib/zk-proof/zkProverWorker.ts",
        "problem": "Sending private task condition parameters to a server for ZK proof generation leaks confidential data and defeats the purpose of zero-knowledge privacy.",
        "solution": "Implement in-browser client-side zk-SNARK witness calculation and Groth16 proof generation using SnarkJS inside dedicated non-blocking Web Workers.",
        "criteria": "Proofs generate locally in < 3 seconds without freezing the UI thread; zero confidential parameters leave the user device; proofs verify on-chain."
    },
    {
        "tag": "FE-FINAL-12",
        "title": "[FE-FINAL-12] Predictive Task Execution Failure Diagnostic Panel with Machine Learning Confidence Scoring",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "AI",
            "UX"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/api/predict-task-failure/route.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/api/predict-task-failure/route.ts, frontend/src/components/predictive-prefetch/PredictionCard.tsx",
        "problem": "Users only discover their task failed after the execution reverts, wasting gas and delaying critical time-sensitive DeFi operations.",
        "solution": "Integrate an automated pre-execution diagnostic panel. Query the ML failure prediction model to analyze gas limits, target contract state, and pool liquidity before scheduling.",
        "criteria": "Confidence score and risk factors displayed before submission; high-risk warnings advise creators to increase gas or adjust parameters; failure rates drop by 60%."
    },
    {
        "tag": "FE-FINAL-13",
        "title": "[FE-FINAL-13] Dynamic Gas Optimization & Escrow Refill Calculator with Interactive Sliders & Historical Estimations",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Gas",
            "Calculators"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/gas-optimization/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/gas-optimization/page.tsx, frontend/components/gas/GasVaultManager.tsx",
        "problem": "Creators struggle to estimate how much XLM or USDC escrow is needed to keep a recurring task running for 30, 90, or 365 days.",
        "solution": "Build an interactive gas budgeting calculator. Users select intervals (e.g. hourly) and target contract complexity; the engine estimates total gas costs based on 30-day historical fees.",
        "criteria": "Interactive sliders project runway accurately; 1-click batch deposit tops off multiple tasks; automated email/push notifications trigger at 10% gas runway."
    },
    {
        "tag": "FE-FINAL-14",
        "title": "[FE-FINAL-14] Full Internationalization (i18n) Architecture Supporting 8 Languages with RTL Layout Support",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "i18n",
            "Accessibility"
        ],
        "subtasks": "[Easy: Audit existing frontend/i18n/request.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/i18n/request.ts, frontend/src/lib/i18n/translations.test.ts",
        "problem": "Global Stellar adoption requires localization across major regional markets (Spanish, Portuguese, Chinese, Japanese, Korean, Arabic, French, English).",
        "solution": "Implement next-intl localization with type-safe message schemas, dynamic locale routing, and full Right-to-Left (RTL) layout switching for Arabic.",
        "criteria": "8 languages fully translated and verified; RTL mirroring works seamlessly across all components; language switcher persists user preferences."
    },
    {
        "tag": "FE-FINAL-15",
        "title": "[FE-FINAL-15] High-Performance Virtualized Large Task Table Supporting 100,000+ Items with TanStack Virtual",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Performance",
            "Virtualization"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/virtualization/largeListDataPipeline.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/virtualization/largeListDataPipeline.ts, frontend/app/tasks/page.tsx",
        "problem": "Enterprise institutional accounts with thousands of automated tasks experience severe browser DOM lag when viewing the main task management table.",
        "solution": "Implement TanStack Virtual windowing for task lists and audit logs. Render only DOM elements in the active viewport with dynamic row height calculation.",
        "criteria": "Table scrolls smoothly at 60 FPS with 100,000 tasks loaded; memory footprint stays < 60 MB; instant column sorting, filtering, and bulk actions."
    },
    {
        "tag": "FE-FINAL-16",
        "title": "[FE-FINAL-16] Offline-First Local State Synchronization with IndexedDB, CRDTs, and Background Sync",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "PWA",
            "Offline"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/offline-demo/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/offline-demo/page.tsx, frontend/src/lib/collaborative/crdtDocumentManager.ts",
        "problem": "Spotty mobile network connectivity causes task creation form submissions and edits to fail silently or lose input data.",
        "solution": "Build an offline-first client architecture using IndexedDB and Service Worker Background Sync. Draft tasks and edits queue locally and synchronize upon reconnecting.",
        "criteria": "Users can create and edit tasks with zero network connection; optimistic UI reflects changes immediately; automated sync resolves conflicts via CRDTs."
    },
    {
        "tag": "FE-FINAL-17",
        "title": "[FE-FINAL-17] Interactive Cron Scheduler & Natural Language Recurrence Builder with Visual Calendar Preview",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "UX",
            "Components"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/CronScheduler.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/CronScheduler.tsx, frontend/app/CALENDAR_FEATURE.md",
        "problem": "Writing standard 5-part cron syntax (*/15 * * * *) is error-prone for non-technical users, leading to tasks running at unintended times.",
        "solution": "Develop a visual cron expression builder with natural language presets ('Every Monday at 9:00 AM') and an interactive calendar previewing the next 10 execution dates.",
        "criteria": "Natural language input translates to valid cron syntax; calendar preview renders upcoming execution timestamps accurately; human error eliminated."
    },
    {
        "tag": "FE-FINAL-18",
        "title": "[FE-FINAL-18] Token Allowance Risk Auditor with Batch Revoke & High-Risk Unlimited Approval Warnings",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Security",
            "Tokens"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/admin/audit/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/admin/audit/page.tsx, frontend/src/lib/auditLedger.ts",
        "problem": "Users often leave unlimited token allowances approved to third-party DeFi contracts, creating severe vulnerability if those contracts suffer exploits.",
        "solution": "Build a dedicated Token Allowance Auditor. Scan user account trustlines and contract allowances, highlight risky unlimited approvals, and provide a 1-click batch revoke tool.",
        "criteria": "All active token allowances cataloged with risk badges; 1-click batch transaction revokes dangerous permissions; security posture score displayed."
    },
    {
        "tag": "FE-FINAL-19",
        "title": "[FE-FINAL-19] Real-Time Mempool Transaction Visualizer & MEV Sandwich Attack Diagnostic Monitor",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "MEV",
            "Data-Viz"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/app/__tests__/MempoolVisualizer.test.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/app/__tests__/MempoolVisualizer.test.tsx, frontend/src/components/MempoolInspector.tsx",
        "problem": "Users have zero visibility into whether their automated DEX swaps are being sandwiched or front-run by predatory MEV bots in the transaction queue.",
        "solution": "Develop a real-time 3D/2D Mempool Visualizer using Three.js / Canvas. Visualize incoming transactions, highlight competing gas fees, and flag sandwiching patterns.",
        "criteria": "Live mempool stream renders transactions with sub-second latency; MEV attack warnings alert creators to adjust slippage; interactive block inspection."
    },
    {
        "tag": "FE-FINAL-20",
        "title": "[FE-FINAL-20] Comprehensive WCAG 2.1 AAA Accessibility Audit, High-Contrast Themes, and Screen Reader Optimization",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Accessibility",
            "Design"
        ],
        "subtasks": "[Easy: Audit existing frontend/components/accessibility/Accessibility.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/components/accessibility/Accessibility.tsx, frontend/app/theme/__tests__/themeContrast.test.ts",
        "problem": "Accessibility barriers prevent visually impaired or motor-disabled users from navigating task management interfaces and executing transactions.",
        "solution": "Conduct a comprehensive WCAG 2.1 AAA accessibility refactor. Enforce 7:1 color contrast ratios, full keyboard tab index traversal, and complete aria-live regions.",
        "criteria": "100% score on automated Lighthouse and axe-core accessibility audits; full screen reader (NVDA/VoiceOver) compatibility; high-contrast toggle supported."
    },
    {
        "tag": "FE-FINAL-21",
        "title": "[FE-FINAL-21] Dark/Light/OLED Theme System with Zero Flash of Unstyled Content (FOUC) and Color Contrast Validation",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "UI/UX",
            "TailwindCSS"
        ],
        "subtasks": "[Easy: Audit existing frontend/tailwind.config.js implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/tailwind.config.js, frontend/app/layout.tsx",
        "problem": "Theme switching often causes an annoying white flash of unstyled content (FOUC) during Next.js client hydration on dark mode browsers.",
        "solution": "Implement a seamless theme engine using next-themes with inline script blocking. Add a specialized pure-black OLED mode for mobile battery conservation.",
        "criteria": "Zero FOUC on page load across all themes; OLED mode provides true #000000 blacks; color tokens validate against WCAG AAA contrast guidelines."
    },
    {
        "tag": "FE-FINAL-22",
        "title": "[FE-FINAL-22] Web3 Phishing Defense & Malicious Target Contract Simulation Warnings",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Security",
            "Phishing"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/security/phishingDefense.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/security/phishingDefense.ts, frontend/app/utils/contractSanitizer.ts",
        "problem": "Users can be tricked by malicious actors into scheduling automations targeting drainer contracts that steal account lumens upon invocation.",
        "solution": "Integrate an automated security pre-flight scanner. Cross-reference target contract addresses against known phishing databases and simulate execution traces.",
        "criteria": "Suspicious or unverified contracts display prominent danger warnings; simulation warns if contract attempts unexpected balance transfers; user funds protected."
    },
    {
        "tag": "FE-FINAL-23",
        "title": "[FE-FINAL-23] Collaborative Task Template Marketplace with Community Rating, Forking, and 1-Click Deployment",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Marketplace",
            "Templates"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/marketplace/templates/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/marketplace/templates/page.tsx, frontend/src/lib/templates.ts",
        "problem": "Developers must write complex configuration parameters from scratch for common automation patterns (DCA, liquidity rebalancing, trailing stops).",
        "solution": "Create a decentralized Task Template Marketplace. Users can publish, discover, rate, fork, and 1-click deploy verified automation blueprints.",
        "criteria": "Marketplace features 20+ verified production templates; 1-click deployment auto-fills parameters; community upvoting and reputation verification."
    },
    {
        "tag": "FE-FINAL-24",
        "title": "[FE-FINAL-24] Interactive Yield Farming & Liquidity Compounding Simulator with APY Projections",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "DeFi",
            "Calculators"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/yield-calculator/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/yield-calculator/page.tsx, frontend/src/components/YieldCalculator.tsx",
        "problem": "DeFi users cannot easily forecast the net compound interest of automating daily or weekly reinvestments versus gas expenditure costs.",
        "solution": "Build an interactive compound yield simulator. Calculate projected APY based on harvest frequency, gas costs, and principal size with interactive Recharts graphs.",
        "criteria": "Accurate compounding mathematical model factoring in gas drag; visual sliders compare daily vs weekly vs monthly returns; 1-click automated task setup."
    },
    {
        "tag": "FE-FINAL-25",
        "title": "[FE-FINAL-25] Client-Side End-to-End Encryption Key Manager for Sensitive Task Payloads and Webhooks",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Encryption",
            "Security"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/encryption/EncryptionKeyManager.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/encryption/EncryptionKeyManager.ts, frontend/src/hooks/useEncryptionKeyManager.ts",
        "problem": "Submitting private task parameters or webhook secrets in plaintext allows malicious relayers or database operators to inspect sensitive user instructions.",
        "solution": "Implement client-side Web Crypto API AES-GCM encryption. Encrypt task arguments and webhook endpoints with creator-derived keys before transmitting to backend or contract.",
        "criteria": "All payload data encrypted prior to network transmission; private keys remain strictly client-side; zero plaintext exposure in indexer database."
    },
    {
        "tag": "FE-FINAL-26",
        "title": "[FE-FINAL-26] Global Command Palette (Cmd+K / Ctrl+K) with Fuzzy Search & Deep Keyboard Shortcuts",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "UX",
            "Productivity"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/command-palette/fuzzy.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/command-palette/fuzzy.ts, frontend/components/CommandPalette.tsx",
        "problem": "Power users navigating complex multi-page enterprise dashboards lose time clicking through hierarchical menus to find specific tasks or settings.",
        "solution": "Deploy a global keyboard-first Command Palette (Cmd+K). Support fuzzy searching across tasks, keepers, documentation, templates, and quick actions.",
        "criteria": "Sub-millisecond fuzzy search across 10,000 items; intuitive keyboard navigation (arrows, Enter, Esc); power user shortcuts accelerate workflows."
    },
    {
        "tag": "FE-FINAL-27",
        "title": "[FE-FINAL-27] Cross-Chain Automation Bridge Interface for Initiating EVM-to-Soroban Triggered Workflows",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Cross-Chain",
            "Web3"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/cross-chain/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/cross-chain/page.tsx, frontend/src/components/CrossChainBridgeModal.tsx",
        "problem": "Users managing multi-chain liquidity have no unified interface to configure an automation that reacts to an Ethereum or Polygon event and executes on Soroban.",
        "solution": "Build a dedicated Cross-Chain Automation bridge interface. Connect both MetaMask and Freighter simultaneously to configure verified cross-chain trigger conditions.",
        "criteria": "Dual-wallet connection state managed seamlessly; cross-chain Merkle proof status tracked live; user guided through multi-chain setup in 3 simple steps."
    },
    {
        "tag": "FE-FINAL-28",
        "title": "[FE-FINAL-28] Real-Time Microsecond Execution Trace Inspector with Step-by-Step StepResult Diagnostics",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Debugging",
            "Observability"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/tracing/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/tracing/page.tsx, frontend/src/components/ExecutionTraceTimeline.tsx",
        "problem": "When an execution reverts, users need to inspect exactly which step failed (Auth, Interval, Dependency, Resolver, TargetCall) without reading raw XDR.",
        "solution": "Develop a visual Execution Trace Inspector. Render the chronological sequence of ExecutionStepRecords with microsecond timestamps, status badges, and decoded return data.",
        "criteria": "Decodes raw contract event logs into human-readable steps; highlights exact point of failure with actionable remediation advice; 1-click copy for support."
    },
    {
        "tag": "FE-FINAL-29",
        "title": "[FE-FINAL-29] Dynamic Form Auto-Validation Engine with Zod Schemas & Live Soroban Contract ABI Inspection",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Forms",
            "Validation"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/utils/formValidation/useFormValidation.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/utils/formValidation/useFormValidation.ts, frontend/src/lib/abi-form.ts",
        "problem": "Entering invalid method arguments when creating a contract automation causes on-chain transactions to fail during execution, wasting creator gas.",
        "solution": "Build an automated form generator that fetches contract WASM ABI via backend-abi-registry, parses parameter types (Symbol, Address, u64, Vec), and generates real-time Zod validations.",
        "criteria": "Form auto-generates input fields matching contract function signatures; live validation prevents type mismatch errors; supports complex structs and arrays."
    },
    {
        "tag": "FE-FINAL-30",
        "title": "[FE-FINAL-30] Automated Transaction Pre-Flight Simulation & Detailed Gas/Resource Breakdown Card",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Simulation",
            "Gas"
        ],
        "subtasks": "[Easy: Audit existing frontend/hooks/useTransactionSimulation.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/hooks/useTransactionSimulation.ts, frontend/src/components/SimulationCard.tsx",
        "problem": "Users are hesitant to submit complex automation configurations without knowing the exact initial gas deposit, CPU instructions, and storage fee requirements.",
        "solution": "Implement automatic pre-flight transaction simulation using Soroban RPC simulateTransaction. Display a resource breakdown card before wallet confirmation.",
        "criteria": "Simulation predicts exact CPU instructions, RAM footprint, and minimum gas requirement; warns user if wallet balance is insufficient; prevents failed transactions."
    },
    {
        "tag": "FE-FINAL-31",
        "title": "[FE-FINAL-31] Staking Vault Management Interface with Dynamic APR, Lockup Multipliers, and Reward Claiming",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Staking",
            "DeFi"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/tokenomics/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/tokenomics/page.tsx, frontend/src/components/RewardClaimModal.tsx",
        "problem": "Token holders wishing to stake SoroTask governance tokens and earn execution protocol fee shares lack an intuitive portal to manage deposits and lockups.",
        "solution": "Construct a comprehensive Staking Vault interface. Visualize current staking APR, calculate lockup duration multipliers (30, 90, 365 days), and claim rewards in 1 click.",
        "criteria": "Real-time APR calculations updated from smart contract state; interactive lockup slider; 1-click compound rewards; unstaking timelock tracker."
    },
    {
        "tag": "FE-FINAL-32",
        "title": "[FE-FINAL-32] Web3 Social Profile Linking (Farcaster, Lens, GitHub) for Verified Protocol Keepers",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Identity",
            "Social"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/auth/IdentityManager.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/auth/IdentityManager.ts, frontend/app/keepers/page.tsx",
        "problem": "Keepers operate as anonymous addresses, making it difficult for institutional clients to establish trust and assign sensitive execution tasks.",
        "solution": "Integrate Web3 social identity resolution (Farcaster, Lens, ENS/Stellar WebAuth, GitHub). Keepers can link verified identities to their on-chain address.",
        "criteria": "Verified social badges displayed on keeper leaderboard; cryptographic signature proves identity ownership; builds trust in decentralized network."
    },
    {
        "tag": "FE-FINAL-33",
        "title": "[FE-FINAL-33] Automated Sentry Client/Server Error Scrubber Redacting Private Keys & Seed Phrases",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Security",
            "Sentry"
        ],
        "subtasks": "[Easy: Audit existing frontend/sentry.client.config.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/sentry.client.config.ts, frontend/src/lib/observability/scrubber.ts",
        "problem": "Unhandled exceptions during wallet connection or transaction signing risk leaking sensitive private keys, seed phrases, or authorization tokens to Sentry logs.",
        "solution": "Implement strict client-side PII and key scrubbing in Sentry beforeSend hooks. Automatically redact 56-character Stellar secret keys (S...) and mnemonic seed words.",
        "criteria": "Zero private keys or seed phrases transmitted to Sentry; production telemetry remains clean and compliant; automated error alerts trigger reliably."
    },
    {
        "tag": "FE-FINAL-34",
        "title": "[FE-FINAL-34] Rich-Text Task Description Editor with Markdown, Code Highlighting, and LaTeX Math Formulas",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Editor",
            "UI"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/RichTextEditor.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/RichTextEditor.tsx, frontend/src/components/TaskWorkspace.tsx",
        "problem": "Plain text description fields cannot document complex mathematical formulas, algorithmic trading strategies, or code snippets needed for collaborative tasks.",
        "solution": "Integrate a rich-text Tiptap editor with Markdown shortcuts, syntax-highlighted code blocks, and KaTeX LaTeX math equation rendering.",
        "criteria": "Rich-text editor renders clean markdown and math formulas; sanitized with DOMPurify against XSS attacks; exports clean JSON to task metadata."
    },
    {
        "tag": "FE-FINAL-35",
        "title": "[FE-FINAL-35] Real-Time Multi-Currency Valuation Switcher (XLM, USDC, EURC, BTC, ETH) via Live Stellar DEX Oracles",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Currency",
            "i18n"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/tokenAmounts.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/tokenAmounts.ts, frontend/app/components/CurrencySwitcher.tsx",
        "problem": "Displaying escrow and bounty values solely in raw stroops or lumens confuses international enterprise users operating in USD or EUR denominations.",
        "solution": "Build a global currency conversion switcher. Fetch live Stellar DEX and oracle rates to display all gas, fee, and escrow values in XLM, USDC, EURC, BTC, or ETH.",
        "criteria": "1-click currency switching applies across entire dashboard; live prices cache in SWR with 30s TTL; formatters respect regional currency conventions."
    },
    {
        "tag": "FE-FINAL-36",
        "title": "[FE-FINAL-36] Decentralized Notification Center with Web Push, Email, Discord, and Telegram Integration",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Notifications",
            "PWA"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/notification-secrets.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/notification-secrets.ts, frontend/components/NotificationCenter.tsx",
        "problem": "Users closing their browser tabs miss urgent notifications when task escrows run low or when critical liquidations fail.",
        "solution": "Develop a multi-channel Notification Center. Support browser Web Push (Service Worker), Telegram bot alerts, Discord webhooks, and transactional emails.",
        "criteria": "Web Push alerts deliver even when browser is closed; Telegram/Discord webhooks authenticate securely; granular preference toggles per event type."
    },
    {
        "tag": "FE-FINAL-37",
        "title": "[FE-FINAL-37] Audit Trail & Governance Proposal Voting Interface with Real-Time Vote Tallies and Quorum Bars",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Governance",
            "Voting"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/components/AuditLogImmutableView.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/components/AuditLogImmutableView.tsx, frontend/app/governance/page.tsx",
        "problem": "DAO members need an intuitive, transparent interface to inspect parameter change proposals, cast quadratic votes, and monitor quorum progress.",
        "solution": "Build a decentralized Governance Portal. Display active proposals, calculate quadratic voting weight from wallet stake, and render live quorum progress bars.",
        "criteria": "Real-time vote counting powered by indexer GraphQL; quadratic voting cost calculator; 1-click vote signing with Freighter wallet."
    },
    {
        "tag": "FE-FINAL-38",
        "title": "[FE-FINAL-38] Split-Pane IDE & Smart Contract ABI Testing Sandbox with In-Browser Invocation",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Developer-Tools",
            "IDE"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/sandbox/page.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/sandbox/page.tsx, frontend/SPLIT_PANE_IMPLEMENTATION.md",
        "problem": "Developers need an integrated sandbox to test condition resolvers and inspect contract responses before spending real mainnet lumens on automation tasks.",
        "solution": "Construct a split-pane developer sandbox with Monaco code editor, interactive parameter inputs, and simulated in-browser contract invocation.",
        "criteria": "Split-pane layout with smooth drag resizing; simulated execution returns live logs and return values; 1-click export to production task creation."
    },
    {
        "tag": "FE-FINAL-39",
        "title": "[FE-FINAL-39] Micro-Frontend Plugin Architecture Allowing 3rd-Party Custom Extension Panels via Sandboxed Iframes",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Plugins",
            "Architecture"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/plugins/pluginRuntime.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/plugins/pluginRuntime.ts, frontend/src/lib/plugins/registry.ts",
        "problem": "Third-party DeFi protocols (e.g. Blend, Soroswap) want custom dashboard panels inside SoroTask without requiring core repository pull requests.",
        "solution": "Implement a secure micro-frontend plugin runtime. Render third-party extensions in sandboxed iframes communicating via postMessage with strict origin whitelisting.",
        "criteria": "Content-Security-Policy restricts plugin iframe permissions; postMessage API typed and validated; verified plugins installable from marketplace."
    },
    {
        "tag": "FE-FINAL-40",
        "title": "[FE-FINAL-40] Mobile Native PWA Optimization with Offline Service Worker, Install Prompts, and Touch Gestures",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "PWA",
            "Mobile"
        ],
        "subtasks": "[Easy: Audit existing frontend/public/manifest.json implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/public/manifest.json, frontend/src/sw.js",
        "problem": "Mobile web users experience browser chrome clutter and lack native push notifications or haptic feedback when managing tasks on phones.",
        "solution": "Optimize SoroTask as an installable Progressive Web App (PWA). Configure standalone display, custom splash screens, touch gestures, and home screen install banners.",
        "criteria": "Lighthouse PWA audit score 100%; smooth 60 FPS mobile touch interactions; installable seamlessly on iOS Safari and Android Chrome."
    },
    {
        "tag": "FE-FINAL-41",
        "title": "[FE-FINAL-41] Dynamic Asset Portfolio Allocation Chart with Interactive Donut Visualizations via Recharts",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Data-Viz",
            "Recharts"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/PortfolioAllocationChart.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/PortfolioAllocationChart.tsx, frontend/app/dashboard/page.tsx",
        "problem": "Users managing diverse escrow portfolios across dozens of tokens cannot quickly assess their capital distribution or risk exposure.",
        "solution": "Build an interactive Portfolio Allocation donut chart using Recharts. Display percentage breakdowns by token, active versus idle capital, and historical balance trends.",
        "criteria": "Smooth SVG animation transitions; interactive hover tooltips with USD valuations; accessible color palette for color-blind users."
    },
    {
        "tag": "FE-FINAL-42",
        "title": "[FE-FINAL-42] Comprehensive E2E Playwright Suite Covering All User Journeys on Desktop and Mobile Browsers",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "E2E",
            "Testing"
        ],
        "subtasks": "[Easy: Audit existing frontend/tests/e2e/user-journeys-comprehensive.spec.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/tests/e2e/user-journeys-comprehensive.spec.ts, frontend/playwright.config.ts",
        "problem": "Releasing updates without full end-to-end regression testing risks shipping broken wallet connection flows or UI crashes to production.",
        "solution": "Expand Playwright E2E suite to cover 10 comprehensive user journeys across Desktop Chrome, Firefox, WebKit, Mobile Chrome, and Mobile Safari.",
        "criteria": "All 60 E2E test permutations pass in CI in < 3 minutes; automated video recording and visual diffing on failure; zero flaky tests."
    },
    {
        "tag": "FE-FINAL-43",
        "title": "[FE-FINAL-43] Zero-Data-Leak Privacy Guard Masking Sensitive Financial Metrics on Public Screen Shares",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Privacy",
            "Security"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/PrivacyMaskToggle.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/PrivacyMaskToggle.tsx, frontend/app/dashboard/page.tsx",
        "problem": "Traders and institutional operators live-streaming or sharing screens frequently leak private account balances, contract addresses, and execution profits.",
        "solution": "Implement a global Privacy Mask mode (quick toggle via Shift+P). Instantly blur or mask all token balances, addresses, and transaction amounts across all pages.",
        "criteria": "Global keyboard shortcut (Shift+P) toggles privacy mask in < 16ms; persistent preference saved in localStorage; protects user confidentiality during demos."
    },
    {
        "tag": "FE-FINAL-44",
        "title": "[FE-FINAL-44] Real-Time Collaborative Document Workspace for Multi-Sig Teams using Yjs and WebSockets",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "CRDT",
            "Collaboration"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/collaborative/crdtDocumentManager.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/collaborative/crdtDocumentManager.ts, frontend/src/components/CollaborativeWorkspace.tsx",
        "problem": "Multi-sig team members editing complex automation parameters simultaneously overwrite each other's changes without real-time synchronization.",
        "solution": "Build a collaborative workspace powered by Yjs Conflict-Free Replicated Data Types (CRDTs) over WebSockets. Render live multi-user cursor presences and shared drafting.",
        "criteria": "Zero edit collision or data loss during concurrent multi-user editing; live user presence avatars; instant peer state sync."
    },
    {
        "tag": "FE-FINAL-45",
        "title": "[FE-FINAL-45] Voice-Activated Natural Language Task Creation Assistant with Web Speech API",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "AI",
            "Accessibility"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/components/VoiceAssistant.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/components/VoiceAssistant.tsx, frontend/app/tasks/create/page.tsx",
        "problem": "Typing complex parameters into multi-field forms on mobile devices is tedious and inaccessible for users with physical impairments.",
        "solution": "Integrate a voice-activated task creation assistant using the Web Speech API. Transcribe speech, extract structured task parameters with client-side NLP, and auto-populate forms.",
        "criteria": "Voice commands auto-populate contract address, method, and interval; confirmation modal ensures user review before signing; accessible for hands-free operation."
    },
    {
        "tag": "FE-FINAL-46",
        "title": "[FE-FINAL-46] Client-Side Network Drop Recovery & Optimistic State Reconciliation with Rollback Banners",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Resilience",
            "UX"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/sync/networkMonitor.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/sync/networkMonitor.ts, frontend/components/NetworkStatusBanner.tsx",
        "problem": "Sudden internet disconnects while submitting transactions leave users in limbo without knowing whether their transaction went through or failed.",
        "solution": "Build an intelligent network resilience engine. Monitor online/offline events, queue pending mutations, ping RPC health, and display clear rollback banners on failure.",
        "criteria": "Clean visual indicator on network loss; automatic retry when connection restores; zero corrupted UI state on failed transactions."
    },
    {
        "tag": "FE-FINAL-47",
        "title": "[FE-FINAL-47] Core Web Vitals Optimization Guaranteeing LCP < 1.2s, INP < 50ms, and CLS < 0.01",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Performance",
            "Web-Vitals"
        ],
        "subtasks": "[Easy: Audit existing frontend/src/lib/frontend-performance.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/src/lib/frontend-performance.ts, frontend/next.config.ts",
        "problem": "Slow initial page loads and layout shifts hurt conversion rates, search engine rankings, and mobile user retention.",
        "solution": "Optimize Next.js assets: configure Next/Image priority loading, code-split heavy charting and editor libraries, inline critical CSS, and preconnect to Stellar RPCs.",
        "criteria": "Lighthouse Performance score > 98; Largest Contentful Paint (LCP) < 1.2s; Interaction to Next Paint (INP) < 50ms; Cumulative Layout Shift (CLS) = 0."
    },
    {
        "tag": "FE-FINAL-48",
        "title": "[FE-FINAL-48] Storybook Component Design System Documentation & Visual Regression Testing via Chromatic",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Storybook",
            "Design-System"
        ],
        "subtasks": "[Easy: Audit existing frontend/.storybook/main.ts implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/.storybook/main.ts, frontend/src/components/design-system/",
        "problem": "Inconsistent component styles, broken hover states, and accessibility regressions slip into releases without an isolated UI component design system.",
        "solution": "Construct comprehensive Storybook 8 documentation for all UI design tokens, buttons, modals, cards, and tables. Automate visual regression testing in CI via Chromatic.",
        "criteria": "100% of core components documented in Storybook; visual regression tests catch unintended CSS changes on PRs; design token documentation published."
    },
    {
        "tag": "FE-FINAL-49",
        "title": "[FE-FINAL-49] Dynamic OG Image Generation & Social Meta Tag Generation for Public Task Sharing",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "SEO",
            "OpenGraph"
        ],
        "subtasks": "[Easy: Audit existing frontend/app/api/og/route.tsx implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/app/api/og/route.tsx, frontend/app/tasks/[id]/page.tsx",
        "problem": "Sharing task or template links on Twitter/X, Discord, or Telegram renders generic fallback previews instead of informative rich preview cards.",
        "solution": "Implement dynamic edge OpenGraph image generation with @vercel/og. Render live task status, execution count, target contract address, and SoroTask branding.",
        "criteria": "Rich preview cards generate dynamically in < 200ms; social links display live task metrics; boosts protocol viral visibility on social media."
    },
    {
        "tag": "FE-FINAL-50",
        "title": "[FE-FINAL-50] Production Global Edge Deployment Pipeline on Vercel / Cloudflare with Automated Canary Smoke Tests",
        "category": "Frontend",
        "eta": "2-3 Days (Sprint: Frontend Production Hardening)",
        "labels": [
            "frontend",
            "advanced",
            "production-readiness",
            "Deployment",
            "CI/CD"
        ],
        "subtasks": "[Easy: Audit existing frontend/vercel.json implementation] + [Medium: Build robust production interface logic] + [Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations]",
        "target_files": "frontend/vercel.json, .github/workflows/deploy.yml",
        "problem": "Deploying frontend updates without automated canary smoke testing risks serving broken JavaScript bundles to live mainnet users.",
        "solution": "Configure a production edge deployment pipeline. Automate preview deployments on pull requests, execute post-deployment Playwright smoke tests, and enable instant rollbacks.",
        "criteria": "Global edge deployment with sub-50ms TTFB worldwide; automated smoke tests verify wallet connection post-deploy; instant 1-click rollback operational."
    }
]

def main():
    print(f"Total final production deployment issues prepared: {len(ISSUES)}")
    sc_count = len([i for i in ISSUES if i["category"] == "Smart Contract"])
    be_count = len([i for i in ISSUES if i["category"] == "Backend"])
    fe_count = len([i for i in ISSUES if i["category"] == "Frontend"])
    print(f"- Smart Contract: {sc_count}")
    print(f"- Backend / Keeper / Indexer: {be_count}")
    print(f"- Frontend / Web3 UX: {fe_count}")

    if DRY_RUN:
        print("\n[DRY RUN MODE] All 150 final production issues validated. Run without --dry-run to publish to GitHub.")
        return

    print("\nQuerying existing issues on GitHub repository:", REPO)
    try:
        existing_output = subprocess.check_output(
            ["gh", "issue", "list", "--limit", "500", "--json", "title"],
            text=True
        )
        existing_data = json.loads(existing_output)
        existing_tags = set()
        for item in existing_data:
            title = item.get("title", "")
            m = re.search(r"\[(SC|BE|FE)-FINAL-\d+\]", title)
            if m:
                existing_tags.add(m.group(0).strip("[]"))
        print(f"Found {len(existing_tags)} already created FINAL issues.")
    except Exception as e:
        print(f"Warning: Could not fetch existing issues: {e}")
        existing_tags = set()

    print("Querying existing labels on GitHub repository:", REPO)
    try:
        label_output = subprocess.check_output(
            ["gh", "label", "list", "--limit", "1000", "--json", "name"],
            text=True
        )
        existing_labels = set(item["name"] for item in json.loads(label_output))
    except Exception as e:
        print(f"Warning: Could not fetch existing labels: {e}")
        existing_labels = set()

    all_needed_labels = set(l for i in ISSUES for l in i.get("labels", []))
    missing_labels = sorted(list(all_needed_labels - existing_labels))
    if missing_labels:
        print(f"Creating {len(missing_labels)} missing labels on GitHub...")
        for lbl in missing_labels:
            try:
                subprocess.run(
                    ["gh", "label", "create", lbl, "--color", "D93F0B", "--description", "SoroTask Production Label"],
                    capture_output=True,
                    text=True,
                    check=True
                )
                existing_labels.add(lbl)
                print(f"  ✓ Created label: {lbl}")
            except subprocess.CalledProcessError:
                pass

    print("\nPushing remaining final production issues to GitHub repository:", REPO)
    created_count = 0
    skipped_count = 0
    failed_count = 0

    for idx, issue in enumerate(ISSUES, 1):
        tag = issue["tag"]
        if tag in existing_tags:
            print(f"[{idx}/{len(ISSUES)}] Skipping {tag} (Already created on GitHub)")
            skipped_count += 1
            continue

        print(f"[{idx}/{len(ISSUES)}] Creating: {issue['title']}")

        subtasks_formatted = ""
        for st in issue["subtasks"].split(" + "):
            cleaned = st.strip().lstrip("[").rstrip("]")
            subtasks_formatted += f"- [ ] **{cleaned}**\n"

        criteria_formatted = ""
        for ac in issue["criteria"].split(";"):
            ac_clean = ac.strip()
            if ac_clean:
                criteria_formatted += f"- [ ] {ac_clean}\n"

        body = f"""### {issue['title']}

- **Category**: `{issue['category']}`
- **Estimated Time to Complete (ETA)**: `{issue['eta']}`
- **Labels**: `{', '.join(issue['labels'])}`
- **Target Files**: `{issue['target_files']}`

#### Compounded Sub-tasks
{subtasks_formatted}
#### Problem Statement
{issue['problem']}

#### Technical Architecture & Solution
{issue['solution']}

#### Acceptance Criteria
{criteria_formatted}
"""
        valid_labels = [l for l in issue.get("labels", []) if l in existing_labels]

        cmd = [
            "gh", "issue", "create",
            "--repo", REPO,
            "--title", issue["title"],
            "--body", body,
        ]
        for label in valid_labels:
            cmd.extend(["--label", label])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            print(f"   -> Created: {res.stdout.strip()}")
            created_count += 1
            time.sleep(1.2)  # Avoid secondary rate limits
        except subprocess.CalledProcessError as e:
            print(f"   -> Retrying without labels due to: {e.stderr.strip()}")
            retry_cmd = [
                "gh", "issue", "create",
                "--repo", REPO,
                "--title", issue["title"],
                "--body", body,
            ]
            try:
                retry_res = subprocess.run(retry_cmd, capture_output=True, text=True, check=True)
                print(f"   -> Created (fallback): {retry_res.stdout.strip()}")
                created_count += 1
                time.sleep(1.2)
            except Exception as err:
                print(f"   -> Failed: {err}", file=sys.stderr)
                failed_count += 1

    print(f"\nSummary: {created_count} created, {skipped_count} skipped (already existed), {failed_count} failed.")

if __name__ == "__main__":
    main()
