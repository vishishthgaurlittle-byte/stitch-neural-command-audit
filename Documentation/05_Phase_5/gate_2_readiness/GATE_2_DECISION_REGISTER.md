# KAATYA — Phase 5 Gate 2 Decision Register

**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit`  
**Branch:** `main`  
**Date:** `2026-12-04` *(Revised `2026-12-05`)*  
**Gate 1 Evidence Baseline:** `62876853b6491bbdfdd3a3ec4f541871cd3e764e` (`CLOSED — ACCEPTED WITH OBSERVATION`)  
**Prior Gate 0/Gate 2 Documentation Revision:** `4b84419f5efd40565559ae68874fec142dd84b69`  
**Gate 0 Status:** **`NOT PASSED`**  
**Gate 1 Status:** **`CLOSED — ACCEPTED WITH OBSERVATION`**  
**Gate 2 Status:** **`NOT PASSED`** *(Remaining Gate 2 decisions `G2-DEC-02`–`07` are `PENDING USER APPROVAL`)*  
**MP-5B Planning Documentation:** **`CLOSED — USER ACCEPTED`**

---

## 1. Purpose

This register separates **user-approved design decisions** (`APPROVED — USER CONFIRMED — DESIGN ONLY` / `USER APPROVED — DESIGN POLICY ONLY`) from **remaining unresolved Gate 2 decisions** (`PENDING USER APPROVAL`).

All approved items below are **design-policy decisions only** — they do **not** authorize implementation (`WP-5B-01` through `WP-5B-07` remain `NOT AUTHORIZED`), testing against production systems, or changes to application behavior. No recommendation marked `PENDING USER APPROVAL` may be treated as approved until explicitly confirmed by the user.

---

## 2. Approved Design Decisions (`DESIGN POLICY ONLY` — Implementation `NOT AUTHORIZED`)

Do **not** reopen or ask the user to reapprove these settled decisions:

| Decision ID | Authoritative Approved Design Policy | Status | Implementation Status |
|---|---|---|---|
| `DEC-5B-03` | **Logging policy:** Retention period **`90 days`**; maximum individual log file **`25 MiB`**; total logging quota **`500 MiB`**; operational logging allocation **`400 MiB`**; security audit reserve **`100 MiB`** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-05` | **DACL policy (`Option C`):** Current KAATYA user, `SYSTEM`, and `Administrators` permitted; protected DACL (`PROTECTED_DACL_SECURITY_INFORMATION`); inheritance disabled; explicit ACEs only; owner SID == current user SID; **no broad-access ACEs** (`Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`) | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-06` | **Six-point audit-capacity safeguards:** (1) Warn before the `100 MiB` security audit reserve fills; (2) Never silently delete security audit records; (3) Temporarily block security-sensitive actions requiring unavailable audit recording; (4) Continue safe ordinary functionality wherever possible; (5) Alert the user when logging fails or the reserve is exhausted; (6) Resume affected functionality safely after logging capacity is restored | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `G2-DEC-01` | **Pre-exhaustion warning thresholds:** Security audit reserve capacity **`100 MiB`**; early warning threshold **`75 MiB` (`75%`)**; critical warning threshold **`90 MiB` (`90%`)**; at **`100 MiB`** exhaustion, apply the existing six approved `DEC-5B-06` safeguards | **`USER APPROVED — DESIGN POLICY ONLY`** | `NOT AUTHORIZED` |
| `UD-MP4B-001`–`005` | **Approved Project Directions (NOT `USER DECISION REQUIRED`):** `UD-MP4B-001` Alternative B Coordinator residency is **approved** (lifecycle validation `OUTSTANDING`); `UD-MP4B-002` test-first memory policy is **approved** (numeric reserve `NOT APPROVED` pending evidence and later user decision); `UD-MP4B-003` test-all-three Coordinator candidates policy is **approved** (all 3 tested; final selection `NOT SELECTED`); `UD-MP4B-004` review security plan before building is **approved**; `UD-MP4B-005` hybrid online-first image generation, local later is **approved** | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |

---

## 3. Remaining Unresolved Gate 2 Decisions (`G2-DEC-02` through `G2-DEC-07` — `PENDING USER APPROVAL`)

*(Note: `G2-DEC-01` is recorded above as `USER APPROVED — DESIGN POLICY ONLY`.)*

### `G2-DEC-02` — Mandatory-Audit vs. Ordinary-Operation Classification
- **Status:** **`PENDING USER APPROVAL`** *(Affected WPs: `WP-5B-01`, `WP-5B-03`, `WP-5B-04`, `WP-5B-05`, `WP-5B-07`)*
- **Exact Unresolved Question:** Which actions belong in **Class M** (mandatory audit; temporarily blocked when `AUDIT_UNAVAILABLE`) versus **Class O** (safe ordinary functionality; allowed when `AUDIT_UNAVAILABLE`), specifically including whether **pure local chat inference with no tool calls** belongs in Class O or Class M.
- **Recommended Default & Safety Implications:** Classify tool-call execution/auth (`WP-5B-04`), sidecar lifecycle/key rotation/auth faults (`WP-5B-03`, `WP-5B-05`), DACL verification failures (`WP-5B-01`), cloud image-gen consent/DPAPI/dispatch (`WP-5B-07`), and security policy/credential changes (`SCR-10`) as **Class M**; classify read-only UI navigation, viewing `SCR-11` history, user-initiated audit export/archive/cleanup, and **pure local chat inference without tool calls** as **Class O**. *Safety implication:* Preserves offline local chat utility during reserve exhaustion while still blocking all security-sensitive mutations and external actions fail-closed.
- **Alternatives & Trade-Offs:**
  - *Alternative A:* Place pure local chat inference in **Class M** (maximizes audit completeness, but blocks all local chat whenever the `100 MiB` audit reserve is full).
  - *Alternative B:* Narrow or expand specific Class M action categories.
- **Dependencies on `DEC-5B-06` & Approved Policies:** Implements `DEC-5B-06` Safeguards 3 & 4 (temporarily block security-sensitive actions requiring unavailable audit recording; continue safe ordinary functionality wherever possible).

### `G2-DEC-03` — Logger Failure Detection, Fallback, and User Alerts
- **Status:** **`PENDING USER APPROVAL`** *(Affected WPs: `WP-5B-01`, `WP-5B-06` UI alert surface)*
- **Exact Unresolved Question:** What exact failure detection, non-fallback rule, and user alert mechanism should apply when disk/ACL/sharing errors (`ERROR_ACCESS_DENIED` `5`, `ERROR_SHARING_VIOLATION` `32`, disk full) prevent writing to the security audit log?
- **Recommended Default & Safety Implications:** Never silently drop audit events and never fall back to unprotected `%TEMP%`; transition `AuditSinkState = Unavailable(reason_code)`, emit `AuditFallbackAlert` to both `SCR-11` and the global Top Bar, increment `blocked_mandatory_action_count`, and surface user remediation actions (export/archive/clear eligible audit logs or free disk space). *Safety implication:* Refusing `%TEMP%` fallback prevents `DEC-5B-05` Option C DACL bypass; dual Top Bar + `SCR-11` alerting prevents silent failure modes.
- **Alternatives & Trade-Offs:**
  - *Alternative A:* Restrict alerts to `SCR-11` only (lower UI noise, higher risk user misses why Class M actions are blocked).
  - *Alternative B:* Trigger an immediate blocking modal dialog on failure (highest visibility, interrupts Class O work).
- **Dependencies on `DEC-5B-06` & Approved Policies:** Implements `DEC-5B-06` Safeguards 2, 3, 4, & 5 and preserves `DEC-5B-05` Option C DACL isolation.

### `G2-DEC-04` — Recovery Behavior and Hysteresis
- **Status:** **`PENDING USER APPROVAL`** *(Affected WPs: `WP-5B-01`)*
- **Exact Unresolved Question:** What recovery trigger, pre-resume verification steps, and hysteresis threshold should govern lifting temporary Class M blocks after logging capacity is restored?
- **Recommended Default & Safety Implications:** Event/action-triggered recovery (explicit `Revalidate Audit Storage` action, completed export-and-purge, or restart — no busy polling): re-verify `DEC-5B-05` Option C DACL, verify `used_bytes < 95 MiB` (**`95 MiB` hysteresis — recommended default only, `PENDING USER APPROVAL`**), write a synthetic `AuditCapacityRestored` record via `CreateFileW` + `FlushFileBuffers`, then clear `AuditSinkState` to `Available`. *Safety implication:* `5 MiB` hysteresis (`95 MiB`) prevents rapid block/unblock flapping near `100 MiB` and ensures the sink is genuinely writable before resuming Class M actions.
- **Alternatives & Trade-Offs:**
  - *Alternative A:* Zero hysteresis (`< 100 MiB` — risks immediate re-exhaustion on the next Class M event).
  - *Alternative B:* Larger hysteresis (e.g., `< 90 MiB` — requires freeing more space before recovery).
  - *Alternative C:* Periodic background polling (adds background I/O on HDD).
- **Dependencies on `DEC-5B-06` & Approved Policies:** Implements `DEC-5B-06` Safeguard 6 (resume affected functionality safely after logging capacity is restored) and `DEC-5B-05` Option C DACL invariants.

### `G2-DEC-05` — Emergency Audit Buffer and Concurrent-Write Handling
- **Status:** **`PENDING USER APPROVAL`** *(Affected WPs: `WP-5B-01`)*
- **Exact Unresolved Question:** How should concurrent audit writers be serialized, and what exact capacity and exhaustion behavior should govern the bounded in-memory emergency buffer for failure diagnostics while disk logging is unavailable?
- **Recommended Default & Safety Implications (`PENDING USER APPROVAL`):**
  - Use a single-writer serialized Rust channel/mutex owning the active `audit.log` handle (`FILE_SHARE_READ | FILE_SHARE_DELETE` to avoid `ERROR_SHARING_VIOLATION` `32` during `MoveFileExW` rotation).
  - Maintain a bounded **`64`-entry maximum** in-memory emergency buffer holding **redacted diagnostic metadata only** (`AuditReserveExhausted` / `LoggerFailed` context for `SCR-11` display); never treat this buffer as a replacement for durable security audit records.
  - On capacity exhaustion, **retain existing entries**, increment a **bounded overflow indicator**, and **keep Class M actions blocked** while durable audit recording is unavailable.
  - Enforce **no unbounded memory growth**.
  - *Safety implication:* Eliminates concurrent-writer rotation races and bounds RAM usage while preserving initial failure diagnostics without leaking secrets or weakening Class M fail-closed blocking.
- **Alternatives & Trade-Offs:**
  - *Alternative A:* Larger fixed entry capacity (e.g., `128` entries) or overwrite-oldest ring behavior (increases RAM or loses earliest failure trigger).
  - *Alternative B:* No in-memory emergency buffer (status flags only — minimal RAM, less diagnostic context in `SCR-11`).
- **Dependencies on `DEC-5B-06` & Approved Policies:** Supports `DEC-5B-06` Safeguards 2–5 and `DEP-5B-03` `MoveFileExW` sharing behavior observed in Gate 1.

### `G2-DEC-06` — Operational Log Quota Overflow Behavior (Preserving `400 MiB` Quota & `90-Day` Retention)
- **Status:** **`PENDING USER APPROVAL`** *(Affected WPs: `WP-5B-01`)*
- **Exact Unresolved Question:** What should happen when the **`400 MiB` operational log allocation** fills while operational records are still younger than **`90 days`**, preserving both `DEC-5B-03` `90-day` retention and isolation from the `100 MiB` security audit reserve? *(The `90-day` retention period under `DEC-5B-03` is already approved and is NOT reopened.)*
- **Recommended Default & Safety Implications (`PENDING USER APPROVAL`):**
  - Keep `400 MiB` operational logging and the `100 MiB` security audit reserve strictly isolated.
  - **Never delete operational records younger than `90 days` merely because the `400 MiB` allocation is full.**
  - When `400 MiB` fills with `< 90-day` operational logs, **alert the user** and **throttle/pause verbose, nonessential operational logging** (while preserving `25 MiB` rotation and `100 MiB` security audit logging).
  - Permit **archival/export to reclaim local space only when the records remain preserved in an approved archive** (unarchived early deletion is not an ordinary cleanup option).
  - *Safety implication:* Preserves `DEC-5B-03` `90-day` retention without unarchived early deletion and keeps `100 MiB` security audit capacity unaffected.
- **Alternatives & Trade-Offs:**
  - *Alternative A:* Automatic local compression of rotated `< 90-day` operational files within `400 MiB` (reclaims space while preserving `90-day` retention, adds CPU/I/O overhead).
  - *Alternative B:* Halt all operational logging immediately at `400 MiB` without throttling (simpler, but drops even high-priority operational diagnostics until archived).
- **Dependencies on `DEC-5B-06` & Approved Policies:** Preserves `DEC-5B-03` (`90-day` retention, `25 MiB` max file, `400 MiB` operational / `100 MiB` security audit split) and `DEC-5B-06` Safeguard 2 (never silently delete security audit records).

### `G2-DEC-07` — Security Audit Record Purge Policy for Records Older Than `90 Days`
- **Status:** **`PENDING USER APPROVAL`** *(Affected WPs: `WP-5B-01`)*
- **Exact Unresolved Question:** How should security audit records strictly older than **`90 days`** be handled — specifically whether each individual purge requires explicit user approval, whether archive/export is required first, or whether a clearly disclosed one-time automatic purge policy for `> 90-day` records is permitted? *(Filling the `100 MiB` reserve NEVER automatically authorizes purging.)*
- **Recommended Default & Safety Implications:** **Option 1 — Explicit approval for each purge operation** (flag `> 90-day` records in `SCR-11` as `EligibleForUserArchiveOrPurge` and require explicit user confirmation per purge; never auto-delete). *Safety implication:* Strictly satisfies `DEC-5B-06` Safeguard 2 (never silently delete security audit records) with zero risk of unintended automatic deletion.
- **Alternatives & Trade-Offs:**
  - *Alternative A (Option 2 — One-Time Explicit Policy Approval for Disclosed `> 90-Day` Auto-Purge):* Reduces manual cleanup when records exceed `90 days`, **only** if the policy enforces all 7 safeguards: (a) prior explicit user approval, (b) user-visible notice before/when purging, (c) durable audit event describing the purge (where audit sink is available), (d) explicit scope and age range, (e) defined failure behavior if purge/audit fails, (f) strict protection against purging `< 90-day` records, and (g) no automatic purge merely because `100 MiB` is full. *(If automatic purge is viewed as conflicting with non-silent deletion, it remains excluded unless explicitly approved.)*
  - *Alternative B (Option 3 — Archive/Export Before Purge):* Guarantees an offline backup copy before removal, adding a mandatory export step.
- **Dependencies on `DEC-5B-06` & Approved Policies:** Directly governed by `DEC-5B-06` Safeguard 2 (never silently delete security audit records) and `DEC-5B-03` (`90-day` retention, `100 MiB` reserve).

---

## 4. Consolidated User Decision Sheet (`G2-DEC-02` through `G2-DEC-07` — All `PENDING USER APPROVAL`)

*(None of the six decisions below are approved; selecting or modifying any item requires explicit user confirmation.)*

| ID | Status | Recommended Default | Alternatives | Consequences / Trade-Offs |
|---|---|---|---|---|
| `G2-DEC-02` | `PENDING USER APPROVAL` | Class M (tool calls, lifecycle/auth faults, DACL failures, cloud dispatch, security settings) vs. Class O (UI nav, `SCR-11` view/export, **pure local chat without tools**) | Place pure local chat without tools in Class M; or adjust Class M/O boundaries | Default preserves offline local chat when `100 MiB` audit reserve is full while blocking security-sensitive actions; Class M alternative blocks all chat on reserve exhaustion |
| `G2-DEC-03` | `PENDING USER APPROVAL` | Fail closed for mandatory Class M audit; **no unprotected `%TEMP%` fallback**; visible `AuditFallbackAlert` on **`SCR-11` and Top Bar** | `SCR-11`-only alert (no Top Bar); or blocking modal dialog | Default prevents `DEC-5B-05` DACL bypass and avoids silent failure; `SCR-11`-only reduces visibility; modal interrupts Class O work |
| `G2-DEC-04` | `PENDING USER APPROVAL` | Event-triggered recovery (no busy polling), `DEC-5B-05` Option C DACL revalidation, **`< 95 MiB` usage** before resuming Class M, synthetic `AuditCapacityRestored` write | Zero hysteresis (`< 100 MiB`); `< 90 MiB` margin; periodic background polling | `95 MiB` prevents rapid block/unblock flapping near `100 MiB`; zero hysteresis risks immediate re-exhaustion; polling adds HDD I/O |
| `G2-DEC-05` | `PENDING USER APPROVAL` | **`64`-entry** redacted diagnostic buffer, single-writer serialized handle, **retain existing entries + bounded overflow indicator** on exhaustion (no unbounded RAM; Class M stays blocked) | `128`-entry buffer; overwrite-oldest ring; no emergency buffer (status flags only) | `64`-entry retain-existing bounds RAM and preserves initial failure trigger without replacing durable audit records; no buffer loses diagnostic context |
| `G2-DEC-06` | `PENDING USER APPROVAL` | Preserve `90-day` operational records; **alert user and throttle/pause verbose logging** at `400 MiB`; **archive/export to an approved archive before early local removal** (never delete `< 90-day` logs unarchived; keep `100 MiB` isolated) | Automatic local compression within `400 MiB`; immediate hard stop of all operational logging at `400 MiB` | Default protects `DEC-5B-03` `90-day` retention and `100 MiB` audit reserve without unarchived early deletion; compression adds CPU/I/O |
| `G2-DEC-07` | `PENDING USER APPROVAL` | **Explicit user approval for each purge** of security audit records `> 90 days`; **no automatic purge** | One-time explicit policy approval for disclosed `> 90-day` auto-purge (7 safeguards); mandatory archive/export before purge | Default guarantees zero unintended automatic deletion; requires manual user purge when `> 90-day` logs accumulate |

---

## 5. Remaining Gate 0 Open Decisions & Validation Gaps

- **Unresolved Gate 0 User Decisions (`USER DECISION REQUIRED`):** `DEC-5B-01` (SQLite anti-rollback), `DEC-5B-02` (cloud image-gen spending policy), `DEC-5B-04` (`EventRouter` queue depth/TTL).
- **Remaining Validation & Selection Gaps:** Alternative B lifecycle validation (`UD-MP4B-001` `OUTSTANDING`), numeric memory reserve determination (`UD-MP4B-002` `NOT APPROVED`), final Coordinator model selection (`UD-MP4B-003` `NOT SELECTED`), and remaining unverified dependency subcomponents `DEP-5B-01` through `DEP-5B-05` (`DEP-5B-06` `OUT OF SCOPE`).
