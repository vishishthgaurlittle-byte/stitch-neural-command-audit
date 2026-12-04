# GATE 0 USER DECISIONS AND BLOCKERS — KAATYA

- **Document ID:** `P5-GATE0-002`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Rule:** No option is selected on the user's behalf. `DEC-5B-03` and `DEC-5B-05` (`Option C`) are now **`APPROVED — USER CONFIRMED`** (design-only; implementation remains unauthorized). `DEC-5B-01`, `DEC-5B-02`, `DEC-5B-04`, and `DEC-5B-06` remain pending user approval.

---

## 1. Approved vs. Open Security-Design Decisions (`DEC-5B-01` – `DEC-5B-06`)

### `DEC-5B-01` — SQLite Anti-Rollback & Trust-Anchor Strategy
- **Available Documented Options:**
  - **Opt 1 (Corruption-only):** Atomic SQLite WAL + integrity digest.
  - **Opt 2A (DPAPI + DB-stored counter):** User-scoped DPAPI HMAC + counter inside SQLite.
  - **Opt 2B (DPAPI + separate Windows-profile counter):** User-scoped DPAPI HMAC + separate user-profile freshness file/registry key.
  - **Opt 3 (TPM 2.0 monotonic/NV counter):** Hardware-backed freshness probe.
  - **Opt 4 (Remote trusted service):** External freshness anchor.
- **Security & Operational Consequences:** Opt 1 detects accidental corruption (`Class 1`) only; Opt 2A does **not** stop rollback (counter rolls back with DB); Opt 2B stops accidental DB-only rollback (`Class 2`) but **cannot** stop same-user malware (`Class 3`) and risks lockout on backup restore; Opt 3 requires unverified TPM hardware/TBS privileges; Opt 4 breaks local-first offline operation (`NFR-006`).
- **Dependencies:** `DEP-5B-04` (TPM 2.0 feasibility if Opt 3 chosen).
- **Work Packages Blocked:** `WP-5B-05` (and indirectly `WP-5B-07` hard-cap claim).
- **Information Needed for User to Decide:** Whether v1 threat model excludes `Class 3` same-user rollback (allowing Opt 1 or Opt 2B) or requires a bounded TPM 2.0 feasibility probe (Opt 3) before `WP-5B-05`.

### `DEC-5B-02` — Cloud Image-Generation Spending Policy & Thresholds
- **Available Documented Options:** User-defined per-operation confirmation threshold, daily cap, monthly cap, retry cooldown, and confirmation rule (`DEC-005` per-request default vs. revocable workspace opt-in).
- **Security & Operational Consequences:** Per-op approval enforces local consent; local SQLite ledger provides **best-effort accounting only** (not a guaranteed hard cap while SQLite anti-rollback is unresolved and due to provider billing/timeout delays). Hard cap requires verified provider-side API limits.
- **Dependencies:** `DEC-5B-01` (if stronger local ledger anti-rollback is desired).
- **Work Packages Blocked:** `WP-5B-07` only (does **not** block `WP-5B-01`–`06`).
- **Information Needed for User to Decide:** Exact numeric currency caps (per-op, daily, monthly), cooldown, and confirmation preference.

### `DEC-5B-03` — Log Retention, Rotation & Disk Quota
- **Status:** **`APPROVED — USER CONFIRMED`** *(Design decision only; does NOT authorize implementation.)*
- **Approved Values:** Retention `90 days`; max individual log file `25 MiB`; total log-storage quota `500 MiB` (`400 MiB` ordinary operational logs + `100 MiB` reserved security audit logs).
- **Remaining Unapproved Sub-Policy:** See `DEC-5B-06` (`RECOMMENDED POLICY — PENDING USER APPROVAL`).

### `DEC-5B-04` — `EventRouter` Deferred Queue Depth & TTL
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-05`)*
- **Available Documented Options:** User-defined max queued event count, expiry TTL (seconds/minutes), and overflow behavior (reject low-priority background events while preserving cancel/security events).
- **Security & Operational Consequences:** Prevents unbounded memory/SQLite growth during `~15–35s` HDD Coordinator unload/reload cycles (`UD-MP4B-001`).
- **Dependencies:** `UD-MP4B-001` Alternative B lifecycle timing.
- **Work Packages Blocked:** `WP-5B-05`.
- **Information Needed for User to Decide:** Exact max queue depth and event TTL.

### `DEC-5B-05` — DACL Access & Recovery Policy (`%LOCALAPPDATA%\KAATYA\run\`, `logs\`)
- **Status:** **`APPROVED — USER CONFIRMED: Option C`** *(Design decision only; does NOT authorize implementation.)*
- **Approved Principals (`Option C`):** Current KAATYA user (permitted), `SYSTEM` (permitted), `Administrators` (permitted).
- **Mandatory Invariants:** Protected DACL (`PROTECTED_DACL_SECURITY_INFORMATION`, inheritance disabled), explicit ACEs only, owner SID == current user SID, **zero** ACEs for `Users`, `Everyone`, `Authenticated Users`, or `ALL APPLICATION PACKAGES`. Do not broaden access beyond approved principals without a new user decision.
- **Dependencies:** `DEP-5B-03` (Win10 DACL APIs — `UNVERIFIED`).

### `DEC-5B-06` — Security Audit-Log Reserve Exhaustion Policy (`100 MiB` Reserve Full)
- **Status:** **`RECOMMENDED POLICY — PENDING USER APPROVAL`** *(Blocks `WP-5B-01` final error-handling behavior; not implemented, tested, or technically proven.)*
- **Recommended Policy:**
  1. Ordinary operational logs may rotate/discard oldest eligible records within their `400 MiB` allocation, subject to the `90-day` retention policy.
  2. Security audit records must not be silently discarded to make room for new records.
  3. Issue a visible warning when the `100 MiB` security reserve approaches capacity.
  4. If the `100 MiB` security reserve becomes full, security-sensitive actions requiring an audit record fail closed until recording is available again.
  5. Ordinary, non-security-critical functionality continues where safe.
  6. Logging failures and quota-exhaustion events are surfaced through a fallback alert mechanism.
- **Remaining Engineering Details to Specify Later:** Actions requiring mandatory audit records, warning thresholds, recovery after space becomes available, logging-service failure handling, bounded emergency buffer need, and interaction between `90-day` retention and the `100 MiB` reserved security allocation.

---

## 2. Six Technical Dependencies (`DEP-5B-01` – `DEP-5B-06`)

| ID | Description | Classification | Blocked Work Packages |
|---|---|---|---|
| `DEP-5B-01` | `App\src-tauri` scaffold, `tauri.conf.json`, Windows 10 WebView2 prod origin (`tauri.localhost` vs `tauri://localhost`) & `connect-src` CSP | **`BLOCKED`** *(scaffold absent: `APP_SRC_TAURI_EXISTS=False`)* / **`UNVERIFIED`** | `WP-5B-06` |
| `DEP-5B-02` | `llama-server.exe` (`b12864`) inherited socket support, native `Host` validation vs Rust reverse proxy need, `/shutdown` endpoint, and `--api-key-file` read timing | **`UNVERIFIED`** | `WP-5B-01`, `03`, `05` |
| `DEP-5B-03` | Windows 10 Build 19045 Rust behavior for Win32 JobObjects, `GetExtendedTcpTable`, `FILE_FLAG_OPEN_REPARSE_POINT`, and `SetNamedSecurityInfoW` DACLs | **`UNVERIFIED`** | `WP-5B-01`, `02`, `03` |
| `DEP-5B-04` | Windows 10 TPM 2.0 monotonic-counter availability & TBS/NV permissions | **`UNVERIFIED`** | `WP-5B-05` *(only if `DEC-5B-01` Opt 3 chosen)* |
| `DEP-5B-05` | `App\vite.config.ts` dev server port configuration (currently undefined) | **`UNVERIFIED`** | `WP-5B-06` |
| `DEP-5B-06` | Local FLUX.2 diffusion runtime (`stable-diffusion.cpp` absent from `Runtime_And_Tools\`) | **`OUT OF SCOPE`** | None in MP-5B *(post-MP-5B)* |
