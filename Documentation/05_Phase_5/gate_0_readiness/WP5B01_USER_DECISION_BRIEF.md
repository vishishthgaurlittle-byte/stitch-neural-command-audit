# WP-5B-01: FINAL USER DECISION BRIEF — LOGGING POLICY (`DEC-5B-03`) & WINDOWS DACL (`DEC-5B-05`)

- **Document ID:** `P5-GATE0-BRIEF-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Baseline Commit:** `b6ef8b1f0d677d0d07a82c3bccdea8f2ca5c9793` (`main`)
- **Governance Status:**
  - `DEC-5B-03`: **`PENDING USER DECISION`**
  - `DEC-5B-05`: **`PENDING USER DECISION`**
  - Gate 0: **`NOT PASSED — AWAITING EXPLICIT USER AUTHORIZATION`**
  - `WP-5B-01` implementation: **`NOT STARTED / NOT AUTHORIZED`**

---

## 1. Purpose & Independence Boundary

This brief provides the verified technical trade-offs needed for you to decide **`DEC-5B-03`** and **`DEC-5B-05`**, which are the two open user decisions blocking final `WP-5B-01` (Secrets, DACLs & Unified Redacted Logging) configuration.

- **Independent of Model & Memory Choices:** Both decisions are completely independent of `UD-MP4B-003` (Coordinator model selection) and `UD-MP4B-002` (numeric memory reserve).
- **No Authorization Implied:** Selecting values for `DEC-5B-03` and `DEC-5B-05` does **not** authorize `WP-5B-01` implementation or pass Gate 0; Gate 0 authorization remains a separate explicit step.

---

## 2. Decision Brief A — `DEC-5B-03`: Logging Policy (`SEC-SC-15`, `SEC-SC-25-PROPOSED`)

### 2.1 Operational Consequences of Each Setting
1. **Retention duration (days):** Controls how long rotated logs remain in `%LOCALAPPDATA%\KAATYA\logs\` before age-based deletion. Longer retention aids delayed root-cause forensics but increases stored diagnostic history and HDD footprint.
2. **Maximum individual log file size (MiB):** Bounds how large the active log file grows before rotation triggers. Too small causes frequent file churn on the `150 GiB` HDD; too large makes single-file inspection slow and risks losing larger chunks if a single file is purged.
3. **Maximum total storage quota (MiB):** Caps total space across active, rotated, and archived logs under `%LOCALAPPDATA%\KAATYA\logs\`. Note: **a logging quota bounds KAATYA's own log directory only; it does not imply a hard guarantee against host disk exhaustion caused by external Windows processes or other data.**
4. **Rotation behavior at individual file limit (Intended Requirement — `UNVERIFIED`):** The intended implementation requirement is to close the active file, perform an atomic/safe rename with sequence/timestamp, and open a fresh active file under the same protected DACL (`SEC-SC-25-PROPOSED`). **Atomic rotation on Windows is an intended implementation requirement, not an already-verified guarantee.** Future validation must test Windows open-handle locking, concurrent writers, captured sidecar `stdout`/`stderr` streams, antivirus/filesystem-filter interference, and recovery after an interrupted rotation (`NOT TESTED`).
5. **Behavior when allocations or total quota are reached:**
   - **Operational diagnostic logs vs. security audit events:** Operational diagnostic logs capture verbose runtime/sidecar troubleshooting traces; security audit events (`SCR-11`) record security-relevant accountability metadata (auth failures, blocked tool calls, ACL errors, lifecycle transitions, cloud approvals/denials).
   - **When operational logs reach their allocation:** Oldest operational files are rotated/purged first to stay within operational limits.
   - **When security audit events reach their allocation:** Without a separate cap or overflow policy, audit logging must either rotate oldest audit records (losing older security history), block/drop lower-priority operational logs to reclaim space, or surface an in-memory critical security alert (`SCR-11`).
   - **When both categories together approach or exceed the total directory quota:** **Audit events cannot always be preserved within a shared total quota without a defined allocation, reserved capacity, or category-specific retention rule.** Deleting old logs is not always safe because it can erase earlier forensic/audit evidence. How the total quota is partitioned between operational logs and security audit events (e.g., dedicated audit-log quota, reserved capacity, or overflow priority) remains an **unresolved design dependency** (`UNRESOLVED DESIGN DEPENDENCY — NO VALUE CHOSEN HERE`).
   - **Disk-full / unwritable fallback:** Surface in-memory critical security alerts rather than crashing or spilling unredacted data to `%TEMP%`.
6. **Crash and power-loss durability (`UNVERIFIED`):**
   - Distinguish four distinct durability stages: (a) data accepted by the application logger in user-space memory, (b) data written to OS filesystem/page buffers, (c) data explicitly flushed toward the storage device (`FlushFileBuffers` / `sync_all`), and (d) data actually recoverable after abnormal termination or power loss.
   - **Physical persistence is not promised.** Whether flushed lines survive a crash or power loss depends on Rust logger implementation, NTFS metadata/journaling, and storage drive write-cache behavior, and remains subject to future verification (`UNVERIFIED`). On restart, KAATYA must preserve any recoverable crashed-session log (never silently discard it), enforce unified redaction (`SEC-SC-25-PROPOSED`), and treat unlink/delete cleanup as best-effort only.

### 2.2 Illustrative Policy Profiles (Non-Binding Reference Examples)

| Aspect | Conservative Profile | Balanced Profile | Diagnostic-Friendly Profile |
|---|---|---|---|
| **Illustrative Scale** | Short retention (e.g., `7` days), small per-file cap (e.g., `5` MiB), tight total quota (e.g., `25–50` MiB) | Moderate retention (e.g., `14–30` days), medium per-file cap (e.g., `10` MiB), moderate quota (e.g., `100–200` MiB) | Extended retention (e.g., `30–90` days), larger per-file cap (e.g., `20–25` MiB), higher quota (e.g., `250–500` MiB) |
| **Disk-Space Impact (`150 GiB` HDD)** | Minimal footprint (`<0.04%` of `150 GiB`) | Low footprint (`~0.1%` of `150 GiB`) | Noticeable over time (`~0.3%` of `150 GiB`) |
| **Troubleshooting Usefulness** | Limited; multi-day issues or repeated Alt B restarts may rotate out quickly | Good balance for multi-day troubleshooting and Phase 6 integration debugging | Best for long-running Phase 6 diagnostics and intermittent HDD/sidecar faults |
| **Privacy & Exposure Considerations** | Lowest residual prompt/metadata history on disk | Moderate history; relies strictly on `SEC-SC-25-PROPOSED` redaction & DACLs | Largest history on disk; any pre-redaction native DLL crash dump or unredacted debug field persists longer |
| **Risks of Excessive Growth** | Very low; rotates aggressively | Low if quota enforced across both Rust & sidecar streams | Higher if verbose sidecar `stdout`/`stderr` floods rotation |
| **Quota Exhaustion Behavior** | Drops oldest operational files rapidly; may lose older non-critical traces | Purges oldest operational logs; audit preservation depends on unresolved category-allocation rule | Rarely hits quota unless verbose sidecar tracing is enabled |

### 2.3 Required User Decision (`DEC-5B-03` — Unfilled)

Please specify your chosen values:

- Retention: `___` days.
- Maximum individual log file: `___` MiB.
- Total log-storage quota: `___` MiB.

---

## 3. Decision Brief B — `DEC-5B-05`: Windows DACL Policy (`SEC-SC-04`, `SEC-SC-22-PROPOSED`, `SEC-SC-25-PROPOSED`)

### 3.1 Common Mandatory Invariants Across All Three Options
Regardless of whether you choose A, B, or C, the documented architecture requires:
- **Protected Boundaries:** `%LOCALAPPDATA%\KAATYA\run\` (`*.key`) and `%LOCALAPPDATA%\KAATYA\logs\` (`*.log`).
- **Owner SID:** Current interactive application user SID.
- **Inheritance Disabled:** `PROTECTED_DACL_SECURITY_INFORMATION` (`SE_DACL_PROTECTED`) so parent folder ACEs cannot inherit.
- **Explicit ACEs Only & Broad-Access Prohibition:** **Zero** ACEs for `Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`, or `Guests`.
- **Optional Access Not Silently Added:** `SYSTEM` and `Administrators` are **never** silently added unless you explicitly select Option B or Option C below.

### 3.2 Comparison of Options A, B, and C

| Dimension | Option A: Owner Only | Option B: Owner + `SYSTEM` | Option C: Owner + `SYSTEM` + `Administrators` |
|---|---|---|---|
| **Principals with Explicit ACEs** | Current user SID only (`FILE_ALL_ACCESS`) | Current user SID + `SYSTEM` (Read/Delete) | Current user SID + `SYSTEM` + `Administrators` |
| **Security & Least-Privilege Implications** | Tightest explicit ACE list; minimizes principal surface on shared Windows hosts. | Adds `SYSTEM` explicitly; note `SYSTEM` already holds host-level OS privileges (`SeDebugPrivilege`/`SeBackupPrivilege`), so if a `SYSTEM` service is compromised it could already bypass DACLs. | Explicitly grants `Administrators` read/delete/admin access without requiring `TakeOwnership`; widens explicit ACE list to local admin group. |
| **Windows Service, Recovery & Backup Implications** | Windows services (`SYSTEM`) and backup/antivirus agents running as `SYSTEM` may receive Access Denied unless using `SeBackupPrivilege`. | Allows `SYSTEM`-level OS maintenance/cleanup services to read/unlink orphaned files without `TakeOwnership`. | Allows both `SYSTEM` services and local `Administrators` (e.g., IT/admin recovery tools) to inspect logs or delete orphaned files directly. |
| **Potential Lockout / Recovery Problems** | If the user's Windows profile SID is deleted or corrupted, an Administrator cannot read logs or delete locked folders without first running `SeTakeOwnershipPrivilege` (`takeown`). | Same admin lockout for interactive `Administrators` without `takeown`, though `SYSTEM` tasks can still access. | Lowest lockout risk during profile corruption or administrative recovery. |
| **What Must Be Documented & Tested Before Implementation** | Verify `icacls` / `GetNamedSecurityInfoW` shows owner-only ACE, `SE_DACL_PROTECTED`, and normal KAATYA/sidecar operation on Win10 Build 19045 (`SEC-TEST-D01`, `D02`, `G01`). | Document exact `SYSTEM` rights (e.g., Read/Delete vs Full) and verify Win10 `icacls` + normal operation (`SEC-TEST-D01`, `D02`, `G01`). | Document exact `SYSTEM` and `Administrators` rights and verify Win10 `icacls` + non-admin `Users` denial (`SEC-TEST-D01`, `D02`, `G01`). |

*Note:* None of Options A, B, or C is universally "safest" across every threat/recovery trade-off; KAATYA's architecture does **not** assume `SYSTEM` or `Administrators` access is required (`DEP-5B-03` Win10 API verification remains `UNVERIFIED` until Gate 1/Phase 6).

### 3.3 Required User Decision (`DEC-5B-05` — Unfilled)

`DEC-5B-05 selection: A / B / C`
