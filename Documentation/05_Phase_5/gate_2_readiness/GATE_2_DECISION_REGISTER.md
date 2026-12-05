# KAATYA — Phase 5 Gate 2 Decision Register

**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit`  
**Branch:** `main`  
**Date:** `2026-12-04` *(Revised `2026-12-05`)*  
**Gate 1 Evidence Baseline:** `62876853b6491bbdfdd3a3ec4f541871cd3e764e` (`CLOSED — ACCEPTED WITH OBSERVATION`)  
**Prior Gate 0/Gate 2 Documentation Revision:** `5cb71ff61b7e9e29afdd782064be79c72c882145`  
**Gate 0 Status:** **`NOT PASSED`**  
**Gate 1 Status:** **`CLOSED — ACCEPTED WITH OBSERVATION`**  
**Gate 2 Status:** **`NOT PASSED`** *(Gate 2 design-policy decisions `G2-DEC-01`–`07` are recorded as `USER APPROVED — DESIGN POLICY ONLY`; Gate 2 remains `NOT PASSED` pending remaining review, `OBS-G1-01`, dependency validation, and separate explicit implementation authorization)*  
**MP-5B Planning Documentation:** **`CLOSED — USER ACCEPTED`**

---

## 1. Purpose

This register records all user-approved Phase 5 Gate 2 and prerequisite design-policy decisions (`APPROVED — USER CONFIRMED — DESIGN ONLY` / `USER APPROVED — DESIGN POLICY ONLY`) and distinguishes them from remaining unresolved Gate 0 decisions, validation gaps, and implementation authorization.

All approved items below are **design-policy decisions only** — they do **not** authorize implementation (`WP-5B-01` through `WP-5B-07` remain `NOT AUTHORIZED`), runtime testing against production systems, or changes to application behavior.

---

## 2. Prior Approved Design Decisions (`DESIGN ONLY` — Implementation `NOT AUTHORIZED`)

| Decision ID | Authoritative Approved Design Policy | Status | Implementation Status |
|---|---|---|---|
| `DEC-5B-03` | **Logging policy:** Retention period **`90 days`**; maximum individual log file **`25 MiB`**; total logging quota **`500 MiB`**; operational logging allocation **`400 MiB`**; security audit reserve **`100 MiB`** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-05` | **DACL policy (`Option C`):** Current KAATYA user, `SYSTEM`, and `Administrators` permitted; protected DACL (`PROTECTED_DACL_SECURITY_INFORMATION`); inheritance disabled; explicit ACEs only; owner SID == current user SID; **no broad-access ACEs** (`Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`) | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-06` | **Six-point audit-capacity safeguards:** (1) Warn before the `100 MiB` security audit reserve fills; (2) Never silently delete security audit records; (3) Temporarily block security-sensitive actions requiring unavailable audit recording; (4) Continue safe ordinary functionality wherever possible; (5) Alert the user when logging fails or the reserve is exhausted; (6) Resume affected functionality safely after logging capacity is restored | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-01` | **Pre-exhaustion warning thresholds:** Security audit reserve capacity **`100 MiB`**; early warning threshold **`75 MiB` (`75%`)**; critical warning threshold **`90 MiB` (`90%`)**; at **`100 MiB`** exhaustion, apply the existing six approved `DEC-5B-06` safeguards | **`USER APPROVED — DESIGN POLICY ONLY`** | `NOT AUTHORIZED` |
| `UD-MP4B-001`–`005` | **Approved Project Directions (NOT `USER DECISION REQUIRED`):** `UD-MP4B-001` Alternative B Coordinator residency is **approved** (lifecycle validation `OUTSTANDING`); `UD-MP4B-002` test-first memory policy is **approved** (numeric reserve `NOT APPROVED` pending evidence and later user decision); `UD-MP4B-003` test-all-three Coordinator candidates policy is **approved** (all 3 tested; final selection `NOT SELECTED`); `UD-MP4B-004` review security plan before building is **approved**; `UD-MP4B-005` hybrid online-first image generation, local later is **approved** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |

---

## 3. Newly Approved Gate 2 Design-Policy Decisions (`G2-DEC-02` through `G2-DEC-07`)

### `G2-DEC-02` — Mandatory Audit Classification
- **Status:** **`USER APPROVED — DESIGN POLICY ONLY`** *(Implementation `NOT AUTHORIZED`; affected WPs: `WP-5B-01`, `WP-5B-03`, `WP-5B-04`, `WP-5B-05`, `WP-5B-07`)*
- **Approved Policy:**
  - **Class M:** Security-sensitive actions requiring mandatory audit recording (tool-call execution/auth, sidecar lifecycle/key rotation/auth faults, DACL failures, cloud image-gen consent/DPAPI/dispatch, security policy/credential changes).
  - **Class O:** Ordinary local chat without tool execution (along with read-only UI navigation, viewing `SCR-11` history, and user-initiated audit export/archive/cleanup).
  - **Class M actions must not proceed without the required audit record.**
  - **Class O ordinary functionality should remain available wherever safe under the approved `DEC-5B-06` policy.**

### `G2-DEC-03` — Mandatory Audit Failure Behavior
- **Status:** **`USER APPROVED — DESIGN POLICY ONLY`** *(Implementation `NOT AUTHORIZED`; affected WPs: `WP-5B-01`, `WP-5B-06` UI alert surface)*
- **Approved Policy:**
  - Fail closed for actions classified as requiring mandatory audit (`Class M`).
  - Do not fall back to an unprotected `%TEMP%` location.
  - Alert the user through **`SCR-11`** and the **Top Bar** when audit logging fails or required audit capacity is unavailable.
  - Continue safe ordinary functionality (`Class O`) wherever possible.
  - Resume blocked functionality only after the approved recovery conditions (`G2-DEC-04`) are satisfied.

### `G2-DEC-04` — Audit Recovery
- **Status:** **`USER APPROVED — DESIGN POLICY ONLY`** *(Implementation `NOT AUTHORIZED`; affected WPs: `WP-5B-01`)*
- **Approved Policy:**
  - Use **event-triggered recovery** rather than continuous polling.
  - Revalidate the protected **`DEC-5B-05` Option C DACL** before resuming affected security-sensitive functionality.
  - Require audit usage to fall **below `95 MiB`** before resuming Class M functionality.
  - Preserve the existing **`100 MiB` security audit reserve** (`DEC-5B-03`) and **`G2-DEC-01` warning thresholds (`75%` / `90%`)**.
- **Proposed Implementation Mechanic (Not Promoted to Approved User Policy):** Writing a synthetic `AuditCapacityRestored` record via `CreateFileW` + `FlushFileBuffers` prior to clearing `AuditSinkState` remains a proposed engineering mechanic from `DEC5B06_ENGINEERING_SPECIFICATION.md`, distinct from the user-approved `G2-DEC-04` recovery policy above.

### `G2-DEC-05` — Bounded Emergency Diagnostic Buffer
- **Status:** **`USER APPROVED — DESIGN POLICY ONLY`** *(Implementation `NOT AUTHORIZED`; affected WPs: `WP-5B-01`)*
- **Approved Policy:**
  - Maximum capacity: **`64` redacted diagnostic entries**.
  - Use a **serialized single-writer handle** (`FILE_SHARE_READ | FILE_SHARE_DELETE`).
  - **Retain existing entries** when capacity is exhausted.
  - Use a **single fixed overflow flag** as the bounded overflow indicator. Do **not** create an unbounded counter, queue, or memory structure.
  - **Class M remains blocked** when mandatory audit recording cannot be guaranteed.
  - Never treat the emergency diagnostic buffer as a replacement for the mandatory security audit log.

### `G2-DEC-06` — Operational Logging Quota Behavior
- **Status:** **`USER APPROVED — DESIGN POLICY ONLY`** *(Implementation `NOT AUTHORIZED`; affected WPs: `WP-5B-01`)*
- **Approved Policy:**
  - Preserve the approved **`90-day`** operational log retention policy (`DEC-5B-03`).
  - Preserve the **`400 MiB`** operational log quota and separate **`100 MiB`** security audit reserve (`DEC-5B-03`).
  - When the operational quota is reached, **alert the user** and **throttle or pause verbose nonessential logging**.
  - Do **not** delete operational records younger than `90 days` merely to satisfy the quota.
  - **Archive/export records to an approved archive** before any early local removal.
  - Do **not** silently delete unarchived operational records.
  - Keep operational logging behavior separate from security audit retention and purge rules.

### `G2-DEC-07` — Security Audit Purge Policy
- **Status:** **`USER APPROVED — DESIGN POLICY ONLY`** *(Implementation `NOT AUTHORIZED`; affected WPs: `WP-5B-01`)*
- **Approved Policy:**
  - Require **explicit user approval for every purge** of security audit records older than `90 days`.
  - Do **not** automatically purge security audit records.
  - Never silently delete security audit records.
  - Preserve the **six approved `DEC-5B-06` safeguards** and the **`G2-DEC-01` `75%` / `90%` warning thresholds**.

---

## 4. Consolidated Gate 2 Decision Summary (`G2-DEC-01` through `G2-DEC-07`)

| ID | Topic | Approved Design Policy | Status | Implementation Status |
|---|---|---|---|---|
| `G2-DEC-01` | Reserve warning thresholds | `100 MiB` reserve; `75 MiB` (`75%`) early warning; `90 MiB` (`90%`) critical warning; six `DEC-5B-06` safeguards at `100 MiB` | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-02` | Mandatory audit classification | Class M (security-sensitive, blocked without audit) vs. Class O (ordinary local chat without tools, available wherever safe) | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-03` | Audit failure behavior | Fail closed for Class M; no `%TEMP%` fallback; `SCR-11` + Top Bar alerts; continue Class O; resume only after recovery | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-04` | Audit recovery | Event-triggered (no polling); revalidate Option C DACL; `< 95 MiB` usage before resuming Class M; preserve `100 MiB` & `G2-DEC-01` | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-05` | Emergency diagnostic buffer | `64` redacted entries max; serialized single-writer handle; retain existing entries + single fixed overflow flag; Class M stays blocked; never replaces audit log | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-06` | Operational logging quota | Preserve `90-day` retention & `400 MiB`/`100 MiB` split; alert + throttle/pause verbose logging; no `< 90-day` deletion; archive/export before early removal; no silent deletion | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-07` | Security audit purge policy | Explicit user approval for every purge of `> 90-day` records; no auto-purge; never silently delete; preserve `DEC-5B-06` & `G2-DEC-01` | `USER APPROVED — DESIGN POLICY ONLY` | `NOT AUTHORIZED` |

---

## 5. Remaining Gate 0 Open Decisions & Validation Gaps

Approving `G2-DEC-02` through `G2-DEC-07` as design policy does **not** resolve unrelated Gate 0 blockers, validate runtime behavior, pass Gate 0 or Gate 2, or authorize implementation:

- **Unresolved Gate 0 User Decisions (`USER DECISION REQUIRED`):**
  - `DEC-5B-01`: SQLite anti-rollback / trust-anchor strategy (blocks `WP-5B-05`).
  - `DEC-5B-02`: Cloud image-generation spending policy (blocks `WP-5B-07`).
  - `DEC-5B-04`: `EventRouter` deferred queue depth / TTL (blocks `WP-5B-05`).
- **Remaining Validation & Selection Gaps:**
  - Alternative B lifecycle validation (`UD-MP4B-001` `OUTSTANDING`).
  - Numeric memory reserve determination (`UD-MP4B-002` `NOT APPROVED`).
  - Final Coordinator model selection (`UD-MP4B-003` `NOT SELECTED`).
  - Remaining unverified dependency subcomponents `DEP-5B-01` through `DEP-5B-05` (`DEP-5B-06` `OUT OF SCOPE`).
- **Gate 1 Hardening Observation (`OBS-G1-01`):** Production ACE parsers must validate `ACE_HEADER.AceType` and `ACE_HEADER.AceSize` prior to struct cast.
