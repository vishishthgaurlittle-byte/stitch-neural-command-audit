# KAATYA Phase 5 — Gate 0 User Decision & Initial `WP-5B-01` Authorization Review Package

**Document ID:** `P5-GATE0-AUTH-REV-001`  
**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit` (`main`)  
**Authoritative Baseline HEAD:** `e0c9ff0623ae2677e756fb04842533d4f14346d4`  
**Date:** `2026-12-05`  
**Governance Notice:** **THIS IS A DOCUMENTATION-ONLY DECISION & AUTHORIZATION REVIEW PACKAGE. IT DOES NOT GRANT AUTHORIZATION, APPROVE PENDING DECISIONS, PASS GATE 0 OR GATE 2, OR PERMIT IMPLEMENTATION.**

---

## 1. Executive Summary

This package consolidates everything the user needs to review and explicitly decide in order to advance Phase 5 Gate 0:
1. The three remaining unresolved Gate 0 user decisions (**`DEC-5B-01`**, **`DEC-5B-02`**, **`DEC-5B-04`** — all **`PROPOSED — NOT USER APPROVED`**).
2. The initial work-package scope choice (**`Option A`: `WP-5B-01`-only**, **`Option B`: `WP-5B-01` + additional WPs**, or **`Option C`: No implementation authorization yet**).
3. What **Category 1 Global Implementation Authorization** (Gate 0) means versus **package-specific Gate 2 readiness** and **separate explicit `WP-5B-01` implementation authorization**.
4. An **unsigned** authorization proposal for review only (not signed, accepted, or activated).

---

## 2. Current Authoritative Project Status

| Item | Authoritative Status | Scope / Notes |
|---|---|---|
| **MP-5B Planning** | `CLOSED — USER ACCEPTED` | `ac477b0156a5c24366342785d75333c6de2ef35f` |
| **Gate 0** | **`NOT PASSED`** | Category 1 Global Implementation Authorization not granted; `DEC-5B-01`/`02`/`04` unresolved |
| **Overall Gate 1** | **`NOT PASSED`** | Blocked by Gate 0 & unverified downstream `DEP-5B-01`–`05` subcomponents |
| **`WP-5B-01`-Scoped Gate 1 Evidence** | **`CLOSED — ACCEPTED WITH OBSERVATION`** | `62876853b6491bbdfdd3a3ec4f541871cd3e764e` (`OBS-G1-01`; no rerun required) |
| **Overall Gate 2** | **`NOT PASSED`** | `WP-5B-01` Gate 2 pre-impl readiness eligible only after Gate 0 passes |
| **`WP-5B-01` through `WP-5B-07`** | **`NOT AUTHORIZED`** | No implementation authorization granted |
| **`DEC-5B-03`, `05` (`Opt C`), `06`** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `90d`, `25 MiB`, `500 MiB` (`400+100`); Option C DACL; 6 audit-capacity safeguards |
| **`G2-DEC-01` through `G2-DEC-07`** | `USER APPROVED — DESIGN POLICY ONLY` | `75`/`90 MiB`; Class M/O; fail-closed+alerts; `<95 MiB` event recovery; `64`-entry buffer+flag; `400 MiB` throttle/archive; explicit `>90d` purge |
| **`UD-MP4B-001`** | `APPROVED` (Alt B Direction) | **Alternative B lifecycle validation: `OUTSTANDING`** |
| **`UD-MP4B-002`** | `APPROVED` (Test-First Policy) | **Numeric memory reserve: `NOT APPROVED`** |
| **`UD-MP4B-003`** | `APPROVED` (Test-All-3 Policy) | All 3 tested; **final Coordinator model: `NOT SELECTED`** |
| **`UD-MP4B-004` / `005`** | `APPROVED` (Design Direction) | Review security plan first; hybrid online-first / local-later image gen |
| **`DEC-5B-01`, `02`, `04`** | **`PROPOSED — NOT USER APPROVED`** | Pending explicit user decision |

---

## 3. Three Pending User Decisions (`PROPOSED — NOT USER APPROVED`)

### 3.1 `DEC-5B-01` — SQLite Anti-Rollback & Trust Anchor (`Blocks WP-5B-05`)
- **Current Recommendation (`PROPOSED — NOT USER APPROVED`):** **Option 2B** — user-scoped DPAPI-protected HMAC key + separate Windows-profile freshness anchor.
- **What It Addresses & Limitations:**
  - Protects against **Class 1** (accidental corruption/crash via SQLite WAL + HMAC) and **Class 2** (unprivileged external tampering and accidental DB-only backup restoration).
  - **Why same-user malware compromises it:** Malware running under the same Windows user SID can access user-owned files and invoke user-scoped DPAPI (`CryptProtectData`), and can overwrite or reset a profile-stored freshness counter.
  - **Explicit Exclusions:** **Class 3** (same-user malware) and **Class 4** (Administrator/`SYSTEM`) rollback threats are **explicitly excluded**. This design is **not hardware-backed and not universally rollback-proof**.
  - **Backup Restoration, Anchor Mismatch, Anchor Loss & Recovery:** Any mismatch (`db_seq != anchor_seq`), missing anchor, corrupted anchor, profile migration, or Windows reinstall **fails closed** (refuses silent load, warns user, and requires explicit user recovery confirmation).
- **Alternatives:**
  - **Option 1 (Conservative):** Atomic SQLite WAL + integrity digest only (Class 1 only; seamless backup restore; no Class 2/3/4 defense).
  - **Option 3 (TPM 2.0):** Hardware-backed monotonic counter; **`DEP-5B-04` TPM feasibility is `UNVERIFIED`** and blocks `WP-5B-05` until a separate authorized probe passes.

### 3.2 `DEC-5B-02` — Cloud Image-Generation Spending Policy (`Blocks WP-5B-07 Only`)
- **Current Recommendation (`PROPOSED — NOT USER APPROVED`):** **Option B** — explicit per-operation user confirmation by default (`DEC-005`) + user-configurable daily, monthly, and per-operation ceilings + fail-closed unreadable-ledger/audit handling.
- **Key Controls & Limitations:**
  - **Zero numeric spending limits are pre-assigned or invented here**; no provider-side enforcement is assumed to exist.
  - **Why local SQLite cannot guarantee a hard financial cap:** Same-user tampering (`Class 3`), provider-side delayed billing, taxes/FX differences, provider-side retries, and unverified provider `idempotency_key` deduplication support can all cause actual provider charges to diverge from local estimates.
  - **Unknown-Cost Behavior:** When provider cost is unknown or unavailable, no silent auto-spend is allowed; KAATYA must clearly display that cost is unknown, require explicit confirmation per billable operation, and never represent an estimate as a guaranteed maximum.
  - **Fail-Closed & Retry Rules:** If the local SQLite budget ledger or `G2-DEC-02` Class M audit is unavailable, cloud dispatch is denied fail-closed. Timeouts/uncertain completions require fresh explicit user confirmation before retry. Preserves prompt, image, EXIF-strip, and local-path disclosure.
- **Alternatives:**
  - **Option A (Conservative):** Strict per-operation explicit approval only (no auto-spend ceilings).
  - **Option C:** Revocable per-workspace auto-opt-in within user-configured ceilings (higher billing-lag exposure).

### 3.3 `DEC-5B-04` — `EventRouter` Deferred Queue Policy (`Blocks WP-5B-05`)
- **Current Recommendation (`PROPOSED — NOT USER APPROVED`):** **Option B** — maximum **`64` deferred events** (`deferrable_across_unload` work only), **`120`-second TTL** from enqueue, maximum **causation depth `8`**.
- **Channel Separation, Protected Control Failure & Lifecycle Rules (`PROPOSED — NOT USER APPROVED`):**
  - **Separate Protected Control/Security Path:** User cancellation (`ADM-06`) and `DEC-5B-06` security/audit controls use a **separate bounded/immediate control path** (not the 64-entry ordinary deferred queue; no separate numeric capacity is invented here and the mechanism is not implemented or validated). Protected events must **never** be silently discarded when the deferred queue is full.
  - **Fail-Safe Behavior If the Protected Control Mechanism Itself Fails:** Fail closed immediately — terminate active child/worker via Win32 JobObject, transition Coordinator state to `Failed`, surface a persistent **`SCR-11` + Top Bar alert**, and **block new Class M admission** (`G2-DEC-02`/`03`).
  - **Overflow & Shutdown:** Ordinary deferred queue-full rejects new low-priority background work fail-closed with UI notice; `G -> G+1` unload/reload revalidates remaining non-expired items against `G+1` policy and `G2-DEC-02` Class M audit.
  - **Full App Restart / Crash:** **No automatic replay of stale AI turns, tool calls, or background automations after a full application restart** (terminal task states remain in SQLite for idempotency; un-dispatched deferred items are discarded/diagnosed cleanly).
  - *Note:* The `~10–35s` HDD reload estimate is unvalidated (`UD-MP4B-001` `OUTSTANDING`), and `64` / `120s` / `8` are proposed policy bounds, not measured RAM limits.
- **Alternatives:**
  - **Option A:** `32` entries, `60s` TTL, causation `4`, in-memory only.
  - **Option C:** `256` entries, `600s` TTL, causation `16`, cross-restart replay.

---

## 4. Initial Work-Package Scope Comparison (`No Option Selected`)

- **Roadmap Order vs. Authorization Scope:** `WP-5B-01 → WP-5B-07` is the **overall MP-5B roadmap order** only. Approving the roadmap order does **not** authorize all seven packages. Under Option A, `WP-5B-01` is the **only** proposed initial scope; `WP-5B-02` through `WP-5B-07` remain excluded and unauthorized, no future work package becomes authorized automatically, and every later package requires its own dependency review, Gate 2 readiness, and separate explicit implementation authorization.

| Scope Option | Included / Excluded | Dependencies & Readiness Impact | Risk / Trade-Off |
|---|---|---|---|
| **Option A — `WP-5B-01`-Only Initial Scope** | **Include:** `WP-5B-01` (Secrets, DACL, Logging) only. **Exclude:** `WP-5B-02` through `WP-5B-07` (no automatic authorization of later WPs). | Narrowest plausible initial scope. Uses already-completed `WP-5B-01`-scoped Gate 1 evidence (`CLOSED — ACCEPTED WITH OBSERVATION`, no rerun). Still requires Gate 0 pass, `WP-5B-01` Gate 2 pre-impl readiness (`OBS-G1-01` 5-pt criteria + rollback/recovery), and separate explicit `WP-5B-01` impl auth. | Lowest blast radius; builds the foundational CSPRNG/DACL/audit sink required by every downstream WP without touching unverified `DEP-5B-01`–`05` downstream subcomponents. |
| **Option B — `WP-5B-01` + Additional WPs** | **Include:** `WP-5B-01` plus any of `WP-5B-02`–`07`. | Immediately inherits **`UNVERIFIED`** dependencies (`DEP-5B-03` reparse-point/JobObject/TCP, `DEP-5B-02` `Host`/socket/`/shutdown`, `DEP-5B-01`/`05` Tauri/Vite) and/or unresolved `DEC-5B-01`/`02`/`04` and `UD-MP4B-001` Alt B validation. | High rework and scope-creep risk; not recommended for convenience while downstream dependencies remain `UNVERIFIED`. |
| **Option C — No Implementation Authorization Yet** | **Include:** No implementation authorization (`WP-5B-01`–`07` excluded). Documentation work may continue within existing permissions. **Note:** Any future technical probe, validation execution, security test, or runtime operation requires its own explicit validation authorization where applicable; **Option C itself does not authorize probes**. | Keeps project in pre-implementation state (`APP_SRC_TAURI_EXISTS=False`, `RUNNING_AI_PROCS=0`). | Zero implementation progress yet, zero code risk. |

---

## 5. Category 1 Global Implementation Authorization (8 Separate Governance Stages)

Per `MP5B_IMPLEMENTATION_AUTHORIZATION_GATE.md` (`P5-MP5B-PLAN-004`), these eight stages are strictly distinct and must never be collapsed into one approval:
1. **User approval of product/design policies:** `DEC-5B-03`, `05`, `06`, `G2-DEC-01`–`07`, `UD-MP4B-001`–`005` (`DESIGN ONLY` — no implementation rights).
2. **Category 1 Global Implementation Authorization:** Global scope, WP exclusions, `TB-1`–`TB-6`, `WP-5B-01`->`07` order, rollback/recovery expectations, permitted subsystems.
3. **Gate 0 passage:** Achieved when Category 1 Global Implementation Authorization is granted and `DEC-5B-01`/`02`/`04` are resolved or explicitly scoped out.
4. **Package-specific Gate 1 evidence/validation:** `WP-5B-01` (`CLOSED — ACCEPTED WITH OBSERVATION`, already done); `WP-5B-02`–`07` (`UNVERIFIED` / `BLOCKED`).
5. **Package-specific Gate 2 controlled pre-implementation readiness:** Pre-impl review of `WP-5B-01` (`OBS-G1-01` 5-pt ACE criteria, `i3-6100T`/HDD constraints, rollback/recovery) — **eligible only after Gate 0 passes**.
6. **Separate explicit per-work-package implementation authorization:** Mandatory after Gate 2 passes before editing code for `WP-5B-01`.
7. **Gate 3 controlled runtime verification:** Execution of `SEC-TEST-D01`–`D05`, `G01`–`G03` after `WP-5B-01` implementation.
8. **Gate 4 final acceptance:** Independent review of Gate 3 evidence, residual-risk disclosure, and final user sign-off.

---

## 6. Authoritative Threat Boundaries (`TB-1`–`TB-6`) & Unsigned Authorization Proposal

### 6.1 Threat Boundaries (`P5-SEC-REM-001` Sec 3.1 — `NOT IMPLEMENTED`)

| Boundary | Covers | Excludes | Relevance to Proposed `WP-5B-01`-Only Scope |
|---|---|---|---|
| **`TB-1`** (`WebView2 UI <-> Tauri IPC / Rust Core`) | Untrusted renderer content (React/TS + potential XSS/third-party content) <-> privileged Rust Core IPC | Direct OS/FS, sidecar, and cloud HTTPS | Excluded from `WP-5B-01` (covered by `WP-5B-06`; `App\src-tauri` absent) |
| **`TB-2`** (`Model Output <-> Tool Authorization Layer`) | Untrusted LLM token/JSON output <-> Rust Core argument parsing, schema validation, policy gate | UI IPC, sidecar process, cloud HTTPS | Excluded from `WP-5B-01` (covered by `WP-5B-04`) |
| **`TB-3`** (`Rust Core <-> Local Sidecar HTTP/Process`) | Rust Core managing `llama-server.exe` (`b12864`), `whisper-cli.exe` (`1.9.6`), and future heavy workers over loopback HTTP, stdio, Win32 handles | Browser/WebView2 IPC, cloud APIs | **Partial:** `WP-5B-01` covers CSPRNG key generation, `--api-key-file` protection/cleanup, and redaction of captured sidecar `stdout`/`stderr` (JobObject/socket bind belong to `WP-5B-03`) |
| **`TB-4`** (`Localhost Network <-> Sidecar Port`) | Same-host processes/browser tabs probing `127.0.0.1`, forging `Host` headers, or DNS rebinding | Rust Core FS/DACLs, cloud HTTPS | Excluded from `WP-5B-01` (covered by `WP-5B-03` / `WP-5B-06`) |
| **`TB-5`** (`Rust Core / Sidecar <-> Windows NTFS & OS`) | Filesystem paths (`Models\`, workspaces), reparse points, temp secret files, logs, SQLite WAL/checkpoints | WebView2 IPC, cloud HTTPS | **Primary in-scope boundary** for `%LOCALAPPDATA%\KAATYA\run\` (`*.key`) and `logs\` (`*.log`) Option C DACLs, rotation, and `DEC-5B-03`/`06`/`G2-DEC-01`–`07` logging (`Models\` handle I/O is `WP-5B-02`; SQLite is `WP-5B-05`) |
| **`TB-6`** (`Rust Core <-> Cloud Provider API`) | Outbound HTTPS carrying prompts, optional reference images, and DPAPI API credentials | Local sidecar, WebView2 IPC | Excluded from `WP-5B-01` (covered by `WP-5B-07`) |

### 6.2 Unsigned Authorization Proposal (`NOT APPROVED / NOT SIGNED / NOT ACTIVE`)

*(Note: The proposed path allowlist below is a **proposal only, not active permission**. Repository inspection confirms `A:\MASTER AI\App\src-tauri\` does not yet exist (`APP_SRC_TAURI_EXISTS=False`); any non-existing paths are marked `PROPOSED — PATH VERIFICATION REQUIRED`.)*

```text
PROPOSED CATEGORY 1 GLOBAL AUTHORIZATION (UNSIGNED — FOR USER REVIEW ONLY)
- Proposed Initial Scope: Option A — WP-5B-01 (Secrets, DACL, and Logging) ONLY.
  (WP-5B-01 -> WP-5B-07 is roadmap order only; WP-5B-02..07 remain EXCLUDED/NOT AUTHORIZED.)
- Explicit Exclusions: WP-5B-02 through WP-5B-07; UD-MP4B-002 numeric memory reserve;
  UD-MP4B-003 Coordinator model selection; DEP-5B-06 local FLUX.2 (OUT OF SCOPE).
- Proposed Path Allowlist (PROPOSAL ONLY — NOT ACTIVE PERMISSION; ONLY AFTER GATE 0 + GATE 2 + SEPARATE WP-5B-01 AUTH):
  1. A:\MASTER AI\App\src-tauri\Cargo.toml & Cargo.lock [PROPOSED — PATH VERIFICATION REQUIRED]
     Purpose: Rust Core crate manifest for WP-5B-01 security/logging dependencies.
  2. A:\MASTER AI\App\src-tauri\src\security\ (csprng.rs, dacl.rs, keyfile.rs) [PROPOSED — PATH VERIFICATION REQUIRED]
     Purpose: WP-5B-01 BCryptGenRandom keys, Option C DACLs + OBS-G1-01 ACE validation, keyfile sweep.
  3. A:\MASTER AI\App\src-tauri\src\logging\ (mod.rs, redactor.rs, audit_sink.rs) [PROPOSED — PATH VERIFICATION REQUIRED]
     Purpose: WP-5B-01 unified redaction, 400/100 MiB quota, DEC-5B-06 & G2-DEC-01..07 enforcement.
  4. %LOCALAPPDATA%\KAATYA\run\ & %LOCALAPPDATA%\KAATYA\logs\ [PROPOSED — PATH VERIFICATION REQUIRED]
     Purpose: Runtime keyfile and log directories under DEC-5B-05 Option C protected DACLs (prohibited until WP-5B-01 auth).
  5. %LOCALAPPDATA%\KAATYA_WP01_TEST\ [PROPOSED — PATH VERIFICATION REQUIRED]
     Purpose: Isolated disposable test fixture root for future Gate 3 SEC-TEST-D01..D05 & G01..G03.
- Prohibited Paths & Subsystems:
  - Frontend & Vite: A:\MASTER AI\App\src\, App\index.html, App\package.json, App\vite.config.ts, App\dist\.
  - Downstream WP Subsystems: WP-5B-02 (fs/path_guard), WP-5B-03 (JobObject/loopback/CLI),
    WP-5B-04 (tools/auth_gate), WP-5B-05 (Alt B SQLite/EventRouter), WP-5B-06 (Tauri capabilities/CSP), WP-5B-07 (cloud/DPAPI).
  - Models, Runtimes & Data: A:\MASTER AI\Models\, Model_Manifests\, Model_Benchmarks\, Runtime_And_Tools\,
    AI_COMMAND_CENTRE\, Cache\, Datasets\, Image_Generation\, Logs\, Memory\, Training\, Unverified_Files\, Vision_Studio\, Voice_Studio\.
  - Closed Documentation: Phase 1-4 docs, mp5a_*, security_plan_review\, security_remediation_design\,
    mp5b_planning_closeout\, historical gate_1_validation\.
  - Host & External: C:\Windows\, C:\Program Files\, Registry, Services, Firewall, Defender, external network/cloud integrations.
- Required Evidence & Validation:
  Preserve Gate 1 WP-5B-01 evidence (no rerun); enforce all 5 OBS-G1-01 ACE-parser criteria in
  WP-5B-01; pass Gate 3 SEC-TEST-D01..D05 & G01..G03 before Gate 4 acceptance.
- Change-Control, Revocation & Stop Conditions:
  Halt immediately on any scope expansion outside WP-5B-01, unexpected Windows ACL/AV failure,
  or unapproved dependency; user may revoke authorization at any time.
- Mandatory Post-Gate-2 Confirmation:
  Signing Category 1 passes Gate 0 ONLY; a SEPARATE explicit WP-5B-01 implementation
  authorization remains required after Gate 2 controlled readiness passes.
```

---

## 7. `WP-5B-01` Readiness, Risk Register & Hardware Constraints

- **Preserved Baseline:** `WP-5B-01`-scoped Gate 1 evidence (`CLOSED — ACCEPTED WITH OBSERVATION`, `62876853`), Overall Gate 1 (`NOT PASSED`), Overall Gate 2 (`NOT PASSED`), `DEC-5B-03`, `DEC-5B-05` (`Option C`), `DEC-5B-06` (6 safeguards), `G2-DEC-01`–`07` (`USER APPROVED — DESIGN POLICY ONLY`).
- **`OBS-G1-01` Production ACE-Parser Hardening Criteria (Documented Future Criteria — NOT Implemented or Tested):**
  1. Validate `ACE_HEADER.AceType` before casting.
  2. Validate `ACE_HEADER.AceSize` before reading ACE-specific fields.
  3. Validate buffer bounds and SID structure safely.
  4. Reject malformed or unsupported ACE types without unsafe memory access.
  5. Preserve exact approved Option C DACL semantics.
- **Outstanding `WP-5B-01` Engineering/Readiness Requirements:**
  - Incorporate `OBS-G1-01` into `WP-5B-01` implementation & Gate 3 tests; define `%LOCALAPPDATA%\KAATYA\` rollback/recovery procedure for Gate 2; confirm proposed engineering mechanics (e.g., synthetic `AuditCapacityRestored` write) during implementation design; keep physical SSD/NTFS erasure and physical `FlushFileBuffers` power-loss durability explicitly unguaranteed.
- **Hardware & Operational Constraints (`P5-GATE0-001`):**
  - Windows 10 Build 19045; Intel Core i3-6100T (2 cores / 4 threads); 16 GB RAM; Intel HD Graphics 530; HDD-based working environment.
  - Testing must run sequentially (no parallel heavy workloads), start sidecar tests at `2` threads, use bounded timeouts, and avoid stress-to-failure testing. (`UD-MP4B-002` numeric memory reserve `NOT APPROVED`; `UD-MP4B-003` model `NOT SELECTED`; `UD-MP4B-001` Alt B lifecycle validation `OUTSTANDING`.)

---

## 8. Explicit Exclusions & Prohibited Activities

- `WP-5B-02` through `WP-5B-07` (`NOT AUTHORIZED`).
- Any implementation before Gate 0 + Gate 2 + separate explicit `WP-5B-01` authorization.
- Selecting a Coordinator model (`UD-MP4B-003`) or numeric memory reserve (`UD-MP4B-002`).
- Local FLUX.2 / `stable-diffusion.cpp` (`DEP-5B-06` `OUT OF SCOPE`).

---

## 9. Gate Sequence & Required Future Approvals (9-Step Non-Circular Sequence)

1. User resolves or explicitly scopes out applicable Gate 0 decisions (`DEC-5B-01`, `DEC-5B-02`, `DEC-5B-04`).
2. User grants Category 1 Global Implementation Authorization.
3. **Gate 0 passes.**
4. `WP-5B-01`-scoped Gate 1 evidence closure is recognized (`CLOSED — ACCEPTED WITH OBSERVATION`; already completed, no rerun).
5. **`WP-5B-01` Gate 2 controlled pre-implementation readiness review** -> **Gate 2 passes for `WP-5B-01`**.
6. User grants **separate explicit `WP-5B-01` implementation authorization**.
7. `WP-5B-01` implementation.
8. **Gate 3** controlled runtime verification (`SEC-TEST-D01`–`D05`, `G01`–`G03`).
9. **Gate 4** final acceptance.

---

## 10. Concise User Decision Sheet (`UNSELECTED — FOR USER COMPLETION`)

```text
1. DEC-5B-01 (SQLite Anti-Rollback — Blocks WP-5B-05):
   [ ] Option 1 (WAL + Digest only)   [ ] Option 2B (Recommended: DPAPI-HMAC + Profile Counter)
   [ ] Option 3 (TPM Probe DEP-5B-04 first)   [ ] Defer (Exclude WP-5B-05 from initial scope)

2. DEC-5B-02 (Cloud Image-Gen Spending — Blocks WP-5B-07 Only):
   [ ] Option A (Per-Op Approval only)   [ ] Option B (Recommended: Per-Op Default + Best-Effort Ceilings)
   [ ] Option C (Workspace Auto-Opt-In)  [ ] Defer (Exclude WP-5B-07 from initial scope)

3. DEC-5B-04 (EventRouter Deferred Queue — Blocks WP-5B-05):
   [ ] Option A (32 / 60s In-Mem)        [ ] Option B (Recommended: 64 / 120s / Causation 8 / Discard on Restart)
   [ ] Option C (256 / 600s Cross-Restart) [ ] Defer (Exclude WP-5B-05 from initial scope)

4. Initial Work-Package Scope & Category 1 Global Implementation Authorization:
   [ ] Option A (Recommended: WP-5B-01-Only Global Scope; WP-5B-02..07 Excluded; Grant Category 1)
   [ ] Option B (WP-5B-01 + Additional WPs — Specify: _____________________)
   [ ] Option C (No Implementation Authorization Yet — Documentation/Validation Only)
```

---

## 11. Evidence References & Unresolved Questions

- **Authoritative Sources:** `MP5B_IMPLEMENTATION_MASTER_PLAN.md`, `MP5B_IMPLEMENTATION_AUTHORIZATION_GATE.md`, `GATE_0_USER_DECISIONS_AND_BLOCKERS.md`, `GATE_0_REMAINING_USER_DECISIONS_PACKAGE.md`, `GATE_0_READINESS_AUDIT_REPORT.md`, `GATE_0_WORK_PACKAGE_READINESS_MATRIX.md`, `PHASE_5_AUTHORITATIVE_GATE_ORDER_AND_AUTHORIZATION_MATRIX.md`, `GATE_2_DECISION_REGISTER.md`, `GATE_2_READINESS_AND_BLOCKERS.md`, `GATE_2_REVIEW_CHECKLIST.md`, `GATE_0_GATE_2_MASTER_CLOSURE_AUDIT.md`, `PHASE_5_MASTER_DEPENDENCY_AND_VALIDATION_SEQUENCE.md`, and `GATE_1_VALIDATION_REPORT.md`.
- **Unresolved Technical Questions:** Downstream `DEP-5B-01`–`05` subcomponents, `UD-MP4B-001` Alt B lifecycle validation, `UD-MP4B-002` numeric memory reserve, `UD-MP4B-003` final Coordinator model, and physical power-loss durability of flushed logs (`UNVERIFIED`).
