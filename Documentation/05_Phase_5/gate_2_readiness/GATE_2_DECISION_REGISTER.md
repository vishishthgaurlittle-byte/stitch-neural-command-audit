# KAATYA — Phase 5 Gate 2 Decision Register

**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit`  
**Branch:** `main`  
**Baseline Commit:** `62876853b6491bbdfdd3a3ec4f541871cd3e764e`  
**Gate 0 Status:** `NOT PASSED`  
**Gate 2 Status:** `NOT PASSED` (unresolved Gate 2 decisions remain `PROPOSED`)

---

## 1. Purpose

This register separates **already user-approved design decisions** (`APPROVED — USER CONFIRMED — DESIGN ONLY`) from **unresolved Gate 2 engineering and policy choices** (`PROPOSED`) derived from `DEC5B06_ENGINEERING_SPECIFICATION.md` and Gate 0 planning documents.

All approved items below are **approved design policy only** — they do **not** authorize implementation of any work package (`WP-5B-01` through `WP-5B-07`). No item marked `PROPOSED` may be treated as approved or implemented until explicitly confirmed by the user.

---

## 2. Previously Approved Decisions (`APPROVED — USER CONFIRMED — DESIGN ONLY`)

| Decision ID | Authoritative Approved Design Policy | Status | Implementation Status |
|---|---|---|---|
| `DEC-5B-03` | **Logging and storage policy:** `90-day` retention; maximum individual log file size `25 MiB`; total storage quota `500 MiB` (`400 MiB` ordinary operational logs allocation + `100 MiB` reserved security audit allocation) | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-05` | **DACL policy (`Option C`):** Current KAATYA user, `SYSTEM`, and `Administrators` permitted; protected DACL (`PROTECTED_DACL_SECURITY_INFORMATION`); inheritance disabled; explicit ACEs only; owner SID == current user SID; **no broad-access ACEs** (`Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`) | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |
| `DEC-5B-06` | **Six-point security-audit-reserve exhaustion policy:** (1) Warn the user before the `100 MiB` security audit reserve fills; (2) Never silently delete security audit records; (3) If required audit recording is unavailable, temporarily block security-sensitive actions that require it; (4) Continue safe ordinary functionality wherever possible; (5) Alert the user when logging fails or the reserve is exhausted; (6) Safely resume affected functionality after logging capacity is restored | `APPROVED — USER CONFIRMED — DESIGN ONLY` | `NOT AUTHORIZED` |

---

## 3. Unresolved Gate 2 Decisions (`PROPOSED` — Awaiting User Decision)

Note: The **`90-day` retention requirement** itself is **already approved** under `DEC-5B-03` and is **not** re-asked below. What remains unresolved is the precise expiry/deletion/archival/capacity-management mechanics for records reaching or exceeding `90 days`, along with the engineering parameters in `DEC5B06_ENGINEERING_SPECIFICATION.md`.

### `G2-DEC-01` — Pre-Exhaustion Warning Thresholds (`WP-5B-01`, `WP-5B-06` UI alert surface)
- **What is already approved:** `DEC-5B-06` Point 1 (warn the user before the `100 MiB` security audit reserve fills) and `DEC-5B-03` (`100 MiB` reserve, `25 MiB` max per-file rotation).
- **What remains undecided:** Exact numeric fill percentages/sizes for early warning and critical escalation, and whether escalation is two-tier or single-tier.
- **Proposed option and alternatives:**
  - *Proposed:* Two-tier warnings at **`75%` (`75 MiB`)** non-blocking banner (`AuditReserveWarning`) and **`90%` (`90 MiB`)** persistent high-visibility Top Bar + `SCR-11` alert (`AuditReserveCritical`), with blocking at `>= 100 MiB`.
  - *Alternatives:* Single warning threshold (e.g., `80%` or `90%`), or earlier warning (e.g., `50%`/`75%`) / configurable thresholds.
- **Consequences and trade-offs:** `75%`/`90%` aligns cleanly with `25 MiB` file rotation (`4` files max in `100 MiB`) without premature alarm; a higher-only threshold leaves less time before Class M blocking begins.
- **Exact user decision required:** Confirm `75%` and `90%` warning thresholds, or specify alternative warning thresholds.
- **Classification:** Policy + UI/operational parameter (`PROPOSED`).

### `G2-DEC-02` — Mandatory-Audit Action Classification: Class M vs. Class O (`WP-5B-01`, `WP-5B-03`, `WP-5B-04`, `WP-5B-05`, `WP-5B-07`)
- **What is already approved:** `DEC-5B-06` Points 3 & 4 (temporarily block security-sensitive actions when required audit recording is unavailable; continue safe ordinary functionality wherever possible).
- **What remains undecided:** Exact boundary between **Class M** (mandatory audit; temporarily blocked when `AUDIT_UNAVAILABLE`) and **Class O** (safe ordinary functionality; allowed when `AUDIT_UNAVAILABLE`), specifically including whether **pure local chat inference with no tool calls** belongs in Class O or Class M.
- **Proposed option and alternatives:**
  - *Proposed:* **Class M** = tool call execution/auth (`WP-5B-04`), sidecar lifecycle/key rotation/auth faults (`WP-5B-03`, `WP-5B-05`), DACL failures (`WP-5B-01`), cloud image-gen consent/DPAPI/dispatch (`WP-5B-07`), security policy/credential changes (`SCR-10`). **Class O** = read-only UI navigation, viewing `SCR-11` history, user-initiated audit export/archive/cleanup, and **pure local chat inference without tool calls**.
  - *Alternatives:* Place pure local chat inference in **Class M** (block all inference when audit logging is unavailable), or narrow/expand specific Class M items.
- **Consequences and trade-offs:** Placing pure local chat in Class O preserves core offline utility during reserve exhaustion; placing it in Class M maximizes audit completeness at the cost of blocking local chat until reserve space is freed.
- **Exact user decision required:** Confirm the proposed Class M / Class O boundary and explicitly decide whether pure local chat (no tool calls) is **Class O** or **Class M**.
- **Classification:** Security policy (`PROPOSED`).

### `G2-DEC-03` — Logger Failure Alerting & Fallback Behavior (`WP-5B-01`, `WP-5B-06` UI alert surface)
- **What is already approved:** `DEC-5B-06` Points 3, 4, and 5 (temporarily block affected security-sensitive actions, continue safe ordinary functionality, alert the user on logging failure or reserve exhaustion).
- **What remains undecided:** Exact atomic state transition, UI alert surface/channel (`AuditFallbackAlert`), prohibition on unprotected fallback paths, and remediation UX when disk/ACL/sharing errors (`ERROR_ACCESS_DENIED` `5`, `ERROR_SHARING_VIOLATION` `32`, disk full) occur.
- **Proposed option and alternatives:**
  - *Proposed:* Never silently drop audit events or fall back to unprotected `%TEMP%`; set `AuditSinkState = Unavailable(reason_code)`, emit `AuditFallbackAlert` to `SCR-11` + global Top Bar, increment `blocked_mandatory_action_count`, and surface user remediation actions (export/archive/delete old audit logs or free disk space).
  - *Alternatives:* Restrict alert to `SCR-11` only (no Top Bar), or trigger immediate safe-mode modal interruption.
- **Consequences and trade-offs:** Refusing `%TEMP%` fallback prevents DACL bypass; persistent Top Bar + `SCR-11` visibility ensures the user notices silent failure modes while continuing Class O work.
- **Exact user decision required:** Confirm the proposed failure alerting behavior and non-fallback rule, or specify preferred alert/remediation behavior.
- **Classification:** Implementation detail implementing approved `DEC-5B-06` policy (`PROPOSED`).

### `G2-DEC-04` — Recovery Procedure & Hysteresis Threshold (`WP-5B-01`)
- **What is already approved:** `DEC-5B-06` Point 6 (safely resume affected functionality after logging capacity is restored).
- **What remains undecided:** Exact recovery trigger mechanism, pre-resume checks (DACL re-verification + synthetic `AuditCapacityRestored` write), and hysteresis threshold to prevent flapping near `100 MiB`.
- **Proposed option and alternatives:**
  - *Proposed:* Event/action-triggered recovery (explicit user `Revalidate Audit Storage`, completed export-and-purge, or restart — no busy polling): re-verify Option C DACL, verify `used_bytes < 95 MiB` (**`5 MiB` hysteresis**), write synthetic `AuditCapacityRestored` record via `CreateFileW` + `FlushFileBuffers`, then clear `AuditSinkState` to `Available`.
  - *Alternatives:* Zero hysteresis (`< 100 MiB`), larger hysteresis (e.g., `< 90 MiB` / `10 MiB` margin), or periodic background polling.
- **Consequences and trade-offs:** `95 MiB` (`5 MiB` hysteresis) prevents rapid block/unblock oscillation at `100 MiB` while requiring minimal freed space; zero hysteresis risks immediate re-exhaustion on the next Class M event.
- **Exact user decision required:** Confirm the recovery sequence and **`95 MiB` hysteresis threshold** (or specify an alternative threshold/trigger).
- **Classification:** Implementation detail (`PROPOSED`).

### `G2-DEC-05` — Emergency In-Memory Ring Buffer & Concurrent Write Serialization (`WP-5B-01`)
- **What is already approved:** `DEC-5B-06` Points 2–5 (never silently delete records; alert on failure; maintain safe operation).
- **What remains undecided:** Exact capacity of the bounded in-memory emergency ring buffer for failure diagnostics while disk logging is unavailable, and single-writer handle serialization (`FILE_SHARE_READ | FILE_SHARE_DELETE`).
- **Proposed option and alternatives:**
  - *Proposed:* Single-writer serialized Rust channel/mutex owning the active `audit.log` handle (`FILE_SHARE_READ | FILE_SHARE_DELETE` to avoid `ERROR_SHARING_VIOLATION` `32` during `MoveFileExW` rotation), plus a bounded **`64–128` entry** in-memory ring buffer of redacted audit structs (`AuditReserveExhausted` / `LoggerFailed` metadata for `SCR-11` display only; never bypasses Class M blocking or persists unredacted secrets).
  - *Alternatives:* Fixed capacity (choose exact number, e.g., `64` or `128`), smaller/larger ring buffer, or no in-memory ring buffer (status flags only).
- **Consequences and trade-offs:** `64–128` entries preserve recent failure context for `SCR-11` diagnostics with negligible RAM overhead and zero secret exposure, without weakening Class M fail-closed blocking.
- **Exact user decision required:** Confirm single-writer serialization and select/confirm the exact emergency ring buffer size (e.g., `64`, `128`, or another value / none).
- **Classification:** Implementation detail (`PROPOSED`).

### `G2-DEC-06` & `G2-DEC-07` — Retention-Expiry Mechanics (`> 90 Days`) vs. `100 MiB` Reserve & Purge Authorization (`WP-5B-01`)
- **What is already approved:**
  - `DEC-5B-03`: `90-day` retention period, `25 MiB` max file size, `400 MiB` ordinary operational logs, `100 MiB` reserved security audit logs.
  - `DEC-5B-06` Point 2: Never silently delete security audit records to make room.
- **What remains undecided:**
  1. **Ordinary operational logs (`400 MiB`):** Confirm whether `> 90-day` / oldest-first automatic rotation & purge within `400 MiB` is acceptable.
  2. **Security audit logs (`100 MiB`) reaching/exceeding `90 days`:** Whether deletion/purge of `> 90-day` security audit records is permitted at all, and **under what authorization** — specifically clarifying whether `G2-DEC-07` means **(a) one-time approval of an automatic `> 90-day` purge policy** or **(b) explicit user approval required for each purge operation** (strict non-silent deletion). *(Records `< 90 days` are never silently deleted under either option.)*
- **Proposed options and alternatives:**
  - *Option 1 (Strict Per-Purge User Approval):* Never auto-delete even `> 90-day` security audit records; flag them in `SCR-11` as `EligibleForUserArchiveOrPurge` requiring explicit user export/confirmation for each purge operation.
  - *Option 2 (One-Time Policy Approval for `> 90-Day` Auto-Purge):* Allow automatic purge of security audit records strictly older than `90 days` **only** if the user grants one-time policy approval at Gate 2 (still never deleting `< 90-day` records to make room).
  - *Option 3 (Hybrid):* Auto-archive/export prompt before purge, or manual-only purge with no auto-expiry deletion.
- **Consequences and trade-offs:** Option 1 guarantees zero automatic deletion of audit history even after `90 days`, but places manual cleanup responsibility on the user when `100 MiB` fills. Option 2 prevents indefinite lockup from expired `> 90-day` logs if the user explicitly prefers automated expiry cleanup after `90 days`.
- **Exact user decision required:** Decide between **Option 1 (explicit approval per purge operation)**, **Option 2 (one-time Gate 2 policy approval for `> 90-day` auto-purge)**, or an alternative, and confirm ordinary `400 MiB` log rotation/purge behavior.
- **Classification:** Policy (`PROPOSED`).

---

## 4. Other Open Gate 0 / MP-5B Decisions (Outside `DEC-5B-06`, Affecting Downstream WPs)

These remain `USER DECISION REQUIRED` in `GATE_0_USER_DECISIONS_AND_BLOCKERS.md` and do not block `WP-5B-01`:
- **`DEC-5B-01`** (SQLite anti-rollback & trust-anchor strategy — blocks `WP-5B-05` and indirectly `WP-5B-07` hard-cap claim).
- **`DEC-5B-02`** (Cloud image-gen spending thresholds & policy — blocks `WP-5B-07` only).
- **`DEC-5B-04`** (`EventRouter` deferred queue max depth & expiry TTL — blocks `WP-5B-05`).
