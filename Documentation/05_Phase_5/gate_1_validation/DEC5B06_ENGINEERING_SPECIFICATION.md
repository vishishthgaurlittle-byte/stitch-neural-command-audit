# DEC-5B-06 ENGINEERING SPECIFICATION — SECURITY AUDIT-RESERVE EXHAUSTION POLICY

- **Document ID:** `P5-GATE1-SPEC-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Status:** **`DOCUMENTATION-ONLY SPECIFICATION — NOT IMPLEMENTED / NOT TESTED`**
- **Authoritative Approved Policy (`DEC-5B-06 — APPROVED — USER CONFIRMED — DESIGN ONLY`):**
  1. Warn the user before the `100 MiB` security audit reserve becomes full.
  2. Never silently delete security audit records to make room.
  3. If required audit recording is unavailable, temporarily block security-sensitive actions that require that audit record.
  4. Continue safe ordinary functionality wherever possible.
  5. Alert the user when logging fails or the security reserve is exhausted.
  6. Resume affected functionality safely after logging capacity is restored.
- **Preserved `DEC-5B-03` Allocation (`APPROVED — USER CONFIRMED — DESIGN ONLY`):** `90 days` retention · `25 MiB` max individual file · `500 MiB` total quota (`400 MiB` ordinary operational logs + `100 MiB` reserved security audit logs).

---

## 1. Security Audit Warning Thresholds & Escalation (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`)
- **Proposed Threshold Tiers (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`):**
  - **Tier 1 — Early Warning (`75%` of `100 MiB` = `75 MiB`):** Emit non-blocking UI banner + `SCR-11` notice (`AuditReserveWarning`) recommending user export/archive/clear eligible audit logs.
  - **Tier 2 — Critical Escalation (`90%` of `100 MiB` = `90 MiB`):** Persistent high-visibility alert in Top Bar + `SCR-11` (`AuditReserveCritical`), warning that security-sensitive actions will block at `100 MiB`.
  - **Tier 3 — Exhaustion (`>= 100 MiB` or unwritable audit file):** Transition audit sink state to `AUDIT_EXHAUSTED` / `AUDIT_UNAVAILABLE` and trigger mandatory blocking per Section 2.
- **Trade-Off:** `75%` / `90%` gives notice on a `25 MiB` per-file rotation scheme (`4` files max in `100 MiB`), while avoiding premature alarm during normal operation. These values are **proposals only**, not approved policy.

## 2. Mandatory-Audit Action Classification (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`)
The following action classification is **`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`** (not yet approved security policy):
- **Proposed Class M (Mandatory Audit — Blocked Fail-Closed When `AUDIT_UNAVAILABLE`):**
  - Tool call execution and authorization checks (`SEC-SC-16-PROPOSED`, `17-PROPOSED`), especially workspace writes/deletes and confirmation-token verification.
  - Sidecar lifecycle transitions, bearer-key generation/rotation/failure, and `401/403` auth faults (`SEC-SC-03`, `04`, `14`, `18-PROPOSED`).
  - Windows DACL verification failures (`SEC-SC-22-PROPOSED`, `25-PROPOSED`).
  - Cloud image-generation consent approvals, DPAPI key changes, and outbound dispatches (`SEC-SC-24-PROPOSED`).
  - Security policy or integration credential changes (`SCR-10`).
- **Proposed Class O (Ordinary Safe Functionality — Allowed When `AUDIT_UNAVAILABLE`):**
  - Read-only local UI navigation (`SCR-01`–`SCR-13`), viewing existing `SCR-11` audit history, user-initiated audit export/archive/cleanup, and non-mutating local chat inference if no tool/cloud/lifecycle security boundary is crossed.
- **Open Classification Question (`REQUIRES GATE 2 USER CONFIRMATION`):** Whether pure local chat inference with *no* tool calls belongs in Class O or Class M.

## 3. Logger Failure & Fallback Alert Behavior (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`)
- **Failure Modes Covered:** `100 MiB` reserve full, `A:`/`%LOCALAPPDATA%` disk full, Win32 `ERROR_ACCESS_DENIED` (`5`), or `ERROR_SHARING_VIOLATION` (`32`, observed in Gate 1 `DEP-5B-03` probe).
- **Proposed Behavior (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`):**
  1. Never silently drop security audit events or fall back to unprotected `%TEMP%`.
  2. Immediately set in-memory atomic state `AuditSinkState = Unavailable(reason_code)` and emit a structured Tauri IPC/UI event (`AuditFallbackAlert`) to `SCR-11` and the global Top Bar.
  3. Continue ordinary Class O functionality without crashing.
  4. Increment an in-memory `blocked_mandatory_action_count` and surface exact user remediation options (export/archive/delete old audit logs or free disk space).

## 4. Recovery After Security Reserve Capacity Is Restored (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`)
- **Proposed Recovery Procedure (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`):**
  - Triggered by explicit user `Revalidate Audit Storage` action, completed in-app export-and-purge of audit logs, or application restart (no busy polling):
    1. Re-verify `%LOCALAPPDATA%\KAATYA\logs\` Option C DACL (`GetNamedSecurityInfoW` + `SE_DACL_PROTECTED`).
    2. Re-compute total bytes of `audit_*.log` files and verify `used_bytes < 95 MiB` (**proposed `5 MiB` recovery hysteresis — `REQUIRES GATE 2 USER CONFIRMATION`** to prevent rapid flapping at `100 MiB`).
    3. Write a synthetic `AuditCapacityRestored` record via `CreateFileW` + `FlushFileBuffers` (`DEP-5B-03`).
    4. Only after `AuditCapacityRestored` succeeds, clear `AuditSinkState` to `Available` and re-enable Class M actions.

## 5. Emergency Records & Concurrent Writes (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`)
- **Concurrent Writes:** Funnel all Rust Core and captured sidecar `stdout`/`stderr` audit writers through a single-writer serialized Rust channel/mutex owning the active `audit.log` handle (opened with `FILE_SHARE_READ | FILE_SHARE_DELETE` so Gate 1-observed `MoveFileExW` rotation avoids `ERROR_SHARING_VIOLATION` `32` from internal readers).
- **Bounded In-Memory Emergency Ring Buffer (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`):** Maintain a small bounded in-memory ring buffer (proposed `64`–`128` redacted audit structs; **exact capacity `REQUIRES GATE 2 USER CONFIRMATION`**) solely to hold `AuditReserveExhausted` / `LoggerFailed` metadata for `SCR-11` display while disk is unavailable. Never persist unredacted secrets, and never bypass Class M blocking using the in-memory buffer.

## 6. Unresolved Relationship: `90-Day` Retention vs. `100 MiB` Security Audit Reserve
- **Explicit Conflict / Unresolved Relationship (`REQUIRES GATE 2 USER CONFIRMATION`):**
  - `DEC-5B-03` establishes a `90-day` retention period for logs, while `DEC-5B-06` establishes that KAATYA must **never silently delete security audit records to make room**.
  - This specification **does not silently redefine `DEC-5B-03`** or invent an automatic purge rule.
- **Proposed Options (`PROPOSED — REQUIRES GATE 2 USER CONFIRMATION`):**
  - **Ordinary Operational Logs (`400 MiB`):** May automatically rotate and purge records `> 90 days` or oldest-first within `400 MiB`.
  - **Security Audit Logs (`100 MiB`) — Two Candidate Behaviors for User Choice at Gate 2:**
    - *Option 1 (Strict Non-Silent Deletion):* Never auto-delete `> 90-day` security audit records; flag them in `SCR-11` as `EligibleForUserArchiveOrPurge` requiring explicit user export/confirmation.
    - *Option 2 (Explicitly Approved Expiry Purge):* Allow automatic purge of security audit records strictly older than `90 days` only if the user explicitly approves that behavior at Gate 2 (still never deleting `< 90-day` records to make room).
