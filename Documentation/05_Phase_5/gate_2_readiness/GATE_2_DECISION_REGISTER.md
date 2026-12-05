# KAATYA — Phase 5 Gate 2 Decision Register

**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit`  
**Branch:** `main`  
**Date:** `2026-12-04` *(Revised `2026-12-05`)*  
**Gate 1 Evidence Baseline:** `62876853b6491bbdfdd3a3ec4f541871cd3e764e` (`CLOSED — ACCEPTED WITH OBSERVATION`)  
**Prior Gate 0/Gate 2 Documentation Revision:** `19bcbc9911b7651523df07630ccb379639cd3484`  
**Gate 0 Status:** **`NOT PASSED`**  
**Gate 1 Status:** **`CLOSED — ACCEPTED WITH OBSERVATION`**  
**Gate 2 Status:** **`NOT PASSED`** *(Unresolved Gate 2 decisions remain `PROPOSED — NOT APPROVED`)*  
**MP-5B Planning Documentation:** **`CLOSED — USER ACCEPTED`**

---

## 1. Purpose

This register separates **already user-approved design decisions** (`APPROVED — USER CONFIRMED — DESIGN ONLY`) from **unresolved Gate 2 engineering and policy choices** (`PROPOSED — UNRESOLVED / AWAITING USER DECISION`) derived from `DEC5B06_ENGINEERING_SPECIFICATION.md` and Gate 0 planning documents.

All approved items below are **approved design policy only** — they do **not** authorize implementation of any work package (`WP-5B-01` through `WP-5B-07`). No item marked `PROPOSED` may be treated as approved or implemented until explicitly confirmed by the user.

---

## 2. Previously Approved Decisions (`APPROVED — USER CONFIRMED — DESIGN ONLY`)

Do **not** reopen or ask the user to reapprove these settled decisions:

| Decision ID | Authoritative Approved Design Policy | Status | Implementation Status |
|---|---|---|---|
| `DEC-5B-03` | **Logging policy:** Retention period **`90 days`**; maximum individual log file **`25 MiB`**; total logging quota **`500 MiB`**; operational logging allocation **`400 MiB`**; security audit reserve **`100 MiB`** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-05` | **DACL policy (`Option C`):** Current KAATYA user, `SYSTEM`, and `Administrators` permitted; protected DACL (`PROTECTED_DACL_SECURITY_INFORMATION`); inheritance disabled; explicit ACEs only; owner SID == current user SID; **no broad-access ACEs** (`Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`) | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-06` | **Six-point audit-capacity behavior:** (1) Warn the user before the `100 MiB` security audit reserve fills; (2) Never silently delete security audit records; (3) If required audit recording is unavailable, temporarily block security-sensitive actions that require audit recording; (4) Continue safe ordinary functionality wherever possible; (5) Alert the user when logging fails or the audit reserve is exhausted; (6) Resume affected functionality safely after logging capacity is restored | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `UD-MP4B-001`–`005` | **Approved Project Directions (NOT `USER DECISION REQUIRED`):** `UD-MP4B-001` Alternative B Coordinator residency is **approved** (lifecycle validation `OUTSTANDING`); `UD-MP4B-002` test-first memory policy is **approved** (numeric reserve `NOT APPROVED` pending evidence and later user decision); `UD-MP4B-003` test-all-three Coordinator candidates policy is **approved** (all 3 tested; final model selection `NOT SELECTED` pending user choice); `UD-MP4B-004` review security plan before building is **approved**; `UD-MP4B-005` hybrid online-first image generation, local later is **approved** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |

---

## 3. Unresolved Gate 2 Decisions (`G2-DEC-01` through `G2-DEC-07` — `PROPOSED`)

### `G2-DEC-01`
- **Decision Identifier:** `G2-DEC-01`
- **Subject:** Pre-Exhaustion Warning and Critical-Warning Thresholds for the `100 MiB` Security Audit Reserve *(Affected WPs: `WP-5B-01`, `WP-5B-06` UI alert surface)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved; awaiting user decision)*
- **What Is Already Approved:** `DEC-5B-06` Point 1 (warn before the `100 MiB` security audit reserve fills) and `DEC-5B-03` (`100 MiB` reserve, `25 MiB` max individual file).
- **What Remains Undecided:** Exact warning and critical-warning thresholds, and whether escalation is two-tier or single-tier.
- **Proposed Engineering Options:**
  - *Proposed (`PROPOSED — NOT APPROVED`):* Two-tier warnings at **`75%` (`75 MiB`)** non-blocking banner (`AuditReserveWarning`) and **`90%` (`90 MiB`)** persistent Top Bar + `SCR-11` alert (`AuditReserveCritical`), with blocking at `>= 100 MiB`.
  - *Alternatives:* Single warning threshold (e.g., `80%` or `90%`), earlier warning (e.g., `50%`/`75%`), or user-configurable thresholds.
- **Operational and Security Consequences:** `75%`/`90%` aligns with `25 MiB` rotation (`4` files max in `100 MiB`) without premature alarm; a higher-only threshold leaves less time before Class M blocking begins.
- **Exact User Decision Required:** Confirm the proposed `75%` / `90%` thresholds or specify alternative warning/critical thresholds.

### `G2-DEC-02`
- **Decision Identifier:** `G2-DEC-02`
- **Subject:** Mandatory-Audit Action Classification (Class M vs. Class O, Including Pure Local Chat) *(Affected WPs: `WP-5B-01`, `WP-5B-03`, `WP-5B-04`, `WP-5B-05`, `WP-5B-07`)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved; awaiting user decision)*
- **What Is Already Approved:** `DEC-5B-06` Points 3 & 4 (temporarily block security-sensitive actions requiring unavailable audit recording; continue safe ordinary functionality wherever possible).
- **What Remains Undecided:** Exact classification of actions into **Class M** (mandatory audit; temporarily blocked when `AUDIT_UNAVAILABLE`) vs. **Class O** (safe ordinary functionality; allowed when `AUDIT_UNAVAILABLE`), including whether pure local chat inference with no tool calls is Class O or Class M.
- **Proposed Engineering Options:**
  - *Proposed (`PROPOSED — NOT APPROVED`):* **Class M** = tool call execution/auth (`WP-5B-04`), sidecar lifecycle/key rotation/auth faults (`WP-5B-03`, `WP-5B-05`), DACL failures (`WP-5B-01`), cloud image-gen consent/DPAPI/dispatch (`WP-5B-07`), security policy/credential changes (`SCR-10`). **Class O** = read-only UI navigation, viewing `SCR-11` history, user-initiated audit export/archive/cleanup, and pure local chat inference without tool calls.
  - *Alternatives:* Place pure local chat inference in Class M (block all inference when audit logging is unavailable), or adjust specific Class M/O boundaries.
- **Operational and Security Consequences:** Keeping pure local chat in Class O preserves core offline utility during reserve exhaustion; placing it in Class M maximizes audit completeness at the cost of blocking local chat until reserve space is freed.
- **Exact User Decision Required:** Confirm the Class M / Class O classification and explicitly decide whether pure local chat (no tool calls) belongs in **Class O** or **Class M**.

### `G2-DEC-03`
- **Decision Identifier:** `G2-DEC-03`
- **Subject:** Logger Failure Alert Behavior and Non-Fallback Rules *(Affected WPs: `WP-5B-01`, `WP-5B-06` UI alert surface)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved; awaiting user decision)*
- **What Is Already Approved:** `DEC-5B-06` Points 3, 4, and 5 (temporarily block affected actions, continue safe ordinary functionality, alert the user when logging fails or the reserve is exhausted).
- **What Remains Undecided:** Exact alert behavior, UI alert surface (`AuditFallbackAlert`), prohibition on unprotected fallback paths, and remediation UX on disk/ACL/sharing errors (`ERROR_ACCESS_DENIED` `5`, `ERROR_SHARING_VIOLATION` `32`, disk full).
- **Proposed Engineering Options:**
  - *Proposed (`PROPOSED — NOT APPROVED`):* Never silently drop audit events or fall back to unprotected `%TEMP%`; set `AuditSinkState = Unavailable(reason_code)`, emit `AuditFallbackAlert` to `SCR-11` + global Top Bar, increment `blocked_mandatory_action_count`, and surface remediation actions (export/archive/delete old audit logs or free disk space).
  - *Alternatives:* Restrict alert to `SCR-11` only (no Top Bar), or display an immediate modal safe-mode interruption.
- **Operational and Security Consequences:** Refusing `%TEMP%` fallback prevents DACL bypass; persistent Top Bar + `SCR-11` alerting ensures failures are visible while Class O work continues.
- **Exact User Decision Required:** Confirm the proposed failure alert behavior and non-fallback rule, or specify preferred alert/remediation behavior.

### `G2-DEC-04`
- **Decision Identifier:** `G2-DEC-04`
- **Subject:** Recovery Procedure and Hysteresis Threshold *(Affected WPs: `WP-5B-01`)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved; awaiting user decision)*
- **What Is Already Approved:** `DEC-5B-06` Point 6 (resume affected functionality safely after logging capacity is restored).
- **What Remains Undecided:** Exact recovery trigger mechanism, pre-resume verification checks, and whether a hysteresis threshold is required before lifting temporary Class M blocks.
- **Proposed Engineering Options:**
  - *Proposed (`PROPOSED — NOT APPROVED`):* Event/action-triggered recovery (explicit user `Revalidate Audit Storage`, completed export-and-purge, or restart — no busy polling): re-verify Option C DACL, verify `used_bytes < 95 MiB` (**`95 MiB` recovery hysteresis — `PROPOSED — NOT APPROVED`**), write synthetic `AuditCapacityRestored` record via `CreateFileW` + `FlushFileBuffers`, then clear `AuditSinkState` to `Available`.
  - *Alternatives:* Zero hysteresis (`< 100 MiB`), larger hysteresis (e.g., `< 90 MiB`), or periodic background polling.
- **Operational and Security Consequences:** `95 MiB` (`5 MiB` hysteresis) prevents rapid block/unblock flapping near `100 MiB`; zero hysteresis risks immediate re-exhaustion on the next Class M event.
- **Exact User Decision Required:** Confirm the recovery sequence and **`95 MiB` hysteresis threshold** (or specify an alternative threshold/trigger).

### `G2-DEC-05`
- **Decision Identifier:** `G2-DEC-05`
- **Subject:** Emergency In-Memory Ring Buffer Capacity, Concurrent Writes, and Crash Recovery *(Affected WPs: `WP-5B-01`)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved; awaiting user decision)*
- **What Is Already Approved:** `DEC-5B-06` Points 2–5 (never silently delete records; temporarily block affected actions; alert on failure).
- **What Remains Undecided:** Exact emergency-buffer capacity and exhaustion behavior, concurrent write serialization details, and crash-recovery preservation of emergency metadata.
- **Proposed Engineering Options:**
  - *Proposed (`PROPOSED — NOT APPROVED`):* Single-writer serialized Rust channel/mutex owning the active `audit.log` handle (`FILE_SHARE_READ | FILE_SHARE_DELETE` to avoid `ERROR_SHARING_VIOLATION` `32` during `MoveFileExW` rotation), plus a bounded **`64–128` entry** (`PROPOSED — NOT APPROVED`) in-memory ring buffer of redacted audit structs (`AuditReserveExhausted` / `LoggerFailed` metadata for `SCR-11` display only; never bypasses Class M blocking or persists unredacted secrets).
  - *Alternatives:* Select an exact fixed entry count (e.g., `64` or `128`), a different capacity, or no in-memory ring buffer (status flags only).
- **Operational and Security Consequences:** A bounded ring buffer preserves recent failure context for `SCR-11` diagnostics with minimal RAM overhead and zero secret exposure, without weakening Class M fail-closed blocking; crash recovery cannot persist un-flushed in-memory ring entries.
- **Exact User Decision Required:** Confirm single-writer serialization and decide the exact emergency-buffer capacity (or no ring buffer) and exhaustion behavior.

### `G2-DEC-06`
- **Decision Identifier:** `G2-DEC-06`
- **Subject:** Retention (`90 Days`), Operational Quota (`400 MiB`), and Security Audit Reserve (`100 MiB`) Interaction Mechanics *(Affected WPs: `WP-5B-01`)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved Gate 2 Blocker)*
- **What Is Already Approved:** `DEC-5B-03` (`90-day` retention period, `25 MiB` max individual log file, `500 MiB` total quota = `400 MiB` operational logging allocation + `100 MiB` security audit reserve) and `DEC-5B-06` Point 2 (never silently delete security audit records). **The `90-day` retention period is already approved and is not reopened here.**
- **What Remains Undecided:**
  - **A. Operational logs (`400 MiB` allocation):** Rotation (`25 MiB`), archival, expiry (`> 90 days`), and quota-overflow behavior remain distinct. Specifically, **what happens when the `400 MiB` operational allocation fills while records are still `< 90 days` old** is an **explicit unresolved choice** — records younger than `90 days` must **not** be silently deleted merely because `400 MiB` is reached.
  - **B. Security audit records (`100 MiB` reserve):** The `100 MiB` reserve remains strictly separate from `400 MiB`. Retention expiry (`> 90 days`) makes records **eligible** for a separately approved purge policy (`G2-DEC-07`), and must **not** be interpreted as automatic permission to silently delete security audit records.
- **Proposed Engineering Options (`PROPOSED — NOT APPROVED`):**
  - *Operational logs (`400 MiB`) when `< 90 days` full:* (a) Alert user + pause/throttle verbose operational logging until user exports/archives/clears, (b) compress/archive eligible rotated operational files within quota while preserving `90-day` retention, or (c) user-approved operational overflow policy.
  - *Security audit logs (`100 MiB`):* Never silently delete `< 90-day` or `>= 90-day` records; `>= 90-day` eligibility is governed strictly by the purge authorization choice in `G2-DEC-07`.
- **Operational and Security Consequences:** Prevents an ambiguous "oldest-first" rule from silently deleting `< 90-day` operational or audit records before their approved `90-day` retention period expires, and prevents conflating `400 MiB` operational overflow with `100 MiB` security audit reserve exhaustion.
- **Exact User Decision Required:** Decide the unresolved **operational quota-overflow behavior when `400 MiB` fills with `< 90-day` records** (without contradicting `90-day` retention), and confirm the separation between `> 90-day` audit eligibility and purge authorization (`G2-DEC-07`).

### `G2-DEC-07`
- **Decision Identifier:** `G2-DEC-07`
- **Subject:** Purge Authorization Policy for `> 90-Day` Security Audit Records *(Affected WPs: `WP-5B-01`)*
- **Current Status:** `PROPOSED — NOT APPROVED` *(Unresolved Gate 2 Blocker)*
- **What Is Already Approved:** `DEC-5B-03` (`90-day` retention period) and `DEC-5B-06` Point 2 (never silently delete security audit records).
- **What Remains Undecided:** Whether automatic purge of eligible (`> 90-day`) security audit records is permitted under a disclosed, explicitly approved policy, whether archive/export is required first, or whether each individual purge operation requires explicit user approval.
- **Proposed Engineering Options (`PROPOSED — NOT APPROVED` — No Option Selected):**
  - *Option 1 — Explicit Approval for Each Purge Operation:* Never auto-delete even `> 90-day` security audit records; flag eligible `> 90-day` records in `SCR-11` as `EligibleForUserArchiveOrPurge` and require explicit user approval for each individual purge operation.
  - *Option 2 — One-Time Explicit Approval for a Clearly Disclosed Automatic Purge Policy (`> 90 Days` Only):* Any automatic purge of `> 90-day` records must **not** be invisible deletion and must explicitly enforce all of the following: (a) prior explicit user approval of the purge policy, (b) user-visible notice that eligible records will be purged, (c) a durable audit event describing the purge operation (where the audit system is available), (d) explicit scope and age range of records affected, (e) defined failure behavior if the purge or its audit record cannot be completed, (f) strict protection against purging records `< 90 days`, and (g) **no automatic purge merely because the `100 MiB` reserve is full**. *(If automatic purge cannot be reconciled with the approved non-silent deletion policy, that tension remains unresolved unless the user explicitly approves this disclosed policy.)*
  - *Option 3 — Archive/Export Before Purge:* Require user-confirmed export/archive of eligible `> 90-day` security audit records before any purge executes.
- **Operational and Security Consequences:** Option 1 guarantees zero automatic deletion of audit history even after `90 days`, placing manual cleanup responsibility on the user when `100 MiB` fills. Option 2 prevents indefinite lockup from expired `> 90-day` logs only under full disclosure, auditability, and prior explicit user policy approval. Option 3 ensures an offline copy exists prior to removal.
- **Exact User Decision Required:** Explicitly select **Option 1 (explicit approval per purge operation)**, **Option 2 (one-time explicit approval for the disclosed `> 90-day` automatic purge policy with all 7 safeguards)**, or **Option 3 (archive/export before purge)**.

---

## 4. Other Open Gate 0 / MP-5B Decisions (Outside `DEC-5B-06`, Affecting Downstream WPs)

- **`DEC-5B-01`** (SQLite anti-rollback & trust-anchor strategy — `USER DECISION REQUIRED`, blocks `WP-5B-05` and indirectly `WP-5B-07` hard-cap claim).
- **`DEC-5B-02`** (Cloud image-generation spending thresholds & policy — `USER DECISION REQUIRED`, blocks `WP-5B-07` only).
- **`DEC-5B-04`** (`EventRouter` deferred queue max depth & expiry TTL — `USER DECISION REQUIRED`, blocks `WP-5B-05`).
- **Pending Later Selections & Outstanding Validation Under Approved `UD-MP4B-001`–`003`:** `UD-MP4B-001` Alternative B lifecycle validation (`OUTSTANDING`), `UD-MP4B-002` numeric memory reserve (`NOT APPROVED` pending evidence and later user decision), `UD-MP4B-003` final Coordinator model (`NOT SELECTED` pending user choice).
