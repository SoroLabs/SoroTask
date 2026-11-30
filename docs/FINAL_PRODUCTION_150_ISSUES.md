# 🚀 SoroTask Final Stage Production Issues (150 Advanced Issues)

This document contains the complete specification of the **150 Final Production Issues** for SoroTask across:
- **Smart Contracts (50 Issues)**: `[SC-FINAL-01]` to `[SC-FINAL-50]`
- **Backend, Keeper, Indexer & Infra (50 Issues)**: `[BE-FINAL-01]` to `[BE-FINAL-50]`
- **Frontend, Web3 UX & Security (50 Issues)**: `[FE-FINAL-01]` to `[FE-FINAL-50]`

This represents the final stabilization, audit hardening, performance optimization, and mainnet launch stage before production go-live.

---

## Table of Contents
1. [Smart Contract Issues (SC-FINAL-01 to SC-FINAL-50)](#smart-contract-issues)
2. [Backend & Infrastructure Issues (BE-FINAL-01 to BE-FINAL-50)](#backend-and-infrastructure-issues)
3. [Frontend & Web3 UX Issues (FE-FINAL-01 to FE-FINAL-50)](#frontend-and-web3-ux-issues)

---

## Smart Contract Issues

### [SC-FINAL-01] Modular Diamond / Facet Architecture Refactor to Satisfy 128 KiB Protocol Limits

- **Tag**: `SC-FINAL-01`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Protocol Hardening)`
- **Labels**: `contract, advanced, production-readiness, Architecture, Security`
- **Target Files**: `contract/src/lib.rs, contract/src/upgrade.rs, contract/Cargo.toml`

#### Compounded Sub-tasks
- [ ] **Easy: Define Facet dispatch router and selector mapping table**
- [ ] **Medium: Extract Governance, Insurance, and ZK modules into independent facet contracts**
- [ ] **Advanced: Implement atomic fallback proxy delegating execution context across facets while strictly preserving unified contract storage and adhering to Soroban 128 KiB binary size limit**

#### Problem Statement
The monolithic contract has swollen to 16,000+ lines in lib.rs and exceeds 257 KiB when compiled, breaching the hard 128 KiB protocol limit on Stellar testnet and mainnet, preventing direct contract deployment.

#### Technical Architecture & Solution
Refactor the monolithic architecture into a modular Diamond / Facet structure. Route incoming function invocations through a lightweight proxy dispatcher to modularized facet contracts (Core, Governance, Insurance, StateChannels) sharing unified instance/persistent storage.

#### Acceptance Criteria
- [ ] Compiled core contract wasm size is strictly < 128 KiB
- [ ] facet routing executes with zero state collision
- [ ] all 282 existing contract unit tests pass.

---

### [SC-FINAL-02] Formal Verification of Escrow Invariants & Balance Conservation using Certora & K-Framework

- **Tag**: `SC-FINAL-02`
- **Category**: `Smart Contract`
- **ETA**: `5-6 Days (Sprint: Security & Audit)`
- **Labels**: `contract, advanced, production-readiness, Security, Formal-Verification`
- **Target Files**: `contract/src/gas.rs, contract/src/escrow_pool.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Formulate mathematical specifications of token conservation invariants**
- [ ] **Medium: Set up K-Framework and Certora Soroban rule sets**
- [ ] **Advanced: Formally prove that under all possible execution paths, task cancellations, and keeper reward payouts, total_held_balance == sum(escrows)**
- [ ] **sum(stakes)**
- [ ] **sum(fees)**

#### Problem Statement
Complex fee splits, staking discounts, yield strategies, and cancellation refunds create edge cases where rounding dust or reentrancy could create an insolvency state.

#### Technical Architecture & Solution
Develop formal verification specifications mathematically modeling task escrow lifecycle. Prove balance conservation invariant: sum of user escrows + keeper stakes + undistributed fees <= total token balance held by the contract under all arbitrary state transitions.

#### Acceptance Criteria
- [ ] Certora/K-framework formal verification rules complete with zero counterexamples
- [ ] mathematical proof of no under-collateralization documented
- [ ] invariant regression checks in CI.

---

### [SC-FINAL-03] Instance & Persistent Storage TTL Auto-Bump Mechanism on All Core State-Changing Entrypoints

- **Tag**: `SC-FINAL-03`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Protocol Hardening)`
- **Labels**: `contract, advanced, production-readiness, Storage, Reliability`
- **Target Files**: `contract/src/storage.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Audit all public contract entrypoints for storage accesses**
- [ ] **Medium: Define standardized TTL extension constants (MIN_THRESHOLD, EXTEND_TO)**
- [ ] **Advanced: Implement unified auto-bumping macro extending instance storage and associated persistent task records across register, deposit_gas, cancel, and execute**

#### Problem Statement
In Soroban protocol 20+, unextended instance and persistent storage entries expire and become archived. Currently extend_instance_ttl is only called in bump_task_ttl and flash_execute, risking contract state expiration under normal usage.

#### Technical Architecture & Solution
Embed automated instance and persistent TTL bumping across all core mutating entrypoints. Guarantee contract configuration (admin, token, fees) and task records are extended by at least 100,000 ledgers whenever interacted with.

#### Acceptance Criteria
- [ ] Instance TTL is automatically refreshed on every invocation
- [ ] persistent task entries stay active without manual keeper pumping
- [ ] archival test suite validates continuous state retention.

---

### [SC-FINAL-04] Timelocked Multi-Signature Contract Upgrade Governance with Emergency Veto Authority

- **Tag**: `SC-FINAL-04`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Governance & Security)`
- **Labels**: `contract, advanced, production-readiness, Governance, Security`
- **Target Files**: `contract/src/upgrade.rs, contract/src/governance.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Add upgrade proposal queue in persistent storage**
- [ ] **Medium: Enforce mandatory 48-hour timelock between upgrade proposal and execution**
- [ ] **Advanced: Multi-signature guardian quorum veto mechanism capable of halting malicious upgrade transactions before timelock expiry**

#### Problem Statement
Instant administrative upgrades introduce severe centralization and rug-pull risks, while unvetoed timelocks cannot prevent malicious proposals if an admin key is compromised.

#### Technical Architecture & Solution
Implement a 2-step timelocked upgrade system. Upgrades require initial proposal, emit an on-chain event, and enter a mandatory 48-hour timelock. A decentralized guardian council can exercise emergency veto power during this window.

#### Acceptance Criteria
- [ ] Instant upgrades strictly rejected
- [ ] 48-hour timelock enforced by ledger timestamp
- [ ] guardian multi-sig veto successfully cancels pending upgrade proposals.

---

### [SC-FINAL-05] Reentrancy Guard Hardening with Transient Storage (Protocol 22+) Integration

- **Tag**: `SC-FINAL-05`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Security Hardening)`
- **Labels**: `contract, advanced, production-readiness, Security, Optimization`
- **Target Files**: `contract/src/security.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing ReentrancyGuard implementation in security.rs**
- [ ] **Medium: Benchmark transient storage vs instance storage for mutex flags**
- [ ] **Advanced: Upgrade reentrancy guard to utilize native Soroban temporary/transient storage with zero state residue after transaction completion and cross-contract call protection**

#### Problem Statement
Instance-storage reentrancy locks consume unnecessary permanent ledger write footprints and risk leaving stale lock flags if execution panics across non-atomic sub-calls.

#### Technical Architecture & Solution
Adopt native temporary/transient storage for reentrancy mutex flags. The mutex automatically clears at ledger close, reducing gas costs and eliminating permanent storage footprint while blocking reentrancy across arbitrary call depths.

#### Acceptance Criteria
- [ ] Zero instance storage writes for reentrancy checks
- [ ] cross-contract reentrancy attacks fail with ReentrancyGuardActive error
- [ ] transient flags cleared automatically upon exit.

---

### [SC-FINAL-06] Dynamic Base Fee & Congestion Pricing via Real-Time Stellar Ledger Congestion Metrics

- **Tag**: `SC-FINAL-06`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Economics & Gas)`
- **Labels**: `contract, advanced, production-readiness, Gas, Economics`
- **Target Files**: `contract/src/gas.rs, contract/src/task.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Expose network ledger sequence and gas fee metrics**
- [ ] **Medium: Implement moving average base fee tracker**
- [ ] **Advanced: Dynamic fee multiplier scaling keeper execution rewards non-linearly during network congestion while enforcing strict user-defined max_fee caps**

#### Problem Statement
Static execution fees result in keeper unprofitability during network gas spikes and overpayment during low-traffic periods.

#### Technical Architecture & Solution
Implement dynamic on-chain congestion fee calculation. The contract computes a congestion index from recent ledger operations and scales keeper payout dynamically, bounded by creator-specified slippage caps.

#### Acceptance Criteria
- [ ] Keeper rewards scale dynamically with network surge pricing
- [ ] user maximum gas cap is never exceeded
- [ ] task execution resumes smoothly post-congestion.

---

### [SC-FINAL-07] Constant-Time O(1) VRF Request Indexing & Lottery Fulfillment Architecture

- **Tag**: `SC-FINAL-07`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Performance & Scaling)`
- **Labels**: `contract, advanced, production-readiness, VRF, Performance`
- **Target Files**: `contract/src/vrf/mod.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Replace linear loop over global VrfRequestCounter in execute_internal**
- [ ] **Medium: Introduce TaskVrfRequest(task_id) direct index key**
- [ ] **Advanced: O(1) fulfillment state check and automated cleanup of expired VRF seeds preventing memory and gas bloat**

#### Problem Statement
Currently, execute_internal iterates over every historic VRF request (1..=request_counter) in a linear O(N) loop. Under high request volumes, this exhausts Soroban CPU/IO gas budget and halts all VRF-dependent task executions.

#### Technical Architecture & Solution
Replace the unbounded loop with an O(1) direct mapping: DataKey::TaskVrfRequest(task_id). Fetch VRF response in a single persistent storage read.

#### Acceptance Criteria
- [ ] Storage lookup for VRF status is strictly O(1)
- [ ] gas consumption remains constant regardless of total cumulative VRF requests
- [ ] benchmarks verify zero degradation at 100,000 requests.

---

### [SC-FINAL-08] Per-Task Scoped Oracle Freshness & Volatility Circuit Breaker Isolation

- **Tag**: `SC-FINAL-08`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Security & Reliability)`
- **Labels**: `contract, advanced, production-readiness, Oracle, Architecture`
- **Target Files**: `contract/src/oracle.rs, contract/src/circuit_breaker.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Decouple global oracle loop from general execute_internal path**
- [ ] **Medium: Add oracle_feed_id requirement to task configuration**
- [ ] **Advanced: Isolated circuit breaker halting only tasks explicitly relying on a compromised or stale feed without affecting unrelated timer/yield automations**

#### Problem Statement
Currently, if any single oracle feed in contract storage becomes stale, execute_internal panics globally, halting all tasks across the platform even if they have no dependency on that price feed.

#### Technical Architecture & Solution
Scope oracle validation strictly to tasks that define oracle condition parameters. Isolate circuit breakers so that an anomalous or stale ETH/USD feed only suspends ETH/USD liquidation tasks, leaving other automations unaffected.

#### Acceptance Criteria
- [ ] Stale oracle feed only halts dependent tasks
- [ ] non-oracle tasks execute normally during feed outages
- [ ] isolation verified under simulated feed degradation.

---

### [SC-FINAL-09] Role-Based Access Control (RBAC) Explicit Caller Authentication & Signature Verification

- **Tag**: `SC-FINAL-09`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Security Hardening)`
- **Labels**: `contract, advanced, production-readiness, Security, RBAC`
- **Target Files**: `contract/src/access/mod.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Remove bogus Address::generate(&env) mock calls from assign_role and revoke_role**
- [ ] **Medium: Accept explicit caller: Address parameter and invoke caller.require_auth()**
- [ ] **Advanced: Cryptographic permission grant validation with expiration timestamps and delegator signature verification**

#### Problem Statement
assign_role, revoke_role, and grant_permission currently invoke Address::generate(&env) to simulate caller authentication, causing all RBAC operations to fail permanently in production environments.

#### Technical Architecture & Solution
Refactor all RBAC methods to accept explicit caller: Address arguments, enforce caller.require_auth(), and verify that caller has AdminAccess permission in instance storage.

#### Acceptance Criteria
- [ ] RBAC functions require real cryptographic authentication
- [ ] unauthorized callers rejected with Error::Unauthorized
- [ ] permission expiration dates enforced.

---

### [SC-FINAL-10] Groth16 / UltraPlonk Verifier Gas Optimization via Precompiled Elliptic Curve Arithmetic

- **Tag**: `SC-FINAL-10`
- **Category**: `Smart Contract`
- **ETA**: `5-6 Days (Sprint: ZK & Cryptography)`
- **Labels**: `contract, advanced, production-readiness, ZK, Gas`
- **Target Files**: `contract/src/zk.rs, contract/src/snark-aggregator.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Optimize verification key storage packing**
- [ ] **Medium: Leverage BN254 / BLS12-381 pairing precompiles**
- [ ] **Advanced: Compact Groth16 zero-knowledge verifier executing under 2,500,000 CPU instructions enabling private task execution within normal ledger limits**

#### Problem Statement
Standard on-chain zero-knowledge pairing checks can exceed transaction CPU budgets, restricting private task verification to isolated or subsidized testnet environments.

#### Technical Architecture & Solution
Optimize the on-chain zk-SNARK verifier. Utilize compact representation for G1/G2 proof points, minimize heap allocations, and batch scalar multiplications to fit proof verification comfortably inside mainnet gas allowances.

#### Acceptance Criteria
- [ ] Groth16 proof verification consumes < 2.5M CPU instructions
- [ ] invalid proof inputs fail validation cleanly
- [ ] gas benchmarks documented for mainnet readiness.

---

### [SC-FINAL-11] MEV-Resistant Fair-Sequencing via Threshold Encrypted Task Payloads & Batch Commits

- **Tag**: `SC-FINAL-11`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: MEV & Consensus)`
- **Labels**: `contract, advanced, production-readiness, MEV, Security`
- **Target Files**: `contract/src/mempool.rs, contract/src/mev_protection.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store encrypted commitment hashes in mempool ring buffer**
- [ ] **Medium: Enforce commit-reveal ledger delay window**
- [ ] **Advanced: Threshold decryption key revelation unlocking task execution arguments only after block ordering is finalized, preventing sandwiching and front-running**

#### Problem Statement
Keepers and arbitrage bots can inspect public execution payloads in the mempool to front-run profitable liquidations, DEX rebalancings, and limit orders.

#### Technical Architecture & Solution
Implement a commit-reveal threshold encryption scheme. Users register tasks with encrypted parameters; keepers commit block ordering without knowing transaction contents; payloads decrypt atomically during execution.

#### Acceptance Criteria
- [ ] Encrypted tasks cannot be decoded prior to revelation phase
- [ ] sandwich attacks become mathematically impossible
- [ ] missed reveal penalties enforced.

---

### [SC-FINAL-12] Flash-Loan Reentrancy & Re-Entrant Liquidation Proof Guards in Multi-Asset Swaps

- **Tag**: `SC-FINAL-12`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Security & DeFi)`
- **Labels**: `contract, advanced, production-readiness, Security, DeFi`
- **Target Files**: `contract/src/security.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Add flash-loan active execution status flag**
- [ ] **Medium: Lock task escrow state during external flash-swap callback**
- [ ] **Advanced: Atomic balance differential verification ensuring flash loans are fully repaid with accrued premium before execution state resolves**

#### Problem Statement
Complex liquidation tasks utilizing flash liquidity from external DEX pools can be exploited via reentrant callbacks to drain task gas escrows or trigger double-liquidations.

#### Technical Architecture & Solution
Deploy specialized flash-loan execution wrappers. Enforce strict invariant checks ensuring contract balance delta matches or exceeds borrowed amount plus fee before completing state finalization.

#### Acceptance Criteria
- [ ] Reentrant calls during flash loan callbacks immediately revert
- [ ] under-repayment reverts entire transaction atomically
- [ ] zero loss of protocol liquidity.

---

### [SC-FINAL-13] Cross-Contract Call Error Propagation & Granular Execution Revert Decoding

- **Tag**: `SC-FINAL-13`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Core Protocol)`
- **Labels**: `contract, advanced, production-readiness, Error-Handling, Architecture`
- **Target Files**: `contract/src/events.rs, contract/src/security.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Audit catch-all Error::ReentrantCall in invoke_contract_with_guard**
- [ ] **Medium: Parse target contract custom error discriminants**
- [ ] **Advanced: Structured ExecutionStepRecord emission containing exact target revert codes (OutOfGas, CustomError, AssertionFailed) for keeper telemetry**

#### Problem Statement
Target contract invocation failures currently panic with a false Error::ReentrantCall regardless of whether the actual cause was an assertion failure, out-of-gas, or invalid arguments, blinding off-chain diagnostic engines.

#### Technical Architecture & Solution
Refactor security::invoke_contract_with_guard to capture and bubble up real Soroban error codes. Distinguish between actual reentrancy violations, target contract logic reverts, and parameter mismatches.

#### Acceptance Criteria
- [ ] Real error codes preserved in execution traces
- [ ] ReentrantCall only returned on true reentrancy violations
- [ ] indexer successfully captures detailed failure reasons.

---

### [SC-FINAL-14] Optimistic State Channel Challenge Window & Interactive Merkle Tree Bisection Refactor

- **Tag**: `SC-FINAL-14`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Layer 2 & Scaling)`
- **Labels**: `contract, advanced, production-readiness, State-Channels, Layer2`
- **Target Files**: `contract/src/merkle_state_channel.rs, contract/src/state_channel.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define Merkle state channel challenge parameters**
- [ ] **Medium: Implement challenge timelock countdown logic**
- [ ] **Advanced: Logarithmic round bisection contract validating off-chain state transition roots and slashing dishonest channel participants**

#### Problem Statement
Off-chain micro-task execution channels require an infallible dispute resolution protocol to prevent malicious keepers from committing invalid state roots on-chain.

#### Technical Architecture & Solution
Build an interactive verification game. If a committed state root is contested, the contract coordinates a logarithmic bisection dispute to isolate the single contentious instruction and executes it on-chain.

#### Acceptance Criteria
- [ ] Bisection converges within ceil(log2(N)) rounds
- [ ] honest challenger receives slashed bond of dishonest submitter
- [ ] final state settles correctly on L1.

---

### [SC-FINAL-15] Sybil-Resistant Keeper Slashing Engine with Proof-of-Misbehavior Penalties

- **Tag**: `SC-FINAL-15`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Staking & Security)`
- **Labels**: `contract, advanced, production-readiness, Slashing, Staking`
- **Target Files**: `contract/src/governance.rs, contract/src/escrow_pool.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Track keeper active bonded stakes**
- [ ] **Medium: Implement automated missed execution penalty calculation**
- [ ] **Advanced: Cryptographic double-execution proof verification triggering instant 50% stake slashing and burning with remaining 50% paid as bounty to whistleblower**

#### Problem Statement
Unbonded or unpenalized keepers can front-run honest keepers, hoard task assignments, or fail to execute tasks during market volatility without economic consequence.

#### Technical Architecture & Solution
Enforce minimum bonded stake for keeper registration. Implement an objective slashing mechanism where cryptographically provable misbehavior (double-signing, skipped priority windows) slashes bonded funds.

#### Acceptance Criteria
- [ ] Misbehaving keepers slashed deterministically
- [ ] slashed tokens distributed to insurance vault and whistleblower
- [ ] bonded balance constraints strictly enforced.

---

### [SC-FINAL-16] Automated Gas Refund Calculation with Sub-Satoshi Dust Prevention & Underflow Checks

- **Tag**: `SC-FINAL-16`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Math & Gas)`
- **Labels**: `contract, advanced, production-readiness, Math, Gas`
- **Target Files**: `contract/src/math.rs, contract/src/gas_refund.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Audit gas refund calculation formulas in gas_refund.rs**
- [ ] **Medium: Implement zero-dust fee splitting helper using div_ceil and div_floor**
- [ ] **Advanced: Math invariant verification guaranteeing exact balance conservation across millions of fractional reward splits**

#### Problem Statement
Integer division truncation in fee splitting and escrow refunds can accumulate unaccounted dust balances over millions of executions, slowly drifting contract solvency.

#### Technical Architecture & Solution
Implement a zero-dust math library for fee splitting. Ensure protocol fee + keeper reward + refunded balance precisely equals total consumed gas escrow down to the single stroop.

#### Acceptance Criteria
- [ ] Zero dust tokens lost across 1,000,000 simulated refund splits
- [ ] underflow and overflow mathematically impossible
- [ ] proptest invariant suites pass.

---

### [SC-FINAL-17] SEP-41 Dynamic Multi-Token Escrow Liquidation & Slippage-Bounded DEX Routing

- **Tag**: `SC-FINAL-17`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: DeFi Integration)`
- **Labels**: `contract, advanced, production-readiness, DeFi, Tokens`
- **Target Files**: `contract/src/dex_router.rs, contract/src/gas.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Add token whitelist registry in persistent storage**
- [ ] **Medium: Interface with Phoenix and Soroswap DEX router contracts**
- [ ] **Advanced: Multi-hop atomic token swap converting non-XLM fees to native gas with strict minimum output assertions and fallback unwinds**

#### Problem Statement
Creators who fund tasks with USDC or other assets face task halts if the contract cannot dynamically swap collateral to native XLM required for underlying Soroban ledger fees.

#### Technical Architecture & Solution
Integrate an on-chain DEX router module. When a task requires XLM replenishment, the contract routes approved SEP-41 tokens through decentralized liquidity pools with slippage checks.

#### Acceptance Criteria
- [ ] Approved SEP-41 tokens successfully converted to XLM during execution
- [ ] slippage breaches revert cleanly without loss of principal
- [ ] router failures degrade gracefully.

---

### [SC-FINAL-18] Native Soroban Event Schema Standardization & Versioned Canonical Topics

- **Tag**: `SC-FINAL-18`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Observability)`
- **Labels**: `contract, advanced, production-readiness, Events, Indexer`
- **Target Files**: `contract/src/events.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Catalog all event symbols in events.rs**
- [ ] **Medium: Standardize event topic structure to (Symbol('SoroTask'), Symbol(EventName), Symbol('v1'), id)**
- [ ] **Advanced: Comprehensive event payload packing optimizing indexer parsing and emitting complete state deltas**

#### Problem Statement
Non-standardized or unversioned event topics cause indexer deserialization errors whenever contract schemas are updated, corrupting historical analytics.

#### Technical Architecture & Solution
Standardize all emitted contract events to follow a strict 4-tuple topic format with explicit versioning (v1, v2) and structured data payloads.

#### Acceptance Criteria
- [ ] Every event conforms to the canonical topic schema
- [ ] indexer parses 100% of emitted events without fallback heuristics
- [ ] event schema documentation published.

---

### [SC-FINAL-19] Decentralized Autonomous Keeper Registry with Bonded Staking & Delegation Multipliers

- **Tag**: `SC-FINAL-19`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Staking & Governance)`
- **Labels**: `contract, advanced, production-readiness, Keepers, Staking`
- **Target Files**: `contract/src/governance.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Add keeper registration struct and minimum bond threshold**
- [ ] **Medium: Track community stake delegation to top-performing keepers**
- [ ] **Advanced: Time-weighted average stake (TWAS) multiplier increasing execution priority for long-term staked keeper nodes**

#### Problem Statement
Without bonded stakes, malicious or under-resourced nodes can flood the keeper pool, spam transactions, and degrade task execution reliability.

#### Technical Architecture & Solution
Deploy a decentralized keeper registry. Keepers must bond minimum protocol tokens; community token holders can delegate stake to reputable keepers, earning a share of execution bounties.

#### Acceptance Criteria
- [ ] Unbonded nodes cannot execute tasks
- [ ] delegation rewards accrue and distribute accurately
- [ ] unbonding timelocks prevent flash-stake manipulation.

---

### [SC-FINAL-20] On-Chain Quadratic Voting Engine for Protocol Parameter Governance Proposals

- **Tag**: `SC-FINAL-20`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Governance)`
- **Labels**: `contract, advanced, production-readiness, Governance, Voting`
- **Target Files**: `contract/src/governance.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store parameter change proposal structs**
- [ ] **Medium: Implement quadratic cost calculation (votes = sqrt(tokens))**
- [ ] **Advanced: Quorum verification and automated proposal execution applying approved fee and limit changes directly to contract instance storage**

#### Problem Statement
Simple token-weighted voting allows whales to monopolize protocol fee parameters and centralized governance configurations.

#### Technical Architecture & Solution
Implement on-chain quadratic voting for protocol parameter updates (e.g. protocol_fee_bps, max_tasks_per_block). Voting power scales with the square root of staked tokens.

#### Acceptance Criteria
- [ ] Quadratic voting calculations prevent plutocratic capture
- [ ] quorum thresholds strictly enforced
- [ ] passed proposals apply state updates automatically upon timelock expiry.

---

### [SC-FINAL-21] Zero-Knowledge Membership Proof Verification for Private Automation Execution

- **Tag**: `SC-FINAL-21`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: ZK & Privacy)`
- **Labels**: `contract, advanced, production-readiness, ZK, Privacy`
- **Target Files**: `contract/src/private_tasks.rs, contract/src/zk.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store sparse Merkle tree root of eligible private task creators**
- [ ] **Medium: Verify zk-SNARK proof of set membership**
- [ ] **Advanced: Execute private automated calls where creator identity and trigger conditions remain completely shielded on-chain**

#### Problem Statement
Public contract storage exposes which institutional accounts are triggering private DeFi strategies, allowing competitors to track trading signals.

#### Technical Architecture & Solution
Incorporate zero-knowledge membership proofs. Creators deposit into a shielded anonymity set; keepers execute tasks by verifying a zk-SNARK proof of authorized membership without revealing creator address.

#### Acceptance Criteria
- [ ] Zero creator address data logged on-chain
- [ ] nullifier tracking prevents double-spend/double-execution
- [ ] proof verification adheres to gas caps.

---

### [SC-FINAL-22] Cross-Chain CCIP State Proof Relay & Cryptographic Merkle Root Verification

- **Tag**: `SC-FINAL-22`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Cross-Chain)`
- **Labels**: `contract, advanced, production-readiness, Cross-Chain, Security`
- **Target Files**: `contract/src/ccip.rs, contract/src/task.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define cross-chain state message data format**
- [ ] **Medium: Track trusted foreign chain block header roots**
- [ ] **Advanced: Verify cryptographic Merkle Patricia Trie proofs validating that an EVM contract event occurred before triggering Soroban task**

#### Problem Statement
Cross-chain automations reliant on centralized relayers risk executing unauthorized tasks if the relayer is compromised.

#### Technical Architecture & Solution
Implement cryptographic state proof validation. Accept Merkle proofs of foreign chain state events (EVM/Solana) and verify inclusion against trusted state roots before triggering local contract execution.

#### Acceptance Criteria
- [ ] Cryptographic proof validation eliminates centralized relayer trust
- [ ] invalid state roots rejected
- [ ] end-to-end foreign event trigger passes integration tests.

---

### [SC-FINAL-23] Dynamic Carbon Emission Offset Accounting & Automatic Green Credit Retirement

- **Tag**: `SC-FINAL-23`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Sustainability)`
- **Labels**: `contract, advanced, production-readiness, Carbon, ESG`
- **Target Files**: `contract/src/carbon.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Record CPU instruction gas consumption per execution**
- [ ] **Medium: Calculate estimated carbon emissions using network energy coefficients**
- [ ] **Advanced: Deduct fraction of execution fee into carbon vault and trigger periodic retirement of verified on-chain carbon offset tokens**

#### Problem Statement
Enterprise institutional clients require verifiably net-zero blockchain automation infrastructure to comply with environmental sustainability mandates.

#### Technical Architecture & Solution
Deploy real-time carbon offset accounting. Calculate estimated energy consumption from CPU/instruction counters and allocate a micro-fee to retire verified environmental credits atomically.

#### Acceptance Criteria
- [ ] Carbon emissions accurately calculated per transaction
- [ ] offset ledger transparently auditable on-chain
- [ ] institutional compliance certificates verifiable.

---

### [SC-FINAL-24] Decentralized CoW Swap Clearing Solver with Fair Clearing Price Determination

- **Tag**: `SC-FINAL-24`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: DeFi)`
- **Labels**: `contract, advanced, production-readiness, Batching, DeFi`
- **Target Files**: `contract/src/batch.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Parse batch swap intent orders**
- [ ] **Medium: Match opposing buy/sell token amounts**
- [ ] **Advanced: Uniform clearing price calculation settling overlapping volume peer-to-peer with zero AMM slippage and routing only net residual imbalance to external pools**

#### Problem Statement
Executing individual recurring swap tasks on AMMs incurs high fees, negative price impact, and exposes users to maximal extractable value (MEV).

#### Technical Architecture & Solution
Construct an on-chain Coincident of Wants (CoW) batch clearing solver. Match opposing orders within the same ledger block at a single fair clearing price, bypassing liquidity pool fees.

#### Acceptance Criteria
- [ ] Opposing orders settle peer-to-peer at uniform prices
- [ ] zero AMM fee charged on matched volume
- [ ] residual liquidity routed safely.

---

### [SC-FINAL-25] Protocol Insurance Pool Tranche Waterfall with Automatic Insolvency Haircuts

- **Tag**: `SC-FINAL-25`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Insurance & Risk)`
- **Labels**: `contract, advanced, production-readiness, Insurance, Risk`
- **Target Files**: `contract/src/protocol_insurance.rs, contract/src/insurance.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define Junior and Senior insurance tranches**
- [ ] **Medium: Implement loss absorption waterfall logic**
- [ ] **Advanced: Automated claims processing settling validated task execution failures with proportional tranche haircuts while maintaining senior solvency**

#### Problem Statement
Extreme market volatility or catastrophic oracle failures can trigger multiple simultaneous insurance claims, threatening protocol-wide liquidity.

#### Technical Architecture & Solution
Design a tranched risk waterfall insurance vault. Junior tranches absorb first-loss risk in exchange for higher premium yields; Senior tranches provide reserve capital with liquidation protection.

#### Acceptance Criteria
- [ ] Waterfall risk absorption functions under simulated 100% loss stress tests
- [ ] claims settle automatically upon validated proof of failure
- [ ] senior tranche capital protected.

---

### [SC-FINAL-26] Deterministic DAG Dependency Cycle Prevention & Execution Topology Ordering

- **Tag**: `SC-FINAL-26`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: DAG & Architecture)`
- **Labels**: `contract, advanced, production-readiness, DAG, Architecture`
- **Target Files**: `contract/src/dag.rs, contract/src/task.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store task parent/child dependency links**
- [ ] **Medium: Enforce MAX_DEPENDENCY_DEPTH limit of 5**
- [ ] **Advanced: On-chain Tarjan / DFS cycle detection preventing circular dependencies and guaranteeing deterministic execution order**

#### Problem Statement
Circular task dependencies (Task A depends on B which depends on A) deadlock keeper execution pipelines and permanently lock gas escrows.

#### Technical Architecture & Solution
Implement deterministic on-chain cycle detection. Reject any dependency addition that introduces a closed loop or exceeds maximum pipeline depth using an efficient depth-first validation algorithm.

#### Acceptance Criteria
- [ ] Circular dependency graphs rejected with Error::CircularDependency
- [ ] valid multi-stage DAGs execute in topological order
- [ ] gas consumption for graph validation bounded.

---

### [SC-FINAL-27] Trailing Stop-Loss & Dynamic Slippage Oracle Engine for Automated DEX Orders

- **Tag**: `SC-FINAL-27`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Trading Automations)`
- **Labels**: `contract, advanced, production-readiness, Trading, Oracles`
- **Target Files**: `contract/src/trailing_stop_loss.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Track peak asset price in persistent storage**
- [ ] **Medium: Calculate trailing stop trigger price = peak_price * (1 - trail_pct)**
- [ ] **Advanced: Automated order execution when oracle price drops below trailing threshold with dynamic slippage bounding based on pool depth**

#### Problem Statement
Static stop-loss automations fail to lock in profits as asset prices rise, forcing traders to manually update stop-loss levels continuously.

#### Technical Architecture & Solution
Deploy an on-chain trailing stop-loss manager. The contract tracks high-water mark prices from authenticated oracle feeds and automatically ratchets trigger thresholds upwards as prices appreciate.

#### Acceptance Criteria
- [ ] Stop-loss trigger price ratchets up with new price peaks
- [ ] triggers execution when price breaches threshold
- [ ] slippage bounds protect against flash crashes.

---

### [SC-FINAL-28] Verifiable Delay Function (VDF) Proof Verification for Anti-Frontrunning Timelocks

- **Tag**: `SC-FINAL-28`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Cryptography)`
- **Labels**: `contract, advanced, production-readiness, VDF, Security`
- **Target Files**: `contract/src/resolver.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define VDF challenge parameters and difficulty iterations**
- [ ] **Medium: Parse Wesolowski / Pietrzak VDF proof inputs**
- [ ] **Advanced: On-chain modular exponentiation proof verification ensuring verifiable sequential delay elapsed before critical task unlocks**

#### Problem Statement
Clock manipulation by network validators or miner front-running can circumvent timestamp-based timelocks in high-stakes auctions or liquidations.

#### Technical Architecture & Solution
Integrate Verifiable Delay Function (VDF) verification. Require a mathematically verifiable non-parallelizable sequential computation proof to prove true wall-clock delay has elapsed.

#### Acceptance Criteria
- [ ] VDF proofs verified in sub-second contract execution time
- [ ] forged proofs rejected
- [ ] front-running attacks rendered ineffective.

---

### [SC-FINAL-29] Dynamic Protocol Fee Sharing with Staking Vaults & Fee Burning Sink

- **Tag**: `SC-FINAL-29`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Tokenomics)`
- **Labels**: `contract, advanced, production-readiness, Tokenomics, Economics`
- **Target Files**: `contract/src/gas.rs, contract/src/escrow_pool.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Configure fee split ratios (Stakers, Treasury, Burn)**
- [ ] **Medium: Implement automatic token burn via Stellar asset burn mechanism**
- [ ] **Advanced: Pro-rata reward distribution streaming fees to staking vault without requiring manual claim transactions**

#### Problem Statement
Centralized fee accumulation in an admin treasury creates single-point-of-failure regulatory liabilities and fails to incentivize decentralized community staking.

#### Technical Architecture & Solution
Implement an automated fee waterfall. Execution fees split deterministically: 50% to active keeper, 30% to staking reward pool, 10% permanently burned (deflationary sink), and 10% to community treasury.

#### Acceptance Criteria
- [ ] Fee splits execute atomically on every transaction
- [ ] burn transactions provably reduce circulating supply
- [ ] staker rewards accrue correctly.

---

### [SC-FINAL-30] Safe Batch Execution Multicall with Atomic Rollback & Partial Execution Policies

- **Tag**: `SC-FINAL-30`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Batch Execution)`
- **Labels**: `contract, advanced, production-readiness, Batching, Architecture`
- **Target Files**: `contract/src/batch.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Parse batch task execution requests**
- [ ] **Medium: Implement All-or-Nothing vs Best-Effort execution modes**
- [ ] **Advanced: Atomic rollback ensuring a single reverted sub-task does not leave partial state modifications while refunding unused gas escrows**

#### Problem Statement
Executing multiple tasks sequentially across individual transactions wastes base ledger fees and leaves dependent tasks in inconsistent states if intermediate calls fail.

#### Technical Architecture & Solution
Deploy an advanced Multicall batch executor. Allow keepers to bundle up to 20 ready tasks in a single atomic transaction, supporting both strict atomic rollback and resilient best-effort execution modes.

#### Acceptance Criteria
- [ ] Atomic mode reverts all sub-calls if any single call fails
- [ ] best-effort mode executes valid tasks and logs detailed failure diagnostics
- [ ] gas savings > 30% over single transactions.

---

### [SC-FINAL-31] Keeper Inactivity Detection & Automated Stake Forfeiture via Epoch Heartbeats

- **Tag**: `SC-FINAL-31`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Keepers & Staking)`
- **Labels**: `contract, advanced, production-readiness, Keepers, Reliability`
- **Target Files**: `contract/src/governance.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store keeper last-active ledger timestamp**
- [ ] **Medium: Define max inactivity epoch window**
- [ ] **Advanced: Permissionless trigger allowing anyone to challenge and slash inactive keeper nodes who retain task reservations without submitting executions**

#### Problem Statement
Keepers can register, lock priority execution assignments, and go offline, starving tasks of execution while preventing fallback keepers from stepping in.

#### Technical Architecture & Solution
Implement an on-chain heartbeat and inactivity monitor. If a designated keeper fails to submit a heartbeat or execution within the epoch window, their priority window expires and bonded stake is penalized.

#### Acceptance Criteria
- [ ] Inactive keepers flagged automatically
- [ ] task reservations released immediately to secondary keepers
- [ ] repeat offenders de-registered.

---

### [SC-FINAL-32] Cross-Contract Flash Swap Arbitrageur with Guaranteed Profit Margin Assertion

- **Tag**: `SC-FINAL-32`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: DeFi & MEV)`
- **Labels**: `contract, advanced, production-readiness, Arbitrage, DeFi`
- **Target Files**: `contract/src/synthetic_arbitrageur.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define cross-pool price discrepancy triggers**
- [ ] **Medium: Borrow flash liquidity from AMM Pool A**
- [ ] **Advanced: Execute swap in Pool B, repay Pool A flash loan, and enforce min_profit_threshold >= flash_fee**
- [ ] **keeper_reward or revert atomically**

#### Problem Statement
Automated arbitrage tasks risk losing funds if pool reserves shift during execution, resulting in net negative transactions that drain creator escrows.

#### Technical Architecture & Solution
Build an atomic arbitrage enforcement engine. The contract evaluates execution profitability before and after pool hops, strictly reverting if net proceeds do not exceed the minimum profit threshold.

#### Acceptance Criteria
- [ ] Unprofitable arbitrage attempts revert atomically with zero capital loss
- [ ] positive profits deposit directly into task gas escrow
- [ ] slippage assertions enforced.

---

### [SC-FINAL-33] Dynamic NFT Soulbound Reputation Badges Minted via Keeper Performance Milestones

- **Tag**: `SC-FINAL-33`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Reputation & NFTs)`
- **Labels**: `contract, advanced, production-readiness, NFT, Reputation`
- **Target Files**: `contract/src/dynamic_nft.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Track keeper lifetime success count and uptime metrics**
- [ ] **Medium: Define tiered metadata milestones (Bronze, Silver, Gold, Platinum)**
- [ ] **Advanced: Non-transferable Soulbound NFT minted to keeper address updating dynamic SVG visual metadata on-chain upon reaching execution milestones**

#### Problem Statement
Task creators lack on-chain verifiable proof of a keeper's historical reliability and performance quality when assigning high-value private execution jobs.

#### Technical Architecture & Solution
Deploy a non-transferable Soulbound token reputation system. The contract dynamically mints and upgrades keeper tier badges based on verified execution volume, uptime, and low latency records.

#### Acceptance Criteria
- [ ] Tokens are non-transferable (soulbound)
- [ ] metadata upgrades automatically on milestone completion
- [ ] creator whitelist filters can require minimum reputation badge.

---

### [SC-FINAL-34] Decentralized Rate Limiting via Leaky-Bucket Token Metering per Target Contract

- **Tag**: `SC-FINAL-34`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Rate Limiting)`
- **Labels**: `contract, advanced, production-readiness, Rate-Limiting, Security`
- **Target Files**: `contract/src/rate_limiter.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store target invocation timestamp and capacity counters**
- [ ] **Medium: Implement continuous leak rate based on elapsed ledger sequences**
- [ ] **Advanced: Atomic capacity deduction rejecting calls exceeding target contract burst limits without corrupting task state**

#### Problem Statement
Automated keeper tasks can unintentionally DDoS a target downstream protocol contract by submitting dozens of simultaneous invocations in the same ledger.

#### Technical Architecture & Solution
Integrate an on-chain leaky bucket rate limiter per target address. Tasks targeting congested contracts are throttled and requeued without slashing keeper stake or wasting creator gas.

#### Acceptance Criteria
- [ ] Target invocation rate strictly throttled to configured capacity
- [ ] excess calls skip gracefully without transaction failure
- [ ] bucket refills smoothly over time.

---

### [SC-FINAL-35] Secure Signature Permitted Task Registration (EIP-2612 / SEP Equivalent Off-Chain Signatures)

- **Tag**: `SC-FINAL-35`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: UX & Security)`
- **Labels**: `contract, advanced, production-readiness, Gasless, Signatures`
- **Target Files**: `contract/src/lib.rs, contract/src/task.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define PermitRegistration typed signature struct**
- [ ] **Medium: Verify ED25519 / Secp256k1 cryptographic signature against creator address**
- [ ] **Advanced: Nonce-based replay protection allowing gasless task creation sponsored by dApp relayers**

#### Problem Statement
New web3 users must acquire XLM and submit on-chain transactions just to register their first recurring task, creating massive onboarding friction.

#### Technical Architecture & Solution
Implement gasless task registration via cryptographic authorization signatures. Users sign an off-chain structured intent; a sponsoring relayer submits the transaction on-chain.

#### Acceptance Criteria
- [ ] Signature authentication verifies creator address cryptographically
- [ ] sequential nonces prevent replay attacks
- [ ] tasks initialize with identical security guarantees.

---

### [SC-FINAL-36] Automated Staking Yield Compounding & Auto-Refill Engine for Depleted Gas Escrows

- **Tag**: `SC-FINAL-36`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Yield & Escrow)`
- **Labels**: `contract, advanced, production-readiness, Yield, Escrow`
- **Target Files**: `contract/src/escrow_pool.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Interface with external Soroban yield vault contracts**
- [ ] **Medium: Accrue proportional yield shares on idle task escrow balances**
- [ ] **Advanced: Automated yield harvesting harvesting accrued interest to top off task gas reserves, achieving self-sustaining perpetual automations**

#### Problem Statement
Recurring tasks eventually halt when their gas balance depletes, requiring continuous manual deposit maintenance from creators.

#### Technical Architecture & Solution
Build an escrow yield optimizer. Idle task escrow funds deposit into approved liquidity or staking strategies; accrued rewards automatically replenish the task's gas balance.

#### Acceptance Criteria
- [ ] Idle balances generate verifiable yield
- [ ] harvested yield credited to task escrow
- [ ] tasks maintain indefinite runtime without manual top-ups.

---

### [SC-FINAL-37] Multi-Oracle Medianizer with Outlier Rejection & Byzantine Fault Tolerance

- **Tag**: `SC-FINAL-37`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Oracles & Security)`
- **Labels**: `contract, advanced, production-readiness, Oracles, Security`
- **Target Files**: `contract/src/oracle.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Accept feeds from Chainlink, Band, Pyth, and Reflector oracles**
- [ ] **Medium: Sort reported prices and calculate median**
- [ ] **Advanced: Outlier rejection discarding feeds deviating > 5% from cluster and circuit-breaking if fewer than 3 valid sources report**

#### Problem Statement
Relying on a single price oracle introduces catastrophic vulnerability to flash loan oracle exploits, stale data, and API downtime.

#### Technical Architecture & Solution
Implement an on-chain medianizer oracle aggregator. Aggregate price feeds across minimum 3 independent providers, discard extreme outliers, and compute the mathematical median.

#### Acceptance Criteria
- [ ] Price calculation immune to single-oracle compromise
- [ ] rogue feeds rejected automatically
- [ ] median calculation accurate to 8 decimal places.

---

### [SC-FINAL-38] Cryptographic Time-Lock Puzzle Decryption Gate for Secret-Condition Automations

- **Tag**: `SC-FINAL-38`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Cryptography)`
- **Labels**: `contract, advanced, production-readiness, Cryptography, Privacy`
- **Target Files**: `contract/src/security.rs, contract/src/private_tasks.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store RSA time-lock puzzle parameters (N, a, t, enc_key)**
- [ ] **Medium: Accept solution proof from keeper**
- [ ] **Advanced: On-chain proof verification verifying solution key decrypts confidential task instructions precisely at the predetermined future time**

#### Problem Statement
Creators cannot schedule future executions based on confidential triggers (e.g. sealed-bid auction closes or private release schedules) without revealing trigger data in advance.

#### Technical Architecture & Solution
Integrate cryptographic time-lock puzzles (Rivest-Shamir-Wagner). Encrypt task details such that no party can decrypt the payload before a fixed number of sequential operations have completed.

#### Acceptance Criteria
- [ ] Payloads remain confidential until puzzle is solved
- [ ] puzzle solution verified on-chain in constant time
- [ ] tasks execute cleanly upon decryption.

---

### [SC-FINAL-39] Emergency Circuit Breaker Unpause Multi-Signature Quorum with Delay Cooldown

- **Tag**: `SC-FINAL-39`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Emergency Response)`
- **Labels**: `contract, advanced, production-readiness, Security, CircuitBreaker`
- **Target Files**: `contract/src/circuit_breaker.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Require M-of-N guardian signatures to propose unpause**
- [ ] **Medium: Implement mandatory 24-hour unpause observation cooldown**
- [ ] **Advanced: Automated sanity check validating all balances, invariants, and oracles before protocol resumes full execution mode**

#### Problem Statement
Unpausing a halted protocol prematurely after a security incident risks exposing funds to recurring exploits before patches are fully verified.

#### Technical Architecture & Solution
Implement a formal unpause protocol requiring multi-signature approval from at least 3-of-5 independent security guardians, followed by an automated invariant verification check.

#### Acceptance Criteria
- [ ] Unpause requires multi-sig threshold
- [ ] 24-hour cooldown enforced
- [ ] invariant validation must pass before execution unlocks.

---

### [SC-FINAL-40] Granular Gas Token Allowance Spending via Explicit Contract Transfer Approvals

- **Tag**: `SC-FINAL-40`
- **Category**: `Smart Contract`
- **ETA**: `2-3 Days (Sprint: Tokens & Security)`
- **Labels**: `contract, advanced, production-readiness, Tokens, Security`
- **Target Files**: `contract/src/gas.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Audit token client transfer calls across register and deposit**
- [ ] **Medium: Implement exact-amount pull patterns using token allowance**
- [ ] **Advanced: Strict validation ensuring contract never pulls more than creator authorized, preventing allowance over-drain exploits**

#### Problem Statement
Loose token transfer approvals can allow buggy contract logic to drain creator balances beyond intended escrow amounts.

#### Technical Architecture & Solution
Enforce strict allowance verification. Verify that contract only pulls the exact gas amount requested for the task, immediately recording received funds into persistent escrow records.

#### Acceptance Criteria
- [ ] No excess tokens pulled from creator
- [ ] transfer failures revert cleanly with InsufficientAllowance
- [ ] zero lingering transfer approvals.

---

### [SC-FINAL-41] Decentralized Dispute Arbitration Court with Staked Juror Consensus

- **Tag**: `SC-FINAL-41`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Governance & Disputes)`
- **Labels**: `contract, advanced, production-readiness, Disputes, Governance`
- **Target Files**: `contract/src/governance.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Register juror staking pool**
- [ ] **Medium: Commit-reveal voting on disputed task outcomes**
- [ ] **Advanced: Schelling point reward distribution rewarding jurors who voted with the majority and slashing dishonest outliers**

#### Problem Statement
Subjective automated tasks (e.g. AI-generated data validation, real-world delivery confirmation) cannot be verified purely via deterministic math.

#### Technical Architecture & Solution
Deploy a decentralized arbitration court module. Randomly selected staked jurors vote on execution validity via commit-reveal Schelling point consensus.

#### Acceptance Criteria
- [ ] Juror selection weighted by stake
- [ ] majority voters earn arbitration fees
- [ ] dissenting outliers penalized
- [ ] disputed escrows resolved fairly.

---

### [SC-FINAL-42] Cross-Ledger State Snapshots for Historical Execution State Channel Disputes

- **Tag**: `SC-FINAL-42`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: State Channels)`
- **Labels**: `contract, advanced, production-readiness, Snapshots, Storage`
- **Target Files**: `contract/src/storage.rs, contract/src/state_channel.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Store circular buffer of recent ledger hashes**
- [ ] **Medium: Validate historical state proof against recorded snapshot**
- [ ] **Advanced: Dispute resolution referencing verified past ledger states up to 10,000 ledgers prior**

#### Problem Statement
State channel disputes often require proving past ledger state transitions that are no longer accessible in the immediate active ledger context.

#### Technical Architecture & Solution
Store an on-chain rolling ring buffer of historical state roots. Enable disputants to prove past account states and balances using Merkle inclusion proofs.

#### Acceptance Criteria
- [ ] Historical roots retained across configurable epoch
- [ ] inclusion proofs verify in sub-linear time
- [ ] expired snapshots pruned safely.

---

### [SC-FINAL-43] Zero-Knowledge Rollup Batch Verification for L2 High-Frequency Keeper Tasks

- **Tag**: `SC-FINAL-43`
- **Category**: `Smart Contract`
- **ETA**: `5-6 Days (Sprint: ZK & L2)`
- **Labels**: `contract, advanced, production-readiness, ZK, Rollup`
- **Target Files**: `contract/src/zk.rs, contract/src/batch.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define ZK rollup batch header struct**
- [ ] **Medium: Aggregate 100 off-chain micro-task state transitions into single proof**
- [ ] **Advanced: Verify recursive SNARK proof on-chain settling 100 tasks in a single 500,000 CPU transaction**

#### Problem Statement
Sub-second gaming and trading loops congest L1 ledgers if individual executions are submitted independently.

#### Technical Architecture & Solution
Implement a specialized ZK-Rollup verifier contract. Keepers execute hundreds of high-frequency tasks off-chain and commit an aggregated succinct recursive proof settling all state changes simultaneously.

#### Acceptance Criteria
- [ ] 100 tasks settle in a single transaction
- [ ] gas per task reduced by > 90%
- [ ] proof validation strictly asserts off-chain state tree integrity.

---

### [SC-FINAL-44] Task Portfolio Escrow Pooling with Priority Gas Allocation per Sub-Task

- **Tag**: `SC-FINAL-44`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Portfolio Management)`
- **Labels**: `contract, advanced, production-readiness, Portfolio, Gas`
- **Target Files**: `contract/src/task.rs, contract/src/gas.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define Portfolio struct grouping multiple task IDs under single creator**
- [ ] **Medium: Maintain shared escrow balance pool**
- [ ] **Advanced: Dynamic gas allocation prioritizing critical tasks (liquidations) over routine tasks when portfolio balance approaches depletion**

#### Problem Statement
Enterprise protocols managing dozens of tasks must fund each escrow individually, leading to stranded capital in low-frequency tasks while critical tasks run dry.

#### Technical Architecture & Solution
Create pooled portfolio escrows. Creators deposit into a single master escrow; the contract dynamically routes gas to any active sub-task according to user-defined priority tiers.

#### Acceptance Criteria
- [ ] Single deposit funds multiple tasks
- [ ] high-priority tasks execute reliably when funds are low
- [ ] depleted portfolio halts safely without debt.

---

### [SC-FINAL-45] Byzantine Keeper Committee Consensus Verification for High-Value Executions

- **Tag**: `SC-FINAL-45`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Security & Consensus)`
- **Labels**: `contract, advanced, production-readiness, Consensus, Security`
- **Target Files**: `contract/src/governance.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Configure high-value threshold (e.g. > 100,000 XLM)**
- [ ] **Medium: Require threshold BLS/Ed25519 signature aggregate from keeper committee**
- [ ] **Advanced: Multi-signature committee attestation confirming execution parameters before triggering high-value transaction**

#### Problem Statement
For high-value automations (such as multi-million dollar treasury transfers), relying on a single keeper creates severe rogue-agent and extortion risks.

#### Technical Architecture & Solution
Enforce Byzantine Committee Consensus for executions above a configurable value threshold. Require at least 2/3 + 1 cryptographic signatures from staked committee keepers.

#### Acceptance Criteria
- [ ] Single keeper cannot trigger high-value execution alone
- [ ] threshold aggregate signature verified on-chain
- [ ] invalid committees rejected.

---

### [SC-FINAL-46] Dynamic TWAS (Time-Weighted Average Stake) Calculation for Keeper Slashing Resistance

- **Tag**: `SC-FINAL-46`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Staking & Economics)`
- **Labels**: `contract, advanced, production-readiness, Staking, Math`
- **Target Files**: `contract/src/governance.rs, contract/src/escrow_pool.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Record keeper stake modification history with timestamps**
- [ ] **Medium: Compute time-weighted average stake over 30-day window**
- [ ] **Advanced: Weight keeper assignment probability by TWAS, preventing flash-loan staking attacks**

#### Problem Statement
Attackers can borrow massive token amounts via flash loans, register as keepers, seize task execution priority, and attack the protocol within a single block.

#### Technical Architecture & Solution
Implement Time-Weighted Average Stake (TWAS) scoring. Execution priority and governance rights scale with the duration stake has been bonded, rendering flash-loan staking useless.

#### Acceptance Criteria
- [ ] Instantaneous stake increases provide zero immediate priority boost
- [ ] 30-day TWAS calculation matches mathematical integral
- [ ] flash-loan attacks defeated.

---

### [SC-FINAL-47] Cross-Shard Task Invocation Interface for Scaled Soroban State Architectures

- **Tag**: `SC-FINAL-47`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: Protocol Architecture)`
- **Labels**: `contract, advanced, production-readiness, Scaling, Architecture`
- **Target Files**: `contract/src/storage.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Define asynchronous cross-shard invocation message format**
- [ ] **Medium: Implement two-phase commit protocol (Prepare / Commit)**
- [ ] **Advanced: Atomic state reconciliation guaranteeing cross-shard automations execute without ghost state anomalies**

#### Problem Statement
As Soroban scales to multi-shard execution, synchronous cross-contract calls between contracts residing on distinct state shards will fail.

#### Technical Architecture & Solution
Design an asynchronous two-phase cross-shard execution interface. The contract prepares the task execution locally, emits a shard invocation intent, and finalizes upon receipt of the execution receipt.

#### Acceptance Criteria
- [ ] Cross-shard messages formatted to future Soroban specifications
- [ ] two-phase commit guarantees atomicity
- [ ] timeout refunds locked funds safely.

---

### [SC-FINAL-48] Automated Collateral Rebalancing Trigger via Multi-DEX Liquidity Depth Evaluation

- **Tag**: `SC-FINAL-48`
- **Category**: `Smart Contract`
- **ETA**: `4-5 Days (Sprint: DeFi Automations)`
- **Labels**: `contract, advanced, production-readiness, DeFi, Liquidity`
- **Target Files**: `contract/src/dex_router.rs, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Query liquidity pool reserves across Phoenix and Soroswap**
- [ ] **Medium: Calculate optimal rebalance swap size using constant-product formula**
- [ ] **Advanced: Trigger atomic collateral rebalance when position health factor drops within 10% of liquidation threshold**

#### Problem Statement
Borrowers in lending protocols suffer punitive liquidation penalties when collateral ratios breach limits before they can manually post additional assets.

#### Technical Architecture & Solution
Build an automated defensive collateral rebalancer. The contract monitors debt health factors and automatically swaps secondary reserves to pay down debt before liquidators can strike.

#### Acceptance Criteria
- [ ] Rebalance triggers before liquidation threshold is reached
- [ ] slippage optimized across DEX pools
- [ ] loan health restored to safe buffer.

---

### [SC-FINAL-49] Formal Fuzzing & Mutation Testing Suite for Arithmetic Invariants & Overflow Defenses

- **Tag**: `SC-FINAL-49`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: QA & Testing)`
- **Labels**: `contract, advanced, production-readiness, Testing, Security`
- **Target Files**: `contract/src/proptest.rs, contract/src/test.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Set up cargo-fuzz and proptest harnesses**
- [ ] **Medium: Define mutation properties for all math and fee division operations**
- [ ] **Advanced: 10,000,000 iteration fuzz test suite executing arbitrary sequence of deposits, cancellations, and executions with zero panics or invariant violations**

#### Problem Statement
Subtle arithmetic edge cases (e.g. division by zero on 0 bps fees, overflow on extreme timestamp intervals) can slip past basic unit tests.

#### Technical Architecture & Solution
Deploy an industrial-grade property-based fuzzing suite. Stress test every entrypoint with randomized inputs, boundary values (0, u64::MAX, i128::MAX), and adversarial call sequences.

#### Acceptance Criteria
- [ ] 10 million fuzz iterations pass with zero panics
- [ ] 100% mutation kill rate on critical math routines
- [ ] property test regression reports published in CI.

---

### [SC-FINAL-50] Mainnet Genesis Contract Deployment, Genesis State Initialization & Key Revocation Protocol

- **Tag**: `SC-FINAL-50`
- **Category**: `Smart Contract`
- **ETA**: `3-4 Days (Sprint: Production Launch)`
- **Labels**: `contract, advanced, production-readiness, Deployment, Mainnet`
- **Target Files**: `contract/Cargo.toml, scripts/setup-contracts.sh, contract/src/lib.rs`

#### Compounded Sub-tasks
- [ ] **Easy: Prepare mainnet genesis configuration script with production addresses**
- [ ] **Medium: Deploy optimized WASM to Stellar Mainnet via stellar-cli**
- [ ] **Advanced: Execute init_proxy with multi-sig governance address and irrevocably revoke initial deployer bootstrap keys**

#### Problem Statement
Deploying to mainnet with temporary developer admin keys or uninitialized parameters creates critical security vulnerabilities on day one.

#### Technical Architecture & Solution
Establish a bulletproof mainnet deployment procedure. Deploy optimized bytecode, initialize proxy governance with the hardware-backed multi-sig treasury, verify on-chain bytecode hashes, and burn deployer bootstrap privileges.

#### Acceptance Criteria
- [ ] Contract deployed and verified on Stellar Mainnet
- [ ] governance transferred to multi-sig
- [ ] deployer privileges permanently revoked
- [ ] genesis audit verified.

---

## Backend and Infrastructure Issues

### [BE-FINAL-01] backend-abi-registry Complete Architectural Refactor, Syntax Error Resolution & Module Isolation

- **Tag**: `BE-FINAL-01`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `backend, advanced, production-readiness, Bug, Architecture`
- **Target Files**: `backend-abi-registry/index.js, backend-abi-registry/server.js, backend-abi-registry/package.json`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current backend-abi-registry/index.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
backend-abi-registry crashes on startup due to missing closing brace at line 321, dangling 'main' token at line 159, non-existent requires (./taskFlowGraph, ./envValidator, ./signer), and module.exports overwrite wiping out helper exports.

#### Technical Architecture & Solution
Refactor backend-abi-registry: fix syntax errors, remove orphan requires, restore helper exports, and provide clean standalone service architecture with 100% unit test coverage.

#### Acceptance Criteria
- [ ] npm test --prefix backend-abi-registry passes with 0 errors
- [ ] server starts up cleanly on port 3002
- [ ] OpenAPI docs accessible
- [ ] helper exports intact.

---

### [BE-FINAL-02] Distributed Redlock Fencing Token Synchronization Across Multi-Region Keeper Clusters

- **Tag**: `BE-FINAL-02`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Distributed-Systems, Reliability`
- **Target Files**: `keeper/src/lock.js, keeper/src/distributedIdempotency.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/lock.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Multiple keeper processes across different geographical regions risk executing the same task concurrently during split-brain network partitions.

#### Technical Architecture & Solution
Implement Redlock distributed locking with monotonically increasing fencing tokens across 5 independent Redis instances. Verify fencing token validity on-chain before execution.

#### Acceptance Criteria
- [ ] Zero dual-execution races during simulated network partition
- [ ] lock acquisition latency < 25ms
- [ ] automatic release on process crash.

---

### [BE-FINAL-03] Keeper Distributed Rate Limiter Redis Fail-Safe Clustering & Token Bucket Synchronization

- **Tag**: `BE-FINAL-03`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Rate-Limiting, Infrastructure`
- **Target Files**: `keeper/src/distributedRateLimiter.js, keeper/src/concurrency.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/distributedRateLimiter.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
When Redis cluster experiences intermittent failovers, distributed rate limiters degrade abruptly, risking exceeding Soroban RPC node throttling thresholds.

#### Technical Architecture & Solution
Enhance DistributedRateLimiter with local in-memory sliding window fallback, asynchronous token synchronization, and exponential backoff retry during Redis cluster reconnects.

#### Acceptance Criteria
- [ ] RPC limits never exceeded during Redis outages
- [ ] cluster-wide token synchronization within 50ms
- [ ] automatic recovery upon Redis reconnection.

---

### [BE-FINAL-04] Machine Learning Task Readiness Predictor Latency Decoupling & Benchmark Normalization

- **Tag**: `BE-FINAL-04`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Testing, Performance`
- **Target Files**: `keeper/src/ml-execution-predictor.js, keeper/__tests__/ml_readiness_predictor.test.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/ml-execution-predictor.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Wall-clock latency assertions (< 2ms) in ml_readiness_predictor.test.js fail intermittently in CI under multi-core parallel CPU contention.

#### Technical Architecture & Solution
Decouple inference benchmarking from wall-clock system time using high-resolution performance counters (process.hrtime.bigint) and calibrate variance thresholds for CI environments.

#### Acceptance Criteria
- [ ] Unit tests pass reliably across both local machines and CI runners
- [ ] inference execution remains strictly sub-millisecond
- [ ] zero flakiness.

---

### [BE-FINAL-05] Real-Time Flash Loan & Isolation Forest Anomaly Detection Engine Benchmark Hardening

- **Tag**: `BE-FINAL-05`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Security, ML`
- **Target Files**: `keeper/src/fraudDetection.js, keeper/__tests__/fraudDetection.test.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/fraudDetection.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Anomaly detection latency SLA check (< 10ms) causes flaky CI test runs when CPU resources spike during Jest test suite execution.

#### Technical Architecture & Solution
Optimize Isolation Forest tree traversal and feature matrix computations with vector caching. Decouple SLA tests into dedicated non-flaky benchmark suites.

#### Acceptance Criteria
- [ ] Anomaly detection executes in < 3ms average
- [ ] test suite achieves 100% pass rate in CI
- [ ] auto-pause triggers reliably on simulated flash loan attacks.

---

### [BE-FINAL-06] Indexer High-Availability Active-Passive Failover with PostgreSQL Consensus Leader Election

- **Tag**: `BE-FINAL-06`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, High-Availability, Database`
- **Target Files**: `indexer/src/ha.js, indexer/src/dbRouter.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/ha.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Single indexer instance creates a single point of failure; an indexer crash leaves user dashboards stale and stops webhook notifications.

#### Technical Architecture & Solution
Implement active-passive high availability using PostgreSQL advisory locks and heartbeat pinging. Standby indexer seamlessly takes over event ingestion within 3 seconds of leader failure.

#### Acceptance Criteria
- [ ] Zero dropped events during leader node termination
- [ ] failover completes in < 3 seconds
- [ ] database lock ownership transfers safely.

---

### [BE-FINAL-07] Native SQLite/PostgreSQL Dual Driver Optimization & C++ Addon ABI Compatibility for Node v24/v26

- **Tag**: `BE-FINAL-07`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, NodeJS, Cross-Platform`
- **Target Files**: `indexer/package.json, indexer/knexfile.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/package.json architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Native node_sqlite3.node bindings fail to load under Node v26 environments, breaking ledgerAuditor and merkle tests due to C++ ABI mismatch.

#### Technical Architecture & Solution
Configure cross-compiled prebuild binaries and introduce pure JavaScript / WASM SQLite fallback (sql.js / better-sqlite3) when native compilation is unavailable.

#### Acceptance Criteria
- [ ] All indexer tests execute cleanly under Node v20, v22, v24, and v26
- [ ] zero native binding missing errors
- [ ] dual database driver verified.

---

### [BE-FINAL-08] Complete Indexer Test Suite Harmonization & Automated CI Migration Runner Verification

- **Tag**: `BE-FINAL-08`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, CI/CD, Testing`
- **Target Files**: `indexer/package.json, indexer/test/`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/package.json architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
13 indexer test files (merkle.test.js, crossChain.indexing.test.js, wsServer.test.js, etc.) are omitted from indexer/package.json test script, hiding regressions.

#### Technical Architecture & Solution
Harmonize all test files into a unified test script runner with automated Knex migration rollback and teardown sandboxing.

#### Acceptance Criteria
- [ ] All 27 indexer test suites execute in npm test
- [ ] 100% pass rate
- [ ] migrations cleanly rollback and migrate forward without orphan state.

---

### [BE-FINAL-09] Zero-Knowledge Proof Generation Worker Pool Autoscaling with KEDA & GPU/WASM Offloading

- **Tag**: `BE-FINAL-09`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `zk-service, advanced, production-readiness, Scaling, ZK`
- **Target Files**: `zk-proof-service/server.js, zk-proof-service/lib/proof-cache.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current zk-proof-service/server.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
High concurrency bursts of private task registrations cause memory saturation and timeouts on fixed-capacity ZK prover instances.

#### Technical Architecture & Solution
Deploy a dynamic KEDA worker pool autoscaling based on pending proof queue length. Offload witness generation to multithreaded WASM/Rust workers.

#### Acceptance Criteria
- [ ] Proof queue latency remains < 5 seconds under 100 concurrent requests
- [ ] workers scale from 2 to 20 dynamically
- [ ] memory limits respected.

---

### [BE-FINAL-10] Real-Time Soroban RPC Node Round-Robin Failover & Dynamic Health Score Circuit Breaker

- **Tag**: `BE-FINAL-10`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, RPC, Reliability`
- **Target Files**: `keeper/src/rpcWrapper.js, keeper/src/poller.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/rpcWrapper.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Relying on a single Stellar RPC endpoint causes keepers to miss execution deadlines when the public RPC rate-limits or falls behind ledgers.

#### Technical Architecture & Solution
Implement an intelligent multi-RPC pool manager. Continuously benchmark endpoint latency, track ledger synchronization height, and route traffic to the healthiest node.

#### Acceptance Criteria
- [ ] Instant failover when an RPC node returns 429 or 503
- [ ] traffic steered by latency weights
- [ ] zero missed task executions during provider outages.

---

### [BE-FINAL-11] Cryptographic HSM/KMS Cloud Key Management Integration for Keeper Signer Wallets

- **Tag**: `BE-FINAL-11`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Security, Key-Management`
- **Target Files**: `keeper/src/signers/kmsSigner.js, keeper/src/keyManager.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/signers/kmsSigner.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Storing keeper private keys in local environment variables or plaintext disk files exposes funds to host compromise or container escape vulnerabilities.

#### Technical Architecture & Solution
Integrate AWS KMS and Google Cloud KMS signing adapters. Private keys never leave hardware security modules; keepers request cryptographic signatures via IAM roles.

#### Acceptance Criteria
- [ ] Zero plaintext keys stored in memory or disk
- [ ] signatures generated within 50ms
- [ ] audit logs record every signing event in CloudTrail.

---

### [BE-FINAL-12] Comprehensive OpenTelemetry Distributed Tracing & W3C Trace Context Propagation across Services

- **Tag**: `BE-FINAL-12`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `observability, advanced, production-readiness, OpenTelemetry, Monitoring`
- **Target Files**: `keeper/src/otel.js, indexer/src/otel.js, backend-abi-registry/index.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/otel.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Debugging delayed task executions across Keeper -> RPC -> Contract -> Indexer is difficult without end-to-end trace correlation.

#### Technical Architecture & Solution
Instrument all backend microservices with OpenTelemetry W3C traceparent context propagation. Export trace trees to Jaeger / Honeycomb.

#### Acceptance Criteria
- [ ] Unified trace ID tracks task from keeper polling to blockchain confirmation and frontend indexing
- [ ] spans capture exact microsecond latencies.

---

### [BE-FINAL-13] Kafka / RabbitMQ Event Ingestion Pipeline for Sub-Second Indexer Throughput at 10,000 TPS

- **Tag**: `BE-FINAL-13`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Streaming, Performance`
- **Target Files**: `indexer/src/kafka.js, indexer/src/eventConsumer.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/kafka.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Direct database insertion of blockchain events becomes a bottleneck during high-throughput network activity, blocking event processing.

#### Technical Architecture & Solution
Decouple event ingestion from database persistence using a partitioned message queue. Ingest events into Kafka topics and process with consumer workers.

#### Acceptance Criteria
- [ ] Sustained throughput of 10,000 events/second
- [ ] zero database write-lock contention
- [ ] backpressure buffer prevents service crashes.

---

### [BE-FINAL-14] GraphQL API Query Complexity Engine & Deep Field Depth Limiter Rate Throttling

- **Tag**: `BE-FINAL-14`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, GraphQL, Security`
- **Target Files**: `indexer/src/graphql/api.js, indexer/src/graphql/complexity.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/graphql/api.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Adversarial clients can submit nested circular GraphQL queries (tasks -> events -> task -> events) to exhaust indexer memory and CPU.

#### Technical Architecture & Solution
Deploy strict query complexity scoring and AST depth validation. Reject any query exceeding depth > 5 or total calculated complexity points > 250.

#### Acceptance Criteria
- [ ] Malicious recursive queries rejected with 400 Bad Request
- [ ] complexity calculated before execution
- [ ] authorized clients query complex graphs safely.

---

### [BE-FINAL-15] Real-Time WebSocket Multiplexing Hub with Client Topic Subscriptions & Backpressure Control

- **Tag**: `BE-FINAL-15`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, WebSockets, Scaling`
- **Target Files**: `indexer/src/wsServer.js, keeper/src/streamHub.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/wsServer.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Thousands of simultaneous frontend dashboard connections overwhelm WebSocket memory buffers if all clients receive the full firehose of network events.

#### Technical Architecture & Solution
Implement topic-based WebSocket multiplexing. Clients subscribe only to specific task IDs, creator addresses, or keeper channels with backpressure buffering.

#### Acceptance Criteria
- [ ] Server supports 50,000 concurrent WebSocket connections
- [ ] message delivery latency < 30ms
- [ ] disconnected clients cleaned up without socket leaks.

---

### [BE-FINAL-16] Automated Database Partitioning & Parquet Archival Strategy with AWS S3 / DuckDB Querying

- **Tag**: `BE-FINAL-16`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Database, Archival`
- **Target Files**: `indexer/src/archival.js, indexer/migrations/005_partitioning.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/archival.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Unbounded growth of historical execution records degrades primary PostgreSQL index performance and escalates database hosting expenses.

#### Technical Architecture & Solution
Implement monthly range partitioning on execution tables. Automatically compress records older than 90 days into columnar Parquet files on S3 queryable via DuckDB.

#### Acceptance Criteria
- [ ] Primary DB storage footprint reduced by 70%
- [ ] historical analytics remain queryable via S3 DuckDB in < 500ms
- [ ] automated monthly partition maintenance.

---

### [BE-FINAL-17] SSRF Defense & Webhook Dispatcher Circuit Breaker for User Event Notifications

- **Tag**: `BE-FINAL-17`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Security, Webhooks`
- **Target Files**: `indexer/src/webhooks/dispatcher.js, indexer/src/webhooks/ssrfGuard.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/webhooks/dispatcher.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
User-registered webhook URLs can target internal infrastructure (127.0.0.1, 169.254.169.254 AWS metadata) or stall dispatch workers on unresponsive endpoints.

#### Technical Architecture & Solution
Implement strict SSRF protection resolving DNS and blocking private/internal IP ranges. Wrap dispatcher in an automated circuit breaker with exponential backoff and dead-letter queuing.

#### Acceptance Criteria
- [ ] All internal and loopback IP destinations rejected
- [ ] unresponsive webhooks trip breaker and route to DLQ
- [ ] HMAC-SHA256 signatures verify authenticity.

---

### [BE-FINAL-18] Off-Chain CoW Swap Batching Solver Engine for Clearing Opposing Limit Order Intents

- **Tag**: `BE-FINAL-18`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, DeFi, Optimization`
- **Target Files**: `keeper/src/cow-swap-settlement.js, keeper/src/batchSolver.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/cow-swap-settlement.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Opposing recurring swap tasks submitted by different users are currently executed independently, paying double AMM pool fees and incurring slippage.

#### Technical Architecture & Solution
Move cow-swap-settlement into keeper/src and implement a linear programming solver that pairs complementary buy/sell orders into atomic batch transactions.

#### Acceptance Criteria
- [ ] Batch clearing reduces user swap fees by 40%
- [ ] uniform price settlement prevents MEV
- [ ] residual imbalances route seamlessly to DEX AMMs.

---

### [BE-FINAL-19] P2P Gossip Network v2 (libp2p) for Decentralized Keeper Coordination without Single Point of Failure

- **Tag**: `BE-FINAL-19`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, P2P, Decentralization`
- **Target Files**: `keeper/src/p2p-gossip-v2.js, keeper/src/p2pNetwork.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/p2p-gossip-v2.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Centralized keeper coordination servers create single points of failure and censorship vectors for protocol task execution.

#### Technical Architecture & Solution
Deploy a decentralized libp2p gossipsub network. Keepers discover peers via DHT, exchange task execution claims, and coordinate priority without centralized relays.

#### Acceptance Criteria
- [ ] P2P mesh operates reliably with 100+ nodes
- [ ] message propagation < 100ms globally
- [ ] network survives 50% node churn without dropping tasks.

---

### [BE-FINAL-20] Gas Price Forecasting Engine using Multi-Step Autoregressive Moving Average (ARIMA)

- **Tag**: `BE-FINAL-20`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, AI, Economics`
- **Target Files**: `keeper/src/gasForecaster.js, keeper/src/gasPriceTrend.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/gasForecaster.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Submitting keeper transactions based solely on instantaneous gas prices results in overpaying right before fee drops or failing during sudden fee surges.

#### Technical Architecture & Solution
Build a predictive gas forecasting engine utilizing ARIMA and moving average models. Forecast fee movements 1–5 ledgers in advance to schedule executions at optimal cost.

#### Acceptance Criteria
- [ ] Average transaction gas costs reduced by 18%
- [ ] execution success rate during fee spikes increases to > 99%
- [ ] forecasting model updates continuously.

---

### [BE-FINAL-21] Keeper Vault Auto-Refill Engine with Multi-Sig Cold-to-Hot Treasury Relaying

- **Tag**: `BE-FINAL-21`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Treasury, Automation`
- **Target Files**: `keeper/src/gasVaultRefill.js, keeper/src/walletBalanceMonitor.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/gasVaultRefill.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
High-frequency keeper worker hot wallets run out of native XLM gas unexpectedly during heavy execution sprees, halting automations.

#### Technical Architecture & Solution
Implement automated hot wallet monitoring. When balances drop below the low-water mark, automatically request cryptographic top-off transfers from treasury vaults.

#### Acceptance Criteria
- [ ] Hot wallets never run out of gas
- [ ] multi-sig security constraints maintained
- [ ] automated alerting triggers if treasury reserves reach warning thresholds.

---

### [BE-FINAL-22] Dead Letter Queue (DLQ) Auto-Reconciliation & Alerting with PagerDuty / Opsgenie Webhooks

- **Tag**: `BE-FINAL-22`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Operations, SRE`
- **Target Files**: `keeper/src/deadLetter.js, keeper/src/alerts.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/deadLetter.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Failed tasks pushed to the Dead Letter Queue currently require manual operator inspection, delaying remediation of persistent smart contract errors.

#### Technical Architecture & Solution
Build an automated DLQ inspector. Categorize failure causes (contract panic, gas depletion, network timeout), attempt intelligent retries, and escalate unresolvable faults to PagerDuty.

#### Acceptance Criteria
- [ ] Transient failures auto-recover without human intervention
- [ ] actionable alerts dispatched with complete execution traces
- [ ] zero silent task drops.

---

### [BE-FINAL-23] Multi-Tenant API Gateway with JWT Role-Based Access Control & Rate Limiting per Project

- **Tag**: `BE-FINAL-23`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `backend, advanced, production-readiness, API-Gateway, Security`
- **Target Files**: `keeper/src/apiGateway.js, keeper/src/auth.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/apiGateway.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Enterprise institutional clients require isolated API keys, project-scoped rate limits, and granular read/write permissions to integrate SoroTask into internal workflows.

#### Technical Architecture & Solution
Implement a multi-tenant API gateway with JWT authorization, HMAC request signing, and per-project usage quotas enforced via Redis sliding window token buckets.

#### Acceptance Criteria
- [ ] API keys authenticate with sub-millisecond overhead
- [ ] rate limits enforced strictly per project tier
- [ ] usage metrics scraped by Prometheus.

---

### [BE-FINAL-24] Zero-Knowledge Trusted Setup Ceremony Coordinator & ZKey Integrity Checksum Validator

- **Tag**: `BE-FINAL-24`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `zk-service, advanced, production-readiness, ZK, Security`
- **Target Files**: `zk-proof-service/lib/ceremonyCoordinator.js, zk-proof-service/index.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current zk-proof-service/lib/ceremonyCoordinator.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Using unverified or corrupt proving keys (.zkey) can compromise the privacy or soundness of all zero-knowledge task validations.

#### Technical Architecture & Solution
Develop an automated cryptographic integrity validator. At startup, audit SHA-256 checksums of all circuit proving keys against an immutable on-chain registry.

#### Acceptance Criteria
- [ ] Corrupted or tampered .zkey files rejected immediately at startup
- [ ] cryptographic verification logs emitted
- [ ] zero vulnerability to proving key tampering.

---

### [BE-FINAL-25] Automated Database Drift Detection & Dual-State Reconciliation with On-Chain Ledger States

- **Tag**: `BE-FINAL-25`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Reconciliation, Integrity`
- **Target Files**: `indexer/src/reconciliation.js, indexer/src/staleTasks.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/reconciliation.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Network reorgs, RPC timeouts, or indexer restarts can cause off-chain indexed database state to diverge from true on-chain contract state.

#### Technical Architecture & Solution
Implement an automated dual-state reconciliation worker. Continuously sample on-chain task states, detect discrepancies, and execute automated non-destructive repair jobs.

#### Acceptance Criteria
- [ ] Zero state drift between database and blockchain
- [ ] reorgs detected and corrected within 2 ledgers
- [ ] repair actions logged with audit trails.

---

### [BE-FINAL-26] Stale Task Purge & Auto-Cancel Daemon with Safe Creator Escrow Refund Tracking

- **Tag**: `BE-FINAL-26`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Maintenance, Cleanup`
- **Target Files**: `indexer/src/staleTasks.js, keeper/src/taskValidator.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/staleTasks.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Tasks whose target contracts have been destroyed or whose intervals have lapsed for over a year clutter the active index and consume keeper polling bandwidth.

#### Technical Architecture & Solution
Build an automated lifecycle auditor. Identify permanently inactive tasks, trigger contract cancellation to refund locked escrows to creators, and archive records.

#### Acceptance Criteria
- [ ] Dead tasks safely retired
- [ ] creator escrows returned
- [ ] active polling index size reduced by 25%, boosting keeper scan efficiency.

---

### [BE-FINAL-27] Cross-Chain State Observer for EVM, Cosmos, and Solana Light Client State Proof Feeds

- **Tag**: `BE-FINAL-27`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Cross-Chain, Interoperability`
- **Target Files**: `keeper/src/crossChainObserver.js, indexer/src/crossChain.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/crossChainObserver.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Executing cross-chain conditional tasks requires reliable real-time observation of foreign blockchains without relying on centralized oracle vendors.

#### Technical Architecture & Solution
Deploy multi-chain light client event listeners tracking EVM, Cosmos, and Solana finality. Construct cryptographic Merkle inclusion proofs for on-chain submission.

#### Acceptance Criteria
- [ ] Sub-second event detection across foreign chains
- [ ] cryptographic proofs generated accurately
- [ ] automated Soroban task trigger executes within 1 ledger of foreign finality.

---

### [BE-FINAL-28] Keeper Dynamic Concurrency Governor Adjusting In-Flight Executions Based on Memory/CPU Pressure

- **Tag**: `BE-FINAL-28`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Performance, Optimization`
- **Target Files**: `keeper/src/concurrency.js, keeper/src/resourceEstimator.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/concurrency.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Fixed concurrency limits cause keepers to underutilize resources during light tasks and crash with out-of-memory errors during heavy cryptographic batches.

#### Technical Architecture & Solution
Implement an adaptive PID concurrency controller. Continuously monitor Node.js event loop lag, memory RSS, and CPU utilization, dynamically scaling parallel execution workers.

#### Acceptance Criteria
- [ ] Keeper node memory remains bounded under 1.5 GB
- [ ] throughput maximizes dynamically based on host specs
- [ ] zero out-of-memory crashes.

---

### [BE-FINAL-29] Microsecond Transaction Mempool Sniffer for Front-Running & Sandwich Attack Detection

- **Tag**: `BE-FINAL-29`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, MEV, Trading`
- **Target Files**: `keeper/src/mempoolSniffer.js, keeper/src/mempool.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/mempoolSniffer.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Predatory arbitrageurs can monitor Stellar transaction queues to front-run keeper liquidation transactions, stealing execution bounties.

#### Technical Architecture & Solution
Deploy a low-latency mempool sniffer connected to Stellar Core overlay peers. Detect competing transactions in flight and trigger fee bumping (RBF) to preserve priority.

#### Acceptance Criteria
- [ ] Competing transactions detected within 15ms
- [ ] automated fee bump protects profitable liquidations
- [ ] keeper bounty retention increases by 35%.

---

### [BE-FINAL-30] Automated Chaos Engineering & Network Partition Simulation Harness for Keeper Resiliency

- **Tag**: `BE-FINAL-30`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `testing, advanced, production-readiness, Chaos-Engineering, SRE`
- **Target Files**: `keeper/src/chaosTestHarness.js, keeper/src/chaosRpcServer.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/chaosTestHarness.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Untested network edge cases (e.g. 50% packet drop, 10-second RPC latency spikes) cause unhandled promise rejections and state desynchronization in production.

#### Technical Architecture & Solution
Build an automated Chaos Engineering harness. Inject latency, drop packets, simulate RPC forks, and randomly terminate leader nodes during test runs.

#### Acceptance Criteria
- [ ] Keeper cluster survives 100% of injected chaos scenarios without data corruption
- [ ] unhandled rejections eliminated
- [ ] SRE resilience score verified.

---

### [BE-FINAL-31] Secure Webhook HMAC-SHA256 Signing & Replay Attack Defense with Nonce Windows

- **Tag**: `BE-FINAL-31`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Security, Webhooks`
- **Target Files**: `indexer/src/webhooks/dispatcher.js, indexer/src/webhookAuth.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/webhooks/dispatcher.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Unsigned webhook payloads allow man-in-the-middle attackers to spoof execution success notifications to user backends, triggering invalid off-chain operations.

#### Technical Architecture & Solution
Sign all outbound webhook requests with HMAC-SHA256 using a shared secret. Include X-SoroTask-Timestamp and X-SoroTask-Signature headers with a 5-minute validity window.

#### Acceptance Criteria
- [ ] Payload tampering mathematically detected
- [ ] replay attacks rejected by timestamp window
- [ ] client verification libraries provided in Python, Node, and Go.

---

### [BE-FINAL-32] Prometheus SLA/SLO Custom Exporter Tracking MTTR, Error Budget, and Execution Latency

- **Tag**: `BE-FINAL-32`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `monitoring, advanced, production-readiness, Metrics, SLO`
- **Target Files**: `keeper/src/sloMetrics.js, keeper/src/metrics.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/sloMetrics.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Enterprise contracts require contractual Service Level Agreements (99.99% execution reliability within 60s of trigger criteria satisfaction).

#### Technical Architecture & Solution
Develop a specialized Prometheus SLO exporter. Track Error Budget consumption, Mean Time to Recovery (MTTR), 95th/99th percentile execution delays, and keeper uptime.

#### Acceptance Criteria
- [ ] Real-time Grafana dashboard tracking SLOs
- [ ] automated alerting when Error Budget burns > 2% per hour
- [ ] compliance reports generated automatically.

---

### [BE-FINAL-33] Distributed Idempotency Key Engine with Redis TTL & Transaction Fingerprinting

- **Tag**: `BE-FINAL-33`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Idempotency, Reliability`
- **Target Files**: `keeper/src/distributedIdempotency.js, keeper/src/idempotency.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/distributedIdempotency.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Network retries on ambiguous RPC timeouts can accidentally trigger duplicate contract transactions, consuming double gas or executing tasks twice.

#### Technical Architecture & Solution
Implement distributed idempotency key management. Compute unique deterministic transaction fingerprints (hash of task ID, interval, block height, and payload).

#### Acceptance Criteria
- [ ] Duplicate transaction submissions prevented across all worker threads
- [ ] idempotent requests return original receipt
- [ ] zero accidental double-executions.

---

### [BE-FINAL-34] PostgreSQL TimescaleDB Hypertable Optimization for Microsecond Historical Execution Logs

- **Tag**: `BE-FINAL-34`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Database, Performance`
- **Target Files**: `indexer/migrations/002_timescaledb.js, indexer/src/db.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/migrations/002_timescaledb.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Querying execution history across millions of past task runs causes high index latency and slow dashboard page loads.

#### Technical Architecture & Solution
Convert execution log storage to TimescaleDB Hypertables. Implement automatic chunking, native columnstore compression, and materialized continuous aggregates for hourly metrics.

#### Acceptance Criteria
- [ ] Historical query response times drop from 2.5s to < 80ms
- [ ] database disk footprint compressed by 85%
- [ ] hourly rollup queries execute instantaneously.

---

### [BE-FINAL-35] Disaster Recovery Orchestrator with RPO < 10s and RTO < 60s Cross-Region Backup Replication

- **Tag**: `BE-FINAL-35`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `infra, advanced, production-readiness, Disaster-Recovery, Infrastructure`
- **Target Files**: `keeper/src/dr-orchestrator.js, scripts/backup/dr_failover.sh`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/dr-orchestrator.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
A regional AWS/GCP datacenter outage must not take down the SoroTask autonomous network or result in lost indexing data.

#### Technical Architecture & Solution
Build an automated Disaster Recovery orchestrator with cross-region active database replication, automated DNS failover via Cloudflare, and automated keeper cluster revival.

#### Acceptance Criteria
- [ ] Recovery Point Objective (RPO) < 10 seconds
- [ ] Recovery Time Objective (RTO) < 60 seconds
- [ ] DR drills pass with zero operator intervention.

---

### [BE-FINAL-36] Edge CDN Cache Purge Pipeline on Smart Contract Invalidation & Upgrade Events

- **Tag**: `BE-FINAL-36`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, CDN, Caching`
- **Target Files**: `indexer/src/cacheInvalidator.js, indexer/test/cacheInvalidator.test.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/cacheInvalidator.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Edge CDN proxies (Cloudflare/Fastly) caching contract ABIs and task states serve stale responses after contract upgrades or task cancellations.

#### Technical Architecture & Solution
Implement instant CDN cache purging via Cloudflare API. When the indexer detects a ContractUpgraded or TaskModified event, purge associated surrogate keys in < 150ms.

#### Acceptance Criteria
- [ ] Edge cache purge latency < 150ms globally
- [ ] stale read rate < 0.01%
- [ ] API cache hit ratio maintains > 95% on public read endpoints.

---

### [BE-FINAL-37] Automated Secret Rotation Engine for Database Passwords, RPC Tokens, and Signing Keys

- **Tag**: `BE-FINAL-37`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `security, advanced, production-readiness, Security, DevOps`
- **Target Files**: `keeper/src/secretsManager.js, keeper/src/keyRotation.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/secretsManager.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Static API keys and database credentials remaining unchanged for months violate SOC2 / ISO27001 enterprise compliance standards.

#### Technical Architecture & Solution
Implement automated credential rotation integrating AWS Secrets Manager and HashiCorp Vault. Rotate database passwords, RPC keys, and JWT secrets with zero service downtime.

#### Acceptance Criteria
- [ ] Secrets rotate automatically every 30 days
- [ ] dual-authentication windows prevent connection drops during rotation
- [ ] compliance audit reports exported.

---

### [BE-FINAL-38] Cryptographic Merkle Root Prover for Periodic Ledger Audit Trail Publishing

- **Tag**: `BE-FINAL-38`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `indexer, advanced, production-readiness, Audit, Cryptography`
- **Target Files**: `indexer/src/ledgerAuditor.js, indexer/src/merkle.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current indexer/src/ledgerAuditor.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Third-party auditors require immutable proof that historical indexed task records have not been secretly altered or deleted in the SQL database.

#### Technical Architecture & Solution
Implement a cryptographic audit logger. Construct hourly Merkle trees of all indexed transactions and publish the Merkle root hash directly onto the Stellar blockchain.

#### Acceptance Criteria
- [ ] Database integrity verifiably provable against on-chain Merkle roots
- [ ] unauthorized row modification detected immediately
- [ ] cryptographic audit tools provided.

---

### [BE-FINAL-39] Multi-Network Keeper Daemon Supporting Concurrent Mainnet, Testnet, and Futurenet Instances

- **Tag**: `BE-FINAL-39`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Architecture, Multi-Network`
- **Target Files**: `keeper/src/coordinator.js, keeper/src/config.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/coordinator.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Running separate keeper codebases for testnet and mainnet creates configuration divergence and increases operational maintenance overhead.

#### Technical Architecture & Solution
Refactor keeper coordinator to support multi-network orchestration within a single clustered daemon. Manage isolated network worker threads with independent RPC endpoints and keys.

#### Acceptance Criteria
- [ ] Single keeper cluster concurrently powers Mainnet and Testnet tasks
- [ ] network isolation prevents cross-network transaction leaks
- [ ] configuration unified in YAML.

---

### [BE-FINAL-40] High-Performance Batch Read Dispatcher for Soroban getLedgerEntries Aggregation

- **Tag**: `BE-FINAL-40`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Performance, RPC`
- **Target Files**: `keeper/src/readBatcher.js, keeper/src/poller.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/readBatcher.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Fetching task states individually via single JSON-RPC requests floods nodes and causes keepers to hit RPC rate limits rapidly.

#### Technical Architecture & Solution
Implement an intelligent RPC batching layer. Aggregate up to 100 task storage keys into a single Soroban getLedgerEntries RPC call with deduplication.

#### Acceptance Criteria
- [ ] RPC request volume reduced by 85%
- [ ] polling cycle duration drops from 1200ms to < 180ms
- [ ] CPU and network bandwidth conserved.

---

### [BE-FINAL-41] Off-Chain Condition Sandbox Runtime with WebAssembly Isolation & Fuel Metering

- **Tag**: `BE-FINAL-41`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Security, Wasm`
- **Target Files**: `keeper/src/resolverRuntime.js, keeper/src/resolver.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/resolverRuntime.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Complex custom off-chain condition resolvers submitted by users can contain infinite loops, memory leaks, or malicious exploits targeting keeper host processes.

#### Technical Architecture & Solution
Execute off-chain condition resolvers within an isolated WebAssembly sandbox (Wasmtime/V8) with strict CPU fuel metering and memory quotas (max 32 MB).

#### Acceptance Criteria
- [ ] Malicious infinite loops halted safely when fuel exhausts
- [ ] host filesystem and network access completely isolated
- [ ] resolver execution safe and deterministic.

---

### [BE-FINAL-42] Synthetic Monitoring Canary Probe Simulating Continuous End-to-End Task Cycles

- **Tag**: `BE-FINAL-42`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `monitoring, advanced, production-readiness, Canary, SRE`
- **Target Files**: `keeper/src/canaryProber.js, scripts/synthetic-monitoring.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/canaryProber.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Subtle infrastructure bugs can go undetected during quiet network hours until a real user's high-value transaction fails.

#### Technical Architecture & Solution
Deploy a synthetic canary probe running 24/7. Every 5 minutes, the canary registers a micro-task, verifies keeper pickup, asserts execution, and validates indexer ingestion.

#### Acceptance Criteria
- [ ] Automated canary detects regressions before real users are affected
- [ ] end-to-end latency graphed continuously
- [ ] instant SRE alerts on cycle failure.

---

### [BE-FINAL-43] Zero-Downtime Blue/Green Service Deployment Pipeline with Automated Canary Routing

- **Tag**: `BE-FINAL-43`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `devops, advanced, production-readiness, CI/CD, Kubernetes`
- **Target Files**: `terraform/services.tf, .github/workflows/deploy.yml`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current terraform/services.tf architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Deploying backend service updates must not disrupt active keeper polling loops or drop in-flight blockchain transactions.

#### Technical Architecture & Solution
Configure an enterprise Blue/Green deployment pipeline on Kubernetes/ECS. Gradually shift traffic (10% -> 50% -> 100%) while monitoring error telemetry, with automated rollback on anomaly.

#### Acceptance Criteria
- [ ] Zero dropped transactions during deployment
- [ ] automated rollback within 15 seconds if 5xx errors breach 0.5%
- [ ] zero downtime service updates.

---

### [BE-FINAL-44] Dynamic Gas Escrow Rebalancer Moving Liquidity Between Underfunded and Idle Tasks

- **Tag**: `BE-FINAL-44`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Escrow, Automation`
- **Target Files**: `keeper/src/reserveRebalancer.js, keeper/src/gasTracker.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/reserveRebalancer.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Users with multiple tasks frequently experience failures on high-frequency tasks while low-frequency tasks sit on surplus escrow funds.

#### Technical Architecture & Solution
Build an automated escrow rebalancer. With user pre-authorization, intelligently redistribute surplus gas balances from idle tasks to underfunded active tasks.

#### Acceptance Criteria
- [ ] Task halts due to gas depletion decrease by 75%
- [ ] rebalance transactions executed on-chain with verifiable user delegation proofs
- [ ] gas utilization optimized.

---

### [BE-FINAL-45] Byzantine Fault Detection Daemon Identifying Rogue or Censoring Keeper Nodes

- **Tag**: `BE-FINAL-45`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, Consensus, Security`
- **Target Files**: `keeper/src/consensus/byzantineDetector.js, keeper/src/p2pNetwork.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/consensus/byzantineDetector.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Colluding keepers could attempt to censor specific tasks or front-run executions without detection by standard monitors.

#### Technical Architecture & Solution
Deploy a Byzantine fault detection daemon. Analyze gossip network messages, compare execution arrival timestamps, and mathematically flag censorship or collusion patterns.

#### Acceptance Criteria
- [ ] Censorship attempts detected within 3 ledgers
- [ ] evidence compiled cryptographically for on-chain slashing submission
- [ ] network decentralization preserved.

---

### [BE-FINAL-46] Structured JSON Log Ingestion Pipeline with Sensitive PII & Secret Redaction Filters

- **Tag**: `BE-FINAL-46`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `observability, advanced, production-readiness, Logging, Security`
- **Target Files**: `keeper/src/logger.js, indexer/src/logger.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/logger.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Accidentally logging private keys, authorization tokens, or sensitive user webhook URLs into Datadog or CloudWatch creates severe compliance violations.

#### Technical Architecture & Solution
Implement high-performance regex redaction filters in the root logging pipeline. Automatically mask Stellar seed keys (S...), JWT bearer tokens, and private IP addresses.

#### Acceptance Criteria
- [ ] 100% of sensitive secrets redacted before writing to stdout/disk
- [ ] zero performance overhead (< 0.1ms per log)
- [ ] GDPR and SOC2 compliance satisfied.

---

### [BE-FINAL-47] Real-Time Prometheus Alertmanager Rules for Escrow Depletion & Consensus Drift

- **Tag**: `BE-FINAL-47`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `monitoring, advanced, production-readiness, Alerting, DevOps`
- **Target Files**: `monitoring/prometheus/alerts.yml, monitoring/alertmanager/config.yml`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current monitoring/prometheus/alerts.yml architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Missing production alert rules leaves engineering teams blind when protocol-wide escrow levels drop or keeper consensus nodes desynchronize.

#### Technical Architecture & Solution
Configure comprehensive Alertmanager rules covering: critical escrow balances, keeper consensus split-brain, RPC latency spikes, and proof queue backpressure.

#### Acceptance Criteria
- [ ] Actionable alerts route to Slack and PagerDuty with severity classification (P1/P2/P3)
- [ ] automated alert deduplication and suppression rules active.

---

### [BE-FINAL-48] Automated RPC Endpoint Benchmarking & Latency-Weighted Traffic Steering

- **Tag**: `BE-FINAL-48`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `keeper, advanced, production-readiness, RPC, Optimization`
- **Target Files**: `keeper/src/rpcBenchmark.js, keeper/src/rpcWrapper.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current keeper/src/rpcBenchmark.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Stellar RPC providers exhibit variable performance depending on regional peering and server load, causing random spikes in polling duration.

#### Technical Architecture & Solution
Build a background benchmarking daemon probing RPC latency, block synchronization delay, and error rates every 30 seconds. Steer traffic dynamically to lowest-latency endpoints.

#### Acceptance Criteria
- [ ] Average RPC response time reduced by 30%
- [ ] slow or degraded endpoints quarantined automatically
- [ ] zero disruption to keeper threads.

---

### [BE-FINAL-49] Production Load & Stress Testing Harness Validating 10,000 Concurrent Keeper Executions

- **Tag**: `BE-FINAL-49`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `testing, advanced, production-readiness, Load-Testing, Performance`
- **Target Files**: `tests/stress/loadTestHarness.js, tests/stress/scenarios.js`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current tests/stress/loadTestHarness.js architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Before opening the platform to institutional volume, the entire backend infrastructure must be validated under sustained 10,000 TPS load.

#### Technical Architecture & Solution
Develop a distributed load test harness using k6 and mock Soroban nodes. Simulate 10,000 concurrent keeper workers polling, acquiring locks, and indexing events.

#### Acceptance Criteria
- [ ] System sustains 10,000 concurrent tasks without deadlock or memory exhaustion
- [ ] 99th percentile response time stays < 200ms
- [ ] performance baseline documented.

---

### [BE-FINAL-50] Mainnet Production Deployment & Verification Runbook for Multi-Node Kubernetes Clusters

- **Tag**: `BE-FINAL-50`
- **Category**: `Backend`
- **ETA**: `3-4 Days (Sprint: Backend Production Hardening)`
- **Labels**: `infra, advanced, production-readiness, Kubernetes, Deployment`
- **Target Files**: `terraform/cluster.tf, charts/sorotask-keeper/values.yaml`

#### Compounded Sub-tasks
- [ ] **Easy: Analyze current terraform/cluster.tf architecture**
- [ ] **Medium: Implement core resilient service logic**
- [ ] **Advanced: Deploy production hardening with complete unit, integration, and stress tests**

#### Problem Statement
Deploying the final production infrastructure to Kubernetes requires a battle-tested, repeatable GitOps runbook with automated secrets injection and readiness probes.

#### Technical Architecture & Solution
Finalize production Helm charts, Terraform configurations, and Kubernetes manifests with PodDisruptionBudgets, anti-affinity rules, and sealed secrets integration.

#### Acceptance Criteria
- [ ] 1-click reproducible production deployment via GitOps
- [ ] automated health probes ensure zero-downtime rolling updates
- [ ] multi-node high availability verified.

---

## Frontend and Web3 UX Issues

### [FE-FINAL-01] Complete TypeScript Strict Mode Compliance & Elimination of Masked Build Errors

- **Tag**: `FE-FINAL-01`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, TypeScript, Code-Quality`
- **Target Files**: `frontend/tsconfig.json, frontend/next.config.ts, frontend/app/__tests__/task-sync.test.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/tsconfig.json implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
next.config.ts has typescript.ignoreBuildErrors: true, masking 51 active TypeScript compilation errors across 17 files in the repository.

#### Technical Architecture & Solution
Resolve all 51 TypeScript type errors, add explicit type annotations across tests and components, and remove ignoreBuildErrors to enforce strict type checking in CI.

#### Acceptance Criteria
- [ ] npx tsc --noEmit passes with 0 errors
- [ ] ignoreBuildErrors removed from next.config.ts
- [ ] production build compiles cleanly without type warnings.

---

### [FE-FINAL-02] Proxy Middleware Route Routing Optimization & JSON Error Response for Unauthenticated API Calls

- **Tag**: `FE-FINAL-02`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, NextJS, Auth`
- **Target Files**: `frontend/proxy.ts, frontend/src/middleware.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/proxy.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
frontend/proxy.ts redirects unauthenticated /api/* requests (such as /api/predict-task-failure) to the HTML /auth/signin page, causing client fetch parsing to crash with SyntaxError.

#### Technical Architecture & Solution
Update proxy middleware to return structured 401 Unauthorized JSON responses for API routes rather than HTML redirects, and exempt public endpoints.

#### Acceptance Criteria
- [ ] Unauthenticated API calls return clean JSON 401 status
- [ ] client fetch logic handles auth errors gracefully
- [ ] browser page routes preserve sign-in redirects.

---

### [FE-FINAL-03] Keyboard Navigation Accessibility & Fast-Typing Timeout Fix in Task Creation Tests

- **Tag**: `FE-FINAL-03`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Accessibility, Testing`
- **Target Files**: `frontend/app/__tests__/keyboard-navigation.test.tsx, frontend/app/components/TaskCreationForm.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/__tests__/keyboard-navigation.test.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
userEvent.type in keyboard-navigation.test.tsx types 56-character addresses one key at a time with artificial delay, exceeding the 5-second Jest test timeout in CI.

#### Technical Architecture & Solution
Configure userEvent.setup({ delay: null }) in tests and optimize form keyboard focus rings and ARIA accessibility labels across the task creation form.

#### Acceptance Criteria
- [ ] Keyboard navigation test suite passes in < 1.5 seconds
- [ ] form meets full keyboard accessibility standards
- [ ] screen reader labels verified.

---

### [FE-FINAL-04] Next.js 16 Viewport Metadata Migration across All 25+ Application Routes

- **Tag**: `FE-FINAL-04`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, NextJS, DX`
- **Target Files**: `frontend/app/dashboard/layout.tsx, frontend/app/keepers/page.tsx, frontend/app/marketplace/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/dashboard/layout.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Next.js outputs dozens of warnings during production build: 'Unsupported metadata themeColor is configured in metadata export. Please move it to viewport export instead.'

#### Technical Architecture & Solution
Migrate themeColor, width, initialScale, and viewport settings from metadata into dedicated export const viewport: Viewport across all 25+ app router pages.

#### Acceptance Criteria
- [ ] Production build compiles with zero themeColor warnings
- [ ] responsive viewport behavior verified across desktop, tablet, and mobile browsers.

---

### [FE-FINAL-05] Product Tour Hydration Mismatch Resolution & Persistent Onboarding State Machine

- **Tag**: `FE-FINAL-05`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, UX, Onboarding`
- **Target Files**: `frontend/src/components/ProductTour.tsx, frontend/tests/e2e/user-journeys-comprehensive.spec.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/ProductTour.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
ProductTour reads localStorage in useEffect after setting isOpen: true initially, causing hydration mismatch warnings and requiring e2e workarounds.

#### Technical Architecture & Solution
Refactor ProductTour into an explicit onboarding state machine. Prevent initial DOM render until mounted and synchronize tour completion state with user account profiles.

#### Acceptance Criteria
- [ ] Zero React hydration mismatch warnings in console
- [ ] product tour starts smoothly for new users
- [ ] e2e tests navigate all tour steps without timing hacks.

---

### [FE-FINAL-06] Real-Time Interactive DAG Task Dependency Flow Visualizer with ReactFlow & Dagre Auto-Layout

- **Tag**: `FE-FINAL-06`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Data-Viz, ReactFlow`
- **Target Files**: `frontend/src/components/TaskDependencyGraph.tsx, frontend/app/graph-demo/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/TaskDependencyGraph.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Visualizing complex multi-stage task pipelines in flat lists fails to convey execution dependencies, blocking parent/child status, or failure propagation.

#### Technical Architecture & Solution
Construct an interactive Directed Acyclic Graph (DAG) visualizer using ReactFlow and Dagre. Render nodes with real-time execution states, live animated data edges, and pan/zoom controls.

#### Acceptance Criteria
- [ ] DAG graph renders 100+ nodes smoothly at 60 FPS
- [ ] dependency cycles highlighted in red
- [ ] clicking a node inspects detailed execution history.

---

### [FE-FINAL-07] WebAuthn / Passkey Biometric Signature Integration for Hardware-Secured Task Authorization

- **Tag**: `FE-FINAL-07`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, WebAuthn, Security`
- **Target Files**: `frontend/hooks/useWebAuthn.ts, frontend/src/lib/auth/PasskeyProvider.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/hooks/useWebAuthn.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Relying solely on browser extension wallets limits mobile onboarding and exposes users to browser extension malware or clipboard hijacking.

#### Technical Architecture & Solution
Integrate FIDO2 / WebAuthn passkey authentication. Allow users to register FaceID / TouchID biometric keys for approving task creation and emergency pause operations.

#### Acceptance Criteria
- [ ] Biometric passkeys authenticate transactions seamlessly across iOS and Android
- [ ] passkey credentials encrypted locally
- [ ] fallback to Freighter supported.

---

### [FE-FINAL-08] Multi-Wallet Connection Hub Supporting Freighter, xBull, Albedo, Lobstr, and Ledger Hardware

- **Tag**: `FE-FINAL-08`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Web3, Wallet`
- **Target Files**: `frontend/app/context/WalletContext.tsx, frontend/app/lib/hardwareWallet.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/context/WalletContext.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Supporting only Freighter excludes users who hold funds on mobile wallets (Lobstr, xBull) or require institutional hardware security (Ledger).

#### Technical Architecture & Solution
Build a unified multi-wallet connection modal. Integrate Stellar Wallets Kit supporting Freighter, xBull, Albedo, Lobstr WalletConnect, and direct USB/Bluetooth Ledger devices.

#### Acceptance Criteria
- [ ] Seamless wallet switching between 5+ Stellar wallet providers
- [ ] hardware wallet transactions sign via APDU commands
- [ ] persistent session reconnection.

---

### [FE-FINAL-09] Enterprise Role-Based Access Control (RBAC) Dashboard with Granular Permission Delegation

- **Tag**: `FE-FINAL-09`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, RBAC, Enterprise`
- **Target Files**: `frontend/app/settings/rbac/page.tsx, frontend/src/lib/rbac/engine.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/settings/rbac/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Enterprise teams sharing a multi-sig account cannot delegate task creation or gas deposit rights to junior developers without granting full admin permissions.

#### Technical Architecture & Solution
Build a visual RBAC administration dashboard. Account owners can invite team members, assign predefined roles (Operator, Auditor, Admin), and configure custom permission policies.

#### Acceptance Criteria
- [ ] Granular permissions enforced client-side and verified against on-chain RBAC contracts
- [ ] audit log records every permission modification
- [ ] team invites functional.

---

### [FE-FINAL-10] Real-Time System Health & Keeper Matrix Status Dashboard with Live WebSocket Updates

- **Tag**: `FE-FINAL-10`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Dashboard, Observability`
- **Target Files**: `frontend/app/status/page.tsx, frontend/components/keeper/KeeperHealthIndicator.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/status/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users cannot see whether the decentralized keeper network is actively online, creating anxiety over whether scheduled tasks will execute on time.

#### Technical Architecture & Solution
Develop a real-time Keeper Network Status dashboard. Stream live ping latency, active keeper node counts, recent block throughput, and network health scores via WebSockets.

#### Acceptance Criteria
- [ ] Dashboard updates live without page refreshes
- [ ] latency matrix visualizes geographical health
- [ ] degraded keeper warnings trigger proactively.

---

### [FE-FINAL-11] In-Browser Client-Side Zero-Knowledge Groth16 Proof Generation with Web Workers & SnarkJS

- **Tag**: `FE-FINAL-11`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, ZK, WebWorkers`
- **Target Files**: `frontend/src/lib/zk-proof/browser-prover.ts, frontend/src/lib/zk-proof/zkProverWorker.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/zk-proof/browser-prover.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Sending private task condition parameters to a server for ZK proof generation leaks confidential data and defeats the purpose of zero-knowledge privacy.

#### Technical Architecture & Solution
Implement in-browser client-side zk-SNARK witness calculation and Groth16 proof generation using SnarkJS inside dedicated non-blocking Web Workers.

#### Acceptance Criteria
- [ ] Proofs generate locally in < 3 seconds without freezing the UI thread
- [ ] zero confidential parameters leave the user device
- [ ] proofs verify on-chain.

---

### [FE-FINAL-12] Predictive Task Execution Failure Diagnostic Panel with Machine Learning Confidence Scoring

- **Tag**: `FE-FINAL-12`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, AI, UX`
- **Target Files**: `frontend/app/api/predict-task-failure/route.ts, frontend/src/components/predictive-prefetch/PredictionCard.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/api/predict-task-failure/route.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users only discover their task failed after the execution reverts, wasting gas and delaying critical time-sensitive DeFi operations.

#### Technical Architecture & Solution
Integrate an automated pre-execution diagnostic panel. Query the ML failure prediction model to analyze gas limits, target contract state, and pool liquidity before scheduling.

#### Acceptance Criteria
- [ ] Confidence score and risk factors displayed before submission
- [ ] high-risk warnings advise creators to increase gas or adjust parameters
- [ ] failure rates drop by 60%.

---

### [FE-FINAL-13] Dynamic Gas Optimization & Escrow Refill Calculator with Interactive Sliders & Historical Estimations

- **Tag**: `FE-FINAL-13`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Gas, Calculators`
- **Target Files**: `frontend/app/gas-optimization/page.tsx, frontend/components/gas/GasVaultManager.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/gas-optimization/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Creators struggle to estimate how much XLM or USDC escrow is needed to keep a recurring task running for 30, 90, or 365 days.

#### Technical Architecture & Solution
Build an interactive gas budgeting calculator. Users select intervals (e.g. hourly) and target contract complexity; the engine estimates total gas costs based on 30-day historical fees.

#### Acceptance Criteria
- [ ] Interactive sliders project runway accurately
- [ ] 1-click batch deposit tops off multiple tasks
- [ ] automated email/push notifications trigger at 10% gas runway.

---

### [FE-FINAL-14] Full Internationalization (i18n) Architecture Supporting 8 Languages with RTL Layout Support

- **Tag**: `FE-FINAL-14`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, i18n, Accessibility`
- **Target Files**: `frontend/i18n/request.ts, frontend/src/lib/i18n/translations.test.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/i18n/request.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Global Stellar adoption requires localization across major regional markets (Spanish, Portuguese, Chinese, Japanese, Korean, Arabic, French, English).

#### Technical Architecture & Solution
Implement next-intl localization with type-safe message schemas, dynamic locale routing, and full Right-to-Left (RTL) layout switching for Arabic.

#### Acceptance Criteria
- [ ] 8 languages fully translated and verified
- [ ] RTL mirroring works seamlessly across all components
- [ ] language switcher persists user preferences.

---

### [FE-FINAL-15] High-Performance Virtualized Large Task Table Supporting 100,000+ Items with TanStack Virtual

- **Tag**: `FE-FINAL-15`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Performance, Virtualization`
- **Target Files**: `frontend/src/lib/virtualization/largeListDataPipeline.ts, frontend/app/tasks/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/virtualization/largeListDataPipeline.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Enterprise institutional accounts with thousands of automated tasks experience severe browser DOM lag when viewing the main task management table.

#### Technical Architecture & Solution
Implement TanStack Virtual windowing for task lists and audit logs. Render only DOM elements in the active viewport with dynamic row height calculation.

#### Acceptance Criteria
- [ ] Table scrolls smoothly at 60 FPS with 100,000 tasks loaded
- [ ] memory footprint stays < 60 MB
- [ ] instant column sorting, filtering, and bulk actions.

---

### [FE-FINAL-16] Offline-First Local State Synchronization with IndexedDB, CRDTs, and Background Sync

- **Tag**: `FE-FINAL-16`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, PWA, Offline`
- **Target Files**: `frontend/app/offline-demo/page.tsx, frontend/src/lib/collaborative/crdtDocumentManager.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/offline-demo/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Spotty mobile network connectivity causes task creation form submissions and edits to fail silently or lose input data.

#### Technical Architecture & Solution
Build an offline-first client architecture using IndexedDB and Service Worker Background Sync. Draft tasks and edits queue locally and synchronize upon reconnecting.

#### Acceptance Criteria
- [ ] Users can create and edit tasks with zero network connection
- [ ] optimistic UI reflects changes immediately
- [ ] automated sync resolves conflicts via CRDTs.

---

### [FE-FINAL-17] Interactive Cron Scheduler & Natural Language Recurrence Builder with Visual Calendar Preview

- **Tag**: `FE-FINAL-17`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, UX, Components`
- **Target Files**: `frontend/src/components/CronScheduler.tsx, frontend/app/CALENDAR_FEATURE.md`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/CronScheduler.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Writing standard 5-part cron syntax (*/15 * * * *) is error-prone for non-technical users, leading to tasks running at unintended times.

#### Technical Architecture & Solution
Develop a visual cron expression builder with natural language presets ('Every Monday at 9:00 AM') and an interactive calendar previewing the next 10 execution dates.

#### Acceptance Criteria
- [ ] Natural language input translates to valid cron syntax
- [ ] calendar preview renders upcoming execution timestamps accurately
- [ ] human error eliminated.

---

### [FE-FINAL-18] Token Allowance Risk Auditor with Batch Revoke & High-Risk Unlimited Approval Warnings

- **Tag**: `FE-FINAL-18`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Security, Tokens`
- **Target Files**: `frontend/app/admin/audit/page.tsx, frontend/src/lib/auditLedger.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/admin/audit/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users often leave unlimited token allowances approved to third-party DeFi contracts, creating severe vulnerability if those contracts suffer exploits.

#### Technical Architecture & Solution
Build a dedicated Token Allowance Auditor. Scan user account trustlines and contract allowances, highlight risky unlimited approvals, and provide a 1-click batch revoke tool.

#### Acceptance Criteria
- [ ] All active token allowances cataloged with risk badges
- [ ] 1-click batch transaction revokes dangerous permissions
- [ ] security posture score displayed.

---

### [FE-FINAL-19] Real-Time Mempool Transaction Visualizer & MEV Sandwich Attack Diagnostic Monitor

- **Tag**: `FE-FINAL-19`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, MEV, Data-Viz`
- **Target Files**: `frontend/app/app/__tests__/MempoolVisualizer.test.tsx, frontend/src/components/MempoolInspector.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/app/__tests__/MempoolVisualizer.test.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users have zero visibility into whether their automated DEX swaps are being sandwiched or front-run by predatory MEV bots in the transaction queue.

#### Technical Architecture & Solution
Develop a real-time 3D/2D Mempool Visualizer using Three.js / Canvas. Visualize incoming transactions, highlight competing gas fees, and flag sandwiching patterns.

#### Acceptance Criteria
- [ ] Live mempool stream renders transactions with sub-second latency
- [ ] MEV attack warnings alert creators to adjust slippage
- [ ] interactive block inspection.

---

### [FE-FINAL-20] Comprehensive WCAG 2.1 AAA Accessibility Audit, High-Contrast Themes, and Screen Reader Optimization

- **Tag**: `FE-FINAL-20`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Accessibility, Design`
- **Target Files**: `frontend/components/accessibility/Accessibility.tsx, frontend/app/theme/__tests__/themeContrast.test.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/components/accessibility/Accessibility.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Accessibility barriers prevent visually impaired or motor-disabled users from navigating task management interfaces and executing transactions.

#### Technical Architecture & Solution
Conduct a comprehensive WCAG 2.1 AAA accessibility refactor. Enforce 7:1 color contrast ratios, full keyboard tab index traversal, and complete aria-live regions.

#### Acceptance Criteria
- [ ] 100% score on automated Lighthouse and axe-core accessibility audits
- [ ] full screen reader (NVDA/VoiceOver) compatibility
- [ ] high-contrast toggle supported.

---

### [FE-FINAL-21] Dark/Light/OLED Theme System with Zero Flash of Unstyled Content (FOUC) and Color Contrast Validation

- **Tag**: `FE-FINAL-21`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, UI/UX, TailwindCSS`
- **Target Files**: `frontend/tailwind.config.js, frontend/app/layout.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/tailwind.config.js implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Theme switching often causes an annoying white flash of unstyled content (FOUC) during Next.js client hydration on dark mode browsers.

#### Technical Architecture & Solution
Implement a seamless theme engine using next-themes with inline script blocking. Add a specialized pure-black OLED mode for mobile battery conservation.

#### Acceptance Criteria
- [ ] Zero FOUC on page load across all themes
- [ ] OLED mode provides true #000000 blacks
- [ ] color tokens validate against WCAG AAA contrast guidelines.

---

### [FE-FINAL-22] Web3 Phishing Defense & Malicious Target Contract Simulation Warnings

- **Tag**: `FE-FINAL-22`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Security, Phishing`
- **Target Files**: `frontend/src/lib/security/phishingDefense.ts, frontend/app/utils/contractSanitizer.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/security/phishingDefense.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users can be tricked by malicious actors into scheduling automations targeting drainer contracts that steal account lumens upon invocation.

#### Technical Architecture & Solution
Integrate an automated security pre-flight scanner. Cross-reference target contract addresses against known phishing databases and simulate execution traces.

#### Acceptance Criteria
- [ ] Suspicious or unverified contracts display prominent danger warnings
- [ ] simulation warns if contract attempts unexpected balance transfers
- [ ] user funds protected.

---

### [FE-FINAL-23] Collaborative Task Template Marketplace with Community Rating, Forking, and 1-Click Deployment

- **Tag**: `FE-FINAL-23`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Marketplace, Templates`
- **Target Files**: `frontend/app/marketplace/templates/page.tsx, frontend/src/lib/templates.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/marketplace/templates/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Developers must write complex configuration parameters from scratch for common automation patterns (DCA, liquidity rebalancing, trailing stops).

#### Technical Architecture & Solution
Create a decentralized Task Template Marketplace. Users can publish, discover, rate, fork, and 1-click deploy verified automation blueprints.

#### Acceptance Criteria
- [ ] Marketplace features 20+ verified production templates
- [ ] 1-click deployment auto-fills parameters
- [ ] community upvoting and reputation verification.

---

### [FE-FINAL-24] Interactive Yield Farming & Liquidity Compounding Simulator with APY Projections

- **Tag**: `FE-FINAL-24`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, DeFi, Calculators`
- **Target Files**: `frontend/app/yield-calculator/page.tsx, frontend/src/components/YieldCalculator.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/yield-calculator/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
DeFi users cannot easily forecast the net compound interest of automating daily or weekly reinvestments versus gas expenditure costs.

#### Technical Architecture & Solution
Build an interactive compound yield simulator. Calculate projected APY based on harvest frequency, gas costs, and principal size with interactive Recharts graphs.

#### Acceptance Criteria
- [ ] Accurate compounding mathematical model factoring in gas drag
- [ ] visual sliders compare daily vs weekly vs monthly returns
- [ ] 1-click automated task setup.

---

### [FE-FINAL-25] Client-Side End-to-End Encryption Key Manager for Sensitive Task Payloads and Webhooks

- **Tag**: `FE-FINAL-25`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Encryption, Security`
- **Target Files**: `frontend/src/lib/encryption/EncryptionKeyManager.ts, frontend/src/hooks/useEncryptionKeyManager.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/encryption/EncryptionKeyManager.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Submitting private task parameters or webhook secrets in plaintext allows malicious relayers or database operators to inspect sensitive user instructions.

#### Technical Architecture & Solution
Implement client-side Web Crypto API AES-GCM encryption. Encrypt task arguments and webhook endpoints with creator-derived keys before transmitting to backend or contract.

#### Acceptance Criteria
- [ ] All payload data encrypted prior to network transmission
- [ ] private keys remain strictly client-side
- [ ] zero plaintext exposure in indexer database.

---

### [FE-FINAL-26] Global Command Palette (Cmd+K / Ctrl+K) with Fuzzy Search & Deep Keyboard Shortcuts

- **Tag**: `FE-FINAL-26`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, UX, Productivity`
- **Target Files**: `frontend/src/lib/command-palette/fuzzy.ts, frontend/components/CommandPalette.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/command-palette/fuzzy.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Power users navigating complex multi-page enterprise dashboards lose time clicking through hierarchical menus to find specific tasks or settings.

#### Technical Architecture & Solution
Deploy a global keyboard-first Command Palette (Cmd+K). Support fuzzy searching across tasks, keepers, documentation, templates, and quick actions.

#### Acceptance Criteria
- [ ] Sub-millisecond fuzzy search across 10,000 items
- [ ] intuitive keyboard navigation (arrows, Enter, Esc)
- [ ] power user shortcuts accelerate workflows.

---

### [FE-FINAL-27] Cross-Chain Automation Bridge Interface for Initiating EVM-to-Soroban Triggered Workflows

- **Tag**: `FE-FINAL-27`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Cross-Chain, Web3`
- **Target Files**: `frontend/app/cross-chain/page.tsx, frontend/src/components/CrossChainBridgeModal.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/cross-chain/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users managing multi-chain liquidity have no unified interface to configure an automation that reacts to an Ethereum or Polygon event and executes on Soroban.

#### Technical Architecture & Solution
Build a dedicated Cross-Chain Automation bridge interface. Connect both MetaMask and Freighter simultaneously to configure verified cross-chain trigger conditions.

#### Acceptance Criteria
- [ ] Dual-wallet connection state managed seamlessly
- [ ] cross-chain Merkle proof status tracked live
- [ ] user guided through multi-chain setup in 3 simple steps.

---

### [FE-FINAL-28] Real-Time Microsecond Execution Trace Inspector with Step-by-Step StepResult Diagnostics

- **Tag**: `FE-FINAL-28`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Debugging, Observability`
- **Target Files**: `frontend/app/tracing/page.tsx, frontend/src/components/ExecutionTraceTimeline.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/tracing/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
When an execution reverts, users need to inspect exactly which step failed (Auth, Interval, Dependency, Resolver, TargetCall) without reading raw XDR.

#### Technical Architecture & Solution
Develop a visual Execution Trace Inspector. Render the chronological sequence of ExecutionStepRecords with microsecond timestamps, status badges, and decoded return data.

#### Acceptance Criteria
- [ ] Decodes raw contract event logs into human-readable steps
- [ ] highlights exact point of failure with actionable remediation advice
- [ ] 1-click copy for support.

---

### [FE-FINAL-29] Dynamic Form Auto-Validation Engine with Zod Schemas & Live Soroban Contract ABI Inspection

- **Tag**: `FE-FINAL-29`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Forms, Validation`
- **Target Files**: `frontend/app/utils/formValidation/useFormValidation.ts, frontend/src/lib/abi-form.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/utils/formValidation/useFormValidation.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Entering invalid method arguments when creating a contract automation causes on-chain transactions to fail during execution, wasting creator gas.

#### Technical Architecture & Solution
Build an automated form generator that fetches contract WASM ABI via backend-abi-registry, parses parameter types (Symbol, Address, u64, Vec), and generates real-time Zod validations.

#### Acceptance Criteria
- [ ] Form auto-generates input fields matching contract function signatures
- [ ] live validation prevents type mismatch errors
- [ ] supports complex structs and arrays.

---

### [FE-FINAL-30] Automated Transaction Pre-Flight Simulation & Detailed Gas/Resource Breakdown Card

- **Tag**: `FE-FINAL-30`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Simulation, Gas`
- **Target Files**: `frontend/hooks/useTransactionSimulation.ts, frontend/src/components/SimulationCard.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/hooks/useTransactionSimulation.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users are hesitant to submit complex automation configurations without knowing the exact initial gas deposit, CPU instructions, and storage fee requirements.

#### Technical Architecture & Solution
Implement automatic pre-flight transaction simulation using Soroban RPC simulateTransaction. Display a resource breakdown card before wallet confirmation.

#### Acceptance Criteria
- [ ] Simulation predicts exact CPU instructions, RAM footprint, and minimum gas requirement
- [ ] warns user if wallet balance is insufficient
- [ ] prevents failed transactions.

---

### [FE-FINAL-31] Staking Vault Management Interface with Dynamic APR, Lockup Multipliers, and Reward Claiming

- **Tag**: `FE-FINAL-31`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Staking, DeFi`
- **Target Files**: `frontend/app/tokenomics/page.tsx, frontend/src/components/RewardClaimModal.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/tokenomics/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Token holders wishing to stake SoroTask governance tokens and earn execution protocol fee shares lack an intuitive portal to manage deposits and lockups.

#### Technical Architecture & Solution
Construct a comprehensive Staking Vault interface. Visualize current staking APR, calculate lockup duration multipliers (30, 90, 365 days), and claim rewards in 1 click.

#### Acceptance Criteria
- [ ] Real-time APR calculations updated from smart contract state
- [ ] interactive lockup slider
- [ ] 1-click compound rewards
- [ ] unstaking timelock tracker.

---

### [FE-FINAL-32] Web3 Social Profile Linking (Farcaster, Lens, GitHub) for Verified Protocol Keepers

- **Tag**: `FE-FINAL-32`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Identity, Social`
- **Target Files**: `frontend/src/lib/auth/IdentityManager.ts, frontend/app/keepers/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/auth/IdentityManager.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Keepers operate as anonymous addresses, making it difficult for institutional clients to establish trust and assign sensitive execution tasks.

#### Technical Architecture & Solution
Integrate Web3 social identity resolution (Farcaster, Lens, ENS/Stellar WebAuth, GitHub). Keepers can link verified identities to their on-chain address.

#### Acceptance Criteria
- [ ] Verified social badges displayed on keeper leaderboard
- [ ] cryptographic signature proves identity ownership
- [ ] builds trust in decentralized network.

---

### [FE-FINAL-33] Automated Sentry Client/Server Error Scrubber Redacting Private Keys & Seed Phrases

- **Tag**: `FE-FINAL-33`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Security, Sentry`
- **Target Files**: `frontend/sentry.client.config.ts, frontend/src/lib/observability/scrubber.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/sentry.client.config.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Unhandled exceptions during wallet connection or transaction signing risk leaking sensitive private keys, seed phrases, or authorization tokens to Sentry logs.

#### Technical Architecture & Solution
Implement strict client-side PII and key scrubbing in Sentry beforeSend hooks. Automatically redact 56-character Stellar secret keys (S...) and mnemonic seed words.

#### Acceptance Criteria
- [ ] Zero private keys or seed phrases transmitted to Sentry
- [ ] production telemetry remains clean and compliant
- [ ] automated error alerts trigger reliably.

---

### [FE-FINAL-34] Rich-Text Task Description Editor with Markdown, Code Highlighting, and LaTeX Math Formulas

- **Tag**: `FE-FINAL-34`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Editor, UI`
- **Target Files**: `frontend/src/components/RichTextEditor.tsx, frontend/src/components/TaskWorkspace.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/RichTextEditor.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Plain text description fields cannot document complex mathematical formulas, algorithmic trading strategies, or code snippets needed for collaborative tasks.

#### Technical Architecture & Solution
Integrate a rich-text Tiptap editor with Markdown shortcuts, syntax-highlighted code blocks, and KaTeX LaTeX math equation rendering.

#### Acceptance Criteria
- [ ] Rich-text editor renders clean markdown and math formulas
- [ ] sanitized with DOMPurify against XSS attacks
- [ ] exports clean JSON to task metadata.

---

### [FE-FINAL-35] Real-Time Multi-Currency Valuation Switcher (XLM, USDC, EURC, BTC, ETH) via Live Stellar DEX Oracles

- **Tag**: `FE-FINAL-35`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Currency, i18n`
- **Target Files**: `frontend/src/lib/tokenAmounts.ts, frontend/app/components/CurrencySwitcher.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/tokenAmounts.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Displaying escrow and bounty values solely in raw stroops or lumens confuses international enterprise users operating in USD or EUR denominations.

#### Technical Architecture & Solution
Build a global currency conversion switcher. Fetch live Stellar DEX and oracle rates to display all gas, fee, and escrow values in XLM, USDC, EURC, BTC, or ETH.

#### Acceptance Criteria
- [ ] 1-click currency switching applies across entire dashboard
- [ ] live prices cache in SWR with 30s TTL
- [ ] formatters respect regional currency conventions.

---

### [FE-FINAL-36] Decentralized Notification Center with Web Push, Email, Discord, and Telegram Integration

- **Tag**: `FE-FINAL-36`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Notifications, PWA`
- **Target Files**: `frontend/src/lib/notification-secrets.ts, frontend/components/NotificationCenter.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/notification-secrets.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users closing their browser tabs miss urgent notifications when task escrows run low or when critical liquidations fail.

#### Technical Architecture & Solution
Develop a multi-channel Notification Center. Support browser Web Push (Service Worker), Telegram bot alerts, Discord webhooks, and transactional emails.

#### Acceptance Criteria
- [ ] Web Push alerts deliver even when browser is closed
- [ ] Telegram/Discord webhooks authenticate securely
- [ ] granular preference toggles per event type.

---

### [FE-FINAL-37] Audit Trail & Governance Proposal Voting Interface with Real-Time Vote Tallies and Quorum Bars

- **Tag**: `FE-FINAL-37`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Governance, Voting`
- **Target Files**: `frontend/app/components/AuditLogImmutableView.tsx, frontend/app/governance/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/components/AuditLogImmutableView.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
DAO members need an intuitive, transparent interface to inspect parameter change proposals, cast quadratic votes, and monitor quorum progress.

#### Technical Architecture & Solution
Build a decentralized Governance Portal. Display active proposals, calculate quadratic voting weight from wallet stake, and render live quorum progress bars.

#### Acceptance Criteria
- [ ] Real-time vote counting powered by indexer GraphQL
- [ ] quadratic voting cost calculator
- [ ] 1-click vote signing with Freighter wallet.

---

### [FE-FINAL-38] Split-Pane IDE & Smart Contract ABI Testing Sandbox with In-Browser Invocation

- **Tag**: `FE-FINAL-38`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Developer-Tools, IDE`
- **Target Files**: `frontend/app/sandbox/page.tsx, frontend/SPLIT_PANE_IMPLEMENTATION.md`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/sandbox/page.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Developers need an integrated sandbox to test condition resolvers and inspect contract responses before spending real mainnet lumens on automation tasks.

#### Technical Architecture & Solution
Construct a split-pane developer sandbox with Monaco code editor, interactive parameter inputs, and simulated in-browser contract invocation.

#### Acceptance Criteria
- [ ] Split-pane layout with smooth drag resizing
- [ ] simulated execution returns live logs and return values
- [ ] 1-click export to production task creation.

---

### [FE-FINAL-39] Micro-Frontend Plugin Architecture Allowing 3rd-Party Custom Extension Panels via Sandboxed Iframes

- **Tag**: `FE-FINAL-39`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Plugins, Architecture`
- **Target Files**: `frontend/src/lib/plugins/pluginRuntime.ts, frontend/src/lib/plugins/registry.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/plugins/pluginRuntime.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Third-party DeFi protocols (e.g. Blend, Soroswap) want custom dashboard panels inside SoroTask without requiring core repository pull requests.

#### Technical Architecture & Solution
Implement a secure micro-frontend plugin runtime. Render third-party extensions in sandboxed iframes communicating via postMessage with strict origin whitelisting.

#### Acceptance Criteria
- [ ] Content-Security-Policy restricts plugin iframe permissions
- [ ] postMessage API typed and validated
- [ ] verified plugins installable from marketplace.

---

### [FE-FINAL-40] Mobile Native PWA Optimization with Offline Service Worker, Install Prompts, and Touch Gestures

- **Tag**: `FE-FINAL-40`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, PWA, Mobile`
- **Target Files**: `frontend/public/manifest.json, frontend/src/sw.js`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/public/manifest.json implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Mobile web users experience browser chrome clutter and lack native push notifications or haptic feedback when managing tasks on phones.

#### Technical Architecture & Solution
Optimize SoroTask as an installable Progressive Web App (PWA). Configure standalone display, custom splash screens, touch gestures, and home screen install banners.

#### Acceptance Criteria
- [ ] Lighthouse PWA audit score 100%
- [ ] smooth 60 FPS mobile touch interactions
- [ ] installable seamlessly on iOS Safari and Android Chrome.

---

### [FE-FINAL-41] Dynamic Asset Portfolio Allocation Chart with Interactive Donut Visualizations via Recharts

- **Tag**: `FE-FINAL-41`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Data-Viz, Recharts`
- **Target Files**: `frontend/src/components/PortfolioAllocationChart.tsx, frontend/app/dashboard/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/PortfolioAllocationChart.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Users managing diverse escrow portfolios across dozens of tokens cannot quickly assess their capital distribution or risk exposure.

#### Technical Architecture & Solution
Build an interactive Portfolio Allocation donut chart using Recharts. Display percentage breakdowns by token, active versus idle capital, and historical balance trends.

#### Acceptance Criteria
- [ ] Smooth SVG animation transitions
- [ ] interactive hover tooltips with USD valuations
- [ ] accessible color palette for color-blind users.

---

### [FE-FINAL-42] Comprehensive E2E Playwright Suite Covering All User Journeys on Desktop and Mobile Browsers

- **Tag**: `FE-FINAL-42`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, E2E, Testing`
- **Target Files**: `frontend/tests/e2e/user-journeys-comprehensive.spec.ts, frontend/playwright.config.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/tests/e2e/user-journeys-comprehensive.spec.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Releasing updates without full end-to-end regression testing risks shipping broken wallet connection flows or UI crashes to production.

#### Technical Architecture & Solution
Expand Playwright E2E suite to cover 10 comprehensive user journeys across Desktop Chrome, Firefox, WebKit, Mobile Chrome, and Mobile Safari.

#### Acceptance Criteria
- [ ] All 60 E2E test permutations pass in CI in < 3 minutes
- [ ] automated video recording and visual diffing on failure
- [ ] zero flaky tests.

---

### [FE-FINAL-43] Zero-Data-Leak Privacy Guard Masking Sensitive Financial Metrics on Public Screen Shares

- **Tag**: `FE-FINAL-43`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Privacy, Security`
- **Target Files**: `frontend/src/components/PrivacyMaskToggle.tsx, frontend/app/dashboard/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/PrivacyMaskToggle.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Traders and institutional operators live-streaming or sharing screens frequently leak private account balances, contract addresses, and execution profits.

#### Technical Architecture & Solution
Implement a global Privacy Mask mode (quick toggle via Shift+P). Instantly blur or mask all token balances, addresses, and transaction amounts across all pages.

#### Acceptance Criteria
- [ ] Global keyboard shortcut (Shift+P) toggles privacy mask in < 16ms
- [ ] persistent preference saved in localStorage
- [ ] protects user confidentiality during demos.

---

### [FE-FINAL-44] Real-Time Collaborative Document Workspace for Multi-Sig Teams using Yjs and WebSockets

- **Tag**: `FE-FINAL-44`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, CRDT, Collaboration`
- **Target Files**: `frontend/src/lib/collaborative/crdtDocumentManager.ts, frontend/src/components/CollaborativeWorkspace.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/collaborative/crdtDocumentManager.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Multi-sig team members editing complex automation parameters simultaneously overwrite each other's changes without real-time synchronization.

#### Technical Architecture & Solution
Build a collaborative workspace powered by Yjs Conflict-Free Replicated Data Types (CRDTs) over WebSockets. Render live multi-user cursor presences and shared drafting.

#### Acceptance Criteria
- [ ] Zero edit collision or data loss during concurrent multi-user editing
- [ ] live user presence avatars
- [ ] instant peer state sync.

---

### [FE-FINAL-45] Voice-Activated Natural Language Task Creation Assistant with Web Speech API

- **Tag**: `FE-FINAL-45`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, AI, Accessibility`
- **Target Files**: `frontend/src/components/VoiceAssistant.tsx, frontend/app/tasks/create/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/components/VoiceAssistant.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Typing complex parameters into multi-field forms on mobile devices is tedious and inaccessible for users with physical impairments.

#### Technical Architecture & Solution
Integrate a voice-activated task creation assistant using the Web Speech API. Transcribe speech, extract structured task parameters with client-side NLP, and auto-populate forms.

#### Acceptance Criteria
- [ ] Voice commands auto-populate contract address, method, and interval
- [ ] confirmation modal ensures user review before signing
- [ ] accessible for hands-free operation.

---

### [FE-FINAL-46] Client-Side Network Drop Recovery & Optimistic State Reconciliation with Rollback Banners

- **Tag**: `FE-FINAL-46`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Resilience, UX`
- **Target Files**: `frontend/src/lib/sync/networkMonitor.ts, frontend/components/NetworkStatusBanner.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/sync/networkMonitor.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Sudden internet disconnects while submitting transactions leave users in limbo without knowing whether their transaction went through or failed.

#### Technical Architecture & Solution
Build an intelligent network resilience engine. Monitor online/offline events, queue pending mutations, ping RPC health, and display clear rollback banners on failure.

#### Acceptance Criteria
- [ ] Clean visual indicator on network loss
- [ ] automatic retry when connection restores
- [ ] zero corrupted UI state on failed transactions.

---

### [FE-FINAL-47] Core Web Vitals Optimization Guaranteeing LCP < 1.2s, INP < 50ms, and CLS < 0.01

- **Tag**: `FE-FINAL-47`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Performance, Web-Vitals`
- **Target Files**: `frontend/src/lib/frontend-performance.ts, frontend/next.config.ts`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/src/lib/frontend-performance.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Slow initial page loads and layout shifts hurt conversion rates, search engine rankings, and mobile user retention.

#### Technical Architecture & Solution
Optimize Next.js assets: configure Next/Image priority loading, code-split heavy charting and editor libraries, inline critical CSS, and preconnect to Stellar RPCs.

#### Acceptance Criteria
- [ ] Lighthouse Performance score > 98
- [ ] Largest Contentful Paint (LCP) < 1.2s
- [ ] Interaction to Next Paint (INP) < 50ms
- [ ] Cumulative Layout Shift (CLS) = 0.

---

### [FE-FINAL-48] Storybook Component Design System Documentation & Visual Regression Testing via Chromatic

- **Tag**: `FE-FINAL-48`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Storybook, Design-System`
- **Target Files**: `frontend/.storybook/main.ts, frontend/src/components/design-system/`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/.storybook/main.ts implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Inconsistent component styles, broken hover states, and accessibility regressions slip into releases without an isolated UI component design system.

#### Technical Architecture & Solution
Construct comprehensive Storybook 8 documentation for all UI design tokens, buttons, modals, cards, and tables. Automate visual regression testing in CI via Chromatic.

#### Acceptance Criteria
- [ ] 100% of core components documented in Storybook
- [ ] visual regression tests catch unintended CSS changes on PRs
- [ ] design token documentation published.

---

### [FE-FINAL-49] Dynamic OG Image Generation & Social Meta Tag Generation for Public Task Sharing

- **Tag**: `FE-FINAL-49`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, SEO, OpenGraph`
- **Target Files**: `frontend/app/api/og/route.tsx, frontend/app/tasks/[id]/page.tsx`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/app/api/og/route.tsx implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Sharing task or template links on Twitter/X, Discord, or Telegram renders generic fallback previews instead of informative rich preview cards.

#### Technical Architecture & Solution
Implement dynamic edge OpenGraph image generation with @vercel/og. Render live task status, execution count, target contract address, and SoroTask branding.

#### Acceptance Criteria
- [ ] Rich preview cards generate dynamically in < 200ms
- [ ] social links display live task metrics
- [ ] boosts protocol viral visibility on social media.

---

### [FE-FINAL-50] Production Global Edge Deployment Pipeline on Vercel / Cloudflare with Automated Canary Smoke Tests

- **Tag**: `FE-FINAL-50`
- **Category**: `Frontend`
- **ETA**: `2-3 Days (Sprint: Frontend Production Hardening)`
- **Labels**: `frontend, advanced, production-readiness, Deployment, CI/CD`
- **Target Files**: `frontend/vercel.json, .github/workflows/deploy.yml`

#### Compounded Sub-tasks
- [ ] **Easy: Audit existing frontend/vercel.json implementation**
- [ ] **Medium: Build robust production interface logic**
- [ ] **Advanced: Implement comprehensive test coverage, accessibility verification, and performance optimizations**

#### Problem Statement
Deploying frontend updates without automated canary smoke testing risks serving broken JavaScript bundles to live mainnet users.

#### Technical Architecture & Solution
Configure a production edge deployment pipeline. Automate preview deployments on pull requests, execute post-deployment Playwright smoke tests, and enable instant rollbacks.

#### Acceptance Criteria
- [ ] Global edge deployment with sub-50ms TTFB worldwide
- [ ] automated smoke tests verify wallet connection post-deploy
- [ ] instant 1-click rollback operational.

---

