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
- **Preserved `DEC-5B-03` Allocation:** `90 days` retention · `25 MiB` max individual file · `500 MiB` total quota (`400 MiB` ordinary operational logs + `100 MiB` reserved security audit logs).

---

## 1. Security Audit Warning Thresholds & Escalation
- **Proposed Threshold Tiers (Requires User Confirmation Before Hardcoding):**
  - **Tier 1 — Early Warning (`75%` of `100 MiB` = `75 MiB`):** Emit non-blocking UI banner + `SCR-11` notice (`AuditReserveWarning`) recommending user export/archive/clear eligible audit logs.
  - **Tier 2 — Critical Escalation (`90%` of `100 MiB` = `90 MiB`):** Persistent high-visibility alert in Top Bar + `SCR-11` (`AuditReserveCritical`), warning that security-sensitive actions will block at `100 MiB`.
  - **Tier 3 — Exhaustion (`>= 100 MiB` or unwritable audit file):** Transition audit sink state to `AUDIT_EXHAUSTED` / `AUDIT_UNAVAILABLE` and trigger mandatory blocking per Section 2.
- **Trade-Off:** `75%` / `90%` gives ample notice on a `25 MiB` per-file rotation scheme (4 files max in `100 MiB`), while avoiding premature alarm during normal operation. **Exact percentages (`75%`/`90%`) are proposed defaults requiring user approval at Gate 2.**

## 2. Mandatory-Audit Action Classification
Actions are partitioned into two strict classes in Rust Core (`Tool Authorization Layer` / `IPC Gateway`, `DESIGN TARGET`):
- **Class M (Mandatory Audit — Blocked Fail-Closed When `AUDIT_UNAVAILABLE`):**
  - Any tool call execution or authorization check (`SEC-SC-16-PROPOSED`, `17-PROPOSED`), especially workspace writes/deletes and confirmation-token verification.
  - Sidecar lifecycle transitions, bearer-key generation/rotation/failure, and `401/403` auth faults (`SEC-SC-03`, `04`, `14`, `18-PROPOSED`).
  - Windows DACL verification failures (`SEC-SC-22-PROPOSED`, `25-PROPOSED`).
  - Cloud image-generation consent approvals, DPAPI key changes, and outbound dispatches (`SEC-SC-24-PROPOSED`).
  - Any security policy or integration credential change (`SCR-10`).
- **Class O (Ordinary Safe Functionality — Allowed When `AUDIT_UNAVAILABLE`):**
  - Purely read-only local UI navigation (`SCR-01`–`SCR-13`), viewing existing `SCR-11` audit history, exporting/archiving/freeing old audit logs (explicit user-initiated maintenance), and non-mutating local chat inference if no tool/cloud/lifecycle security boundary is crossed.
- **Open User Decision Note:** Whether pure local chat inference with *no* tool calls is Class O or Class M should be confirmed by the user at Gate 2.

## 3. Logger Failure & Fallback Alert Behavior
- **Failure Modes Covered:** `100 MiB` reserve full, `A:`/`%LOCALAPPDATA%` disk full, Win32 `ERROR_ACCESS_DENIED` (`5`), or `ERROR_SHARING_VIOLATION` (`32`, observed in Gate 1 `DEP-5B-03` probe).
- **Behavior:**
  1. Never silently drop security audit events or fall back to unprotected `%TEMP%`.
  2. Immediately set in-memory atomic state `AuditSinkState = Unavailable(reason_code)` and emit a structured Tauri IPC/UI event (`AuditFallbackAlert`) to `SCR-11` and the global Top Bar.
  3. Continue ordinary Class O functionality without crashing.
  4. Increment an in-memory `blocked_mandatory_action_count` and surface exact remediation steps (export/archive/delete old audit logs or free disk space).

## 4. Recovery After Security Reserve Capacity Is Restored
- **Explicit Triggered Re-Check (No Busy Polling):** Recovery occurs when the user triggers an explicit `Revalidate Audit Storage` action (or completes an in-app export-and-purge of eligible audit logs) or on application restart.
- **Verification Sequence Before Resuming Class M:**
  1. Re-verify `%LOCALAPPDATA%\KAATYA\logs\` Option C DACL (`GetNamedSecurityInfoW` + `SE_DACL_PROTECTED`).
  2. Re-compute total bytes of `audit_*.log` files and verify `used_bytes < 100 MiB` (below Tier 3 exhaustion, ideally with hysteresis below `95 MiB` to prevent immediate flapping).
  3. Write a synthetic `AuditCapacityRestored` record via `CreateFileW` + `FlushFileBuffers` (`DEP-5B-03`).
  4. Only after `AuditCapacityRestored` succeeds, clear `AuditSinkState` to `Available` and re-enable Class M actions.

## 5. Emergency Records & Concurrent Writes
- **Concurrent Writes:** All Rust Core and captured sidecar `stdout`/`stderr` audit writers must funnel through a **single-writer serialized Rust channel/mutex** owning the active `audit.log` handle (opened with `FILE_SHARE_READ | FILE_SHARE_DELETE` so Gate 1-verified `MoveFileExW` rotation is not blocked by `ERROR_SHARING_VIOLATION` `32` from internal readers).
- **Bounded In-Memory Emergency Ring Buffer:** Maintain a small, bounded in-memory ring buffer (e.g., `64`–`128` redacted audit structs; **exact count requires Gate 2 approval**) solely to hold the `AuditReserveExhausted` / `LoggerFailed` diagnostic metadata for UI `SCR-11` display while disk is unavailable. Never persist unredacted secrets, and never bypass the Class M fail-closed block using the in-memory buffer.

## 6. Interaction Between `90-Day` Retention & `100 MiB` Reserved Capacity
- **Two Independent Rules — Strict Non-Silent-Deletion Invariant:**
  - Under `DEC-5B-06`, **age (`> 90 days`) alone must NOT trigger silent deletion of security audit records** if doing so would violate "never silently delete security audit records to make room."
  - **Proposed Reconciliation (Requires User Confirmation at Gate 2):**
    - Ordinary operational logs (`400 MiB`) may automatically rotate and purge records `> 90 days` or oldest-first within `400 MiB`.
    - Security audit logs (`100 MiB`) are **never** silently deleted by background rotation; records `> 90 days` are flagged `EligibleForUserArchiveOrPurge` in `SCR-11` so the user can explicitly export/archive and confirm deletion to reclaim space within the `100 MiB` reserve.
- **Alternative Requiring User Input:** If the user explicitly wants automatic deletion of *expired* (`> 90 days`) audit records only after export or without prompt, that must be approved separately at Gate 2.
