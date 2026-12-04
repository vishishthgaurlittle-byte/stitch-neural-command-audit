# WP-5B-01: RECORDED USER DECISIONS & REMAINING AUDIT-RESERVE POLICY — LOGGING (`DEC-5B-03`, `DEC-5B-06`) & WINDOWS DACL (`DEC-5B-05`)

- **Document ID:** `P5-GATE0-BRIEF-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Baseline Commit:** `597c42364bf1f0e1ee5d7bd687773594a6882c40` (`main`)
- **Governance Status:**
  - `DEC-5B-03`: **`APPROVED — USER CONFIRMED`** (`90 days`, `25 MiB` max file, `500 MiB` total = `400 MiB` operational + `100 MiB` security audit reserve; design-only)
  - `DEC-5B-05`: **`APPROVED — USER CONFIRMED: Option C`** (Current KAATYA user + `SYSTEM` + `Administrators`, protected DACL; design-only)
  - `DEC-5B-06` (`100 MiB` security audit-reserve exhaustion policy): **`RECOMMENDED POLICY — PENDING USER APPROVAL`**
  - Gate 0: **`NOT PASSED — AWAITING EXPLICIT USER AUTHORIZATION`**
  - `WP-5B-01` implementation: **`NOT STARTED / NOT AUTHORIZED`**

---

## 1. Purpose & Independence Boundary

This brief records the verified technical trade-offs and approved design selections for **`DEC-5B-03`** (`APPROVED — USER CONFIRMED`) and **`DEC-5B-05`** (`APPROVED — USER CONFIRMED: Option C`), together with the remaining pending decision **`DEC-5B-06`** (`100 MiB` security audit-reserve exhaustion policy) for `WP-5B-01` (Secrets, DACLs & Unified Redacted Logging).

- **Independent of Model & Memory Choices:** `DEC-5B-03`, `DEC-5B-05`, and `DEC-5B-06` are completely independent of `UD-MP4B-003` (Coordinator model selection) and `UD-MP4B-002` (numeric memory reserve).
- **No Authorization Implied:** Recording `DEC-5B-03` and `DEC-5B-05` (`Option C`) as design decisions does **not** authorize `WP-5B-01` implementation or pass Gate 0; Gate 0 authorization remains a separate explicit step.

---

## 2. Decision Brief A — `DEC-5B-03`: Logging Policy (`SEC-SC-15`, `SEC-SC-25-PROPOSED`)

### 2.1 Operational Consequences of Each Setting
1. **Retention duration (days):** Controls how long rotated logs remain in `%LOCALAPPDATA%\KAATYA\logs\` before age-based deletion. Longer retention aids delayed root-cause forensics but increases stored diagnostic history and HDD footprint.
2. **Maximum individual log file size (MiB):** Bounds how large the active log file grows before rotation triggers. Too small causes frequent file churn on the `150 GiB` HDD; too large makes single-file inspection slow and risks losing larger chunks if a single file is purged.
3. **Maximum total storage quota (MiB):** Caps total space across active, rotated, and archived logs under `%LOCALAPPDATA%\KAATYA\logs\`. Note: **a logging quota bounds KAATYA's own log directory only; it does not imply a hard guarantee against host disk exhaustion caused by external Windows processes or other data.**
4. **Rotation behavior at individual file limit (Intended Requirement — `UNVERIFIED`):** The intended implementation requirement is to close the active file, perform an atomic/safe rename with sequence/timestamp, and open a fresh active file under the same protected DACL (`SEC-SC-25-PROPOSED`). **Atomic rotation on Windows is an intended implementation requirement, not an already-verified guarantee.** Future validation must test Windows open-handle locking, concurrent writers, captured sidecar `stdout`/`stderr` streams, antivirus/filesystem-filter interference, and recovery after an interrupted rotation (`NOT TESTED`).
5. **Behavior when allocations or total quota are reached:**
   - **Operational diagnostic logs vs. security audit events:** Operational diagnostic logs capture verbose runtime/sidecar troubleshooting traces; security audit events (`SCR-11`) record security-relevant accountability metadata (auth failures, blocked tool calls, ACL errors, lifecycle transitions, cloud approvals/denials).
   - **When operational logs reach their `400 MiB` allocation:** Oldest operational files may rotate or discard their oldest eligible records within the `400 MiB` allocation, subject to the approved `90-day` retention policy.
   - **Approved quota split (`DEC-5B-03`):**
     - `400 MiB` ordinary operational log allocation.
     - `100 MiB` reserved security audit log allocation.
     - `500 MiB` combined directory quota (`400 MiB + 100 MiB = 500 MiB`).
     - This allocation is **user-approved, design-only, and not implemented or tested**.
   - **When the `100 MiB` security audit reserve becomes full:** The behavior when the `100 MiB` security audit reserve becomes full remains **`DEC-5B-06` (`RECOMMENDED POLICY — PENDING USER APPROVAL`)**, detailed in Section 2.4. Deleting old security audit records is not always safe because it can erase earlier forensic/audit evidence.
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
| **Quota Exhaustion Behavior** | Drops oldest operational files rapidly; may lose older non-critical traces | Purges oldest operational logs within `400 MiB`; `100 MiB` security audit-reserve exhaustion behavior governed by `DEC-5B-06` (`PENDING USER APPROVAL`) | Rarely hits quota unless verbose sidecar tracing is enabled |

### 2.3 Recorded User Decision (`DEC-5B-03` — `APPROVED — USER CONFIRMED`, Design-Only)

- Retention period: **`90 days`**
- Maximum individual log file size: **`25 MiB`**
- Total log storage quota: **`500 MiB`**
- Ordinary operational log allocation: **`400 MiB`**
- Reserved security audit log allocation: **`100 MiB`** (`400 MiB + 100 MiB = 500 MiB`)

### 2.4 Remaining Unapproved Sub-Policy (`DEC-5B-06` — `RECOMMENDED POLICY — PENDING USER APPROVAL`)

Although the `400 MiB` / `100 MiB` split is approved, behavior when the `100 MiB` security audit-log reserve becomes full is **not yet approved** (and is not implemented, tested, or technically proven):

1. Ordinary operational logs may rotate or discard their oldest eligible records within their `400 MiB` allocation, subject to the approved `90-day` retention policy.
2. Security audit records must not be silently discarded to make room for new records.
3. When the security reserve approaches capacity, KAATYA should issue a visible warning.
4. If the security reserve becomes full, security-sensitive actions that require an audit record should fail closed until recording is available again.
5. Ordinary, non-security-critical functionality should continue where safe.
6. Logging failures and quota-exhaustion events should themselves be surfaced through an appropriate fallback alert mechanism.

**Remaining Engineering Details to Specify Later:** Which actions require mandatory security audit records; exact warning thresholds; how the system recovers after space becomes available; how logging-service failures are handled; whether any bounded emergency buffer is needed; and how the `90-day` retention rule interacts with the `100 MiB` reserved security allocation.

**Remaining User Decision (`DEC-5B-06`):** Approve recommended `100 MiB` security audit-reserve exhaustion policy? **`PENDING USER APPROVAL`**

---

## 3. Decision Brief B — `DEC-5B-05`: Windows DACL Policy (`SEC-SC-04`, `SEC-SC-22-PROPOSED`, `SEC-SC-25-PROPOSED`)

### 3.1 Common Mandatory Invariants Across All Three Options
Regardless of whether you choose A, B, or C, the documented architecture requires:
- **Protected Boundaries:** `%LOCALAPPDATA%\KAATYA\run\` (`*.key`) and `%LOCALAPPDATA%\KAATYA\logs\` (`*.log`).
- **Owner SID:** Current interactive application user SID.
- **Inheritance Disabled:** `PROTECTED_DACL_SECURITY_INFORMATION` (`SE_DACL_PROTECTED`) so parent folder ACEs cannot inherit.
- **Explicit ACEs Only & Broad-Access Prohibition:** **Zero** ACEs for `Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`, or `Guests`.
- **Optional Access Not Silently Added:** `SYSTEM` and `Administrators` are **never** silently added unless explicitly approved (`Option C` is approved under `DEC-5B-05`).

### 3.2 Comparison of Options A, B, and C

| Dimension | Option A: Owner Only | Option B: Owner + `SYSTEM` | Option C: Owner + `SYSTEM` + `Administrators` |
|---|---|---|---|
| **Principals with Explicit ACEs** | Current user SID only (`FILE_ALL_ACCESS`) | Current user SID + `SYSTEM` (Read/Delete) | Current user SID + `SYSTEM` + `Administrators` |
| **Security & Least-Privilege Implications** | Tightest explicit ACE list; minimizes principal surface on shared Windows hosts. | Adds `SYSTEM` explicitly; note `SYSTEM` already holds host-level OS privileges (`SeDebugPrivilege`/`SeBackupPrivilege`), so if a `SYSTEM` service is compromised it could already bypass DACLs. | Explicitly grants `Administrators` read/delete/admin access without requiring `TakeOwnership`; widens explicit ACE list to local admin group. |
| **Windows Service, Recovery & Backup Implications** | Windows services (`SYSTEM`) and backup/antivirus agents running as `SYSTEM` may receive Access Denied unless using `SeBackupPrivilege`. | Allows `SYSTEM`-level OS maintenance/cleanup services to read/unlink orphaned files without `TakeOwnership`. | Allows both `SYSTEM` services and local `Administrators` (e.g., IT/admin recovery tools) to inspect logs or delete orphaned files directly. |
| **Potential Lockout / Recovery Problems** | If the user's Windows profile SID is deleted or corrupted, an Administrator cannot read logs or delete locked folders without first running `SeTakeOwnershipPrivilege` (`takeown`). | Same admin lockout for interactive `Administrators` without `takeown`, though `SYSTEM` tasks can still access. | Lowest lockout risk during profile corruption or administrative recovery. |
| **What Must Be Documented & Tested Before Implementation** | Verify `icacls` / `GetNamedSecurityInfoW` shows owner-only ACE, `SE_DACL_PROTECTED`, and normal KAATYA/sidecar operation on Win10 Build 19045 (`SEC-TEST-D01`, `D02`, `G01`). | Document exact `SYSTEM` rights (e.g., Read/Delete vs Full) and verify Win10 `icacls` + normal operation (`SEC-TEST-D01`, `D02`, `G01`). | Document exact `SYSTEM` and `Administrators` rights and verify Win10 `icacls` + non-admin `Users` denial (`SEC-TEST-D01`, `D02`, `G01`). |

*Note:* None of Options A, B, or C is universally "safest" across every threat/recovery trade-off; KAATYA's architecture does **not** assume `SYSTEM` or `Administrators` access is required (`DEP-5B-03` Win10 API verification remains `UNVERIFIED` until Gate 1/Phase 6).

### 3.3 Recorded User Decision (`DEC-5B-05` — `APPROVED — USER CONFIRMED: Option C`, Design-Only)

- **Selected Option:** **`Option C`**
  - Current KAATYA user: **permitted**
  - `SYSTEM`: **permitted**
  - `Administrators`: **permitted**
- Apply the documented protected-DACL (`PROTECTED_DACL_SECURITY_INFORMATION`) and explicit-ACE requirements (zero ACEs for `Users`, `Everyone`, `Authenticated Users`, or `ALL APPLICATION PACKAGES`). Do **not** broaden access beyond these approved principals without a new decision.
