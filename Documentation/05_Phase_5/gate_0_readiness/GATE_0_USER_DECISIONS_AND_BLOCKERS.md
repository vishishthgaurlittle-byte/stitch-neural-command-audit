# GATE 0 USER DECISIONS AND BLOCKERS — KAATYA

- **Document ID:** `P5-GATE0-002`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04` *(Revised `2026-12-05`)*
- **Gate 0 Status:** **`NOT PASSED`** · **Gate 1 Status:** **`CLOSED — ACCEPTED WITH OBSERVATION`** · **Gate 2 Status:** **`NOT PASSED`** · **MP-5B Planning:** **`CLOSED — USER ACCEPTED`**
- **Rule:** No option is selected on the user's behalf. `DEC-5B-03`, `DEC-5B-05` (`Option C`), `DEC-5B-06`, and `G2-DEC-01` (`75 MiB`/`90 MiB` warning thresholds) are **`APPROVED — USER CONFIRMED — DESIGN ONLY`** / **`USER APPROVED — DESIGN POLICY ONLY`** (implementation remains `NOT AUTHORIZED`). `UD-MP4B-001`–`005` are **approved project directions** (not `USER DECISION REQUIRED`), with `UD-MP4B-001` lifecycle validation `OUTSTANDING`, `UD-MP4B-002` numeric memory reserve `NOT APPROVED`, and `UD-MP4B-003` final Coordinator model `NOT SELECTED`. `DEC-5B-01`, `DEC-5B-02`, and `DEC-5B-04` remain unresolved (`USER DECISION REQUIRED`). Remaining Gate 2 engineering/purge choices (`G2-DEC-02`–`07`) remain `PENDING USER APPROVAL`.

---

## 1. Approved vs. Open Security-Design Decisions (`DEC-5B-01` – `DEC-5B-06`)

### `DEC-5B-01` — SQLite Anti-Rollback & Trust-Anchor Strategy
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-05`)*
- **Available Documented Options:**
  - **Opt 1 (Corruption-only):** Atomic SQLite WAL + integrity digest.
  - **Opt 2A (DPAPI + DB-stored counter):** User-scoped DPAPI HMAC + counter inside SQLite.
  - **Opt 2B (DPAPI + separate Windows-profile counter):** User-scoped DPAPI HMAC + separate user-profile freshness file/registry key.
  - **Opt 3 (TPM 2.0 monotonic/NV counter):** Hardware-backed freshness probe.
  - **Opt 4 (Remote trusted service):** External freshness anchor.
- **Security & Operational Consequences:** Opt 1 detects accidental corruption (`Class 1`) only; Opt 2A does **not** stop rollback (counter rolls back with DB); Opt 2B stops accidental DB-only rollback (`Class 2`) but **cannot** stop same-user malware (`Class 3`) and risks lockout on backup restore; Opt 3 requires unverified TPM hardware/TBS privileges; Opt 4 breaks local-first offline operation (`NFR-006`).
- **Dependencies:** `DEP-5B-04` (TPM monotonic-counter feasibility if Opt 3 chosen).
- **Work Packages Blocked:** `WP-5B-05` (Alternative B Lifecycle, SQLite, and EventRouter) and indirectly `WP-5B-07` hard-cap claim.
- **Information Needed for User to Decide:** Whether v1 threat model excludes `Class 3` same-user rollback (allowing Opt 1 or Opt 2B) or requires a bounded TPM feasibility probe (Opt 3) before `WP-5B-05`.

### `DEC-5B-02` — Cloud Image-Generation Spending Policy & Thresholds
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-07` only)*
- **Available Documented Options:** User-defined per-operation confirmation threshold, daily cap, monthly cap, retry cooldown, and confirmation rule (`DEC-005` per-request default vs. revocable workspace opt-in).
- **Security & Operational Consequences:** Per-op approval enforces local consent; local SQLite ledger provides **best-effort accounting only** (not a guaranteed hard cap while SQLite anti-rollback is unresolved and due to provider billing/timeout delays). Hard cap requires verified provider-side API limits.
- **Dependencies:** `DEC-5B-01` (if stronger local ledger anti-rollback is desired).
- **Work Packages Blocked:** `WP-5B-07` (Cloud Image Generation and Budget) only (does **not** block `WP-5B-01`–`06`).
- **Information Needed for User to Decide:** Exact numeric currency caps (per-op, daily, monthly), cooldown, and confirmation preference.

### `DEC-5B-03` — Log Retention, Rotation & Disk Quota
- **Status:** **`DEC-5B-03 — APPROVED — USER CONFIRMED — DESIGN ONLY`** *(Does NOT authorize implementation.)*
- **Approved Values:** Retention `90 days`; max individual log file `25 MiB`; total logging quota `500 MiB` (`400 MiB` operational logging allocation + `100 MiB` security audit reserve).
- **Related Policy:** See `DEC-5B-06` (`APPROVED — USER CONFIRMED — DESIGN ONLY`) and Gate 2 `G2-DEC-06`/`G2-DEC-07` (`PROPOSED` retention-expiry / purge mechanics).

### `DEC-5B-04` — `EventRouter` Deferred Queue Depth & TTL
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-05`)*
- **Available Documented Options:** User-defined max queued event count, expiry TTL (seconds/minutes), and overflow behavior (reject low-priority background events while preserving cancel/security events).
- **Security & Operational Consequences:** Prevents unbounded memory/SQLite growth during `~15–35s` HDD Coordinator unload/reload cycles (`UD-MP4B-001`).
- **Dependencies:** `UD-MP4B-001` Alternative B lifecycle validation (`OUTSTANDING`).
- **Work Packages Blocked:** `WP-5B-05` (Alternative B Lifecycle, SQLite, and EventRouter).
- **Information Needed for User to Decide:** Exact max queue depth and event TTL.

### `DEC-5B-05` — DACL Access & Recovery Policy (`%LOCALAPPDATA%\KAATYA\run\`, `logs\`)
- **Status:** **`DEC-5B-05 — APPROVED — USER CONFIRMED — DESIGN ONLY`** (`Option C`) *(Does NOT authorize implementation.)*
- **Approved Principals (`Option C`):** Current KAATYA user (permitted), `SYSTEM` (permitted), `Administrators` (permitted).
- **Mandatory Invariants:** Protected DACL (`PROTECTED_DACL_SECURITY_INFORMATION`), inheritance disabled, explicit ACEs only, owner SID == current user SID, **no broad-access ACEs** (`Users`, `Everyone`, `Authenticated Users`, or `ALL APPLICATION PACKAGES`). Do not broaden access beyond approved principals without a new user decision.
- **Dependencies:** `DEP-5B-03` (DACL API feasibility subtest passed in Gate 1 `CLOSED — ACCEPTED WITH OBSERVATION`; `OBS-G1-01` requires `ACE_HEADER` `AceType`/`AceSize` validation in production parsers).

### `DEC-5B-06` — Security Audit-Log Reserve Exhaustion Policy (`100 MiB` Reserve Full)
- **Status:** **`DEC-5B-06 — APPROVED — USER CONFIRMED — DESIGN ONLY`** *(Not implemented, tested, or technically proven.)*
- **Approved Six-Point Policy:**
  1. Warn before the `100 MiB` security audit reserve fills.
  2. Never silently delete security audit records.
  3. Temporarily block security-sensitive actions requiring unavailable audit recording.
  4. Continue safe ordinary functionality wherever possible.
  5. Alert the user when logging fails or the reserve is exhausted.
  6. Resume affected functionality safely after logging capacity is restored.
- **Approved Warning Thresholds (`G2-DEC-01 — USER APPROVED — DESIGN POLICY ONLY`):** `100 MiB` reserve capacity; `75 MiB` (`75%`) early warning; `90 MiB` (`90%`) critical warning; at `100 MiB` exhaustion, apply the six approved `DEC-5B-06` safeguards. *(Design-policy decision only; does NOT authorize implementation.)*
- **Remaining Unresolved Engineering & Policy Details Tracked in Gate 2 (`PENDING USER APPROVAL` — `G2-DEC-02`–`07`):** Class M vs. Class O action classification (including pure local chat), logger failure detection/fallback/alerts, recovery procedure & hysteresis (`< 95 MiB` recommended default — `PENDING USER APPROVAL`), emergency buffer (`64` entries maximum redacted diagnostic metadata recommended default — `PENDING USER APPROVAL`) & concurrent write serialization, operational `400 MiB` quota-overflow behavior preserving `90-day` retention (`G2-DEC-06`), and `> 90-day` security audit purge policy (`G2-DEC-07`).

---

## 2. Six Technical Dependencies (`DEP-5B-01` – `DEP-5B-06`)

| ID | Authoritative Scope | Classification | Validated vs. Unverified Subcomponents | Affected Work Packages |
|---|---|---|---|---|
| `DEP-5B-01` | Tauri scaffold (`App\src-tauri`), WebView2 production origin (`tauri.localhost` vs `tauri://localhost`), and `connect-src` CSP | **`BLOCKED` / `UNVERIFIED`** *(scaffold absent: `APP_SRC_TAURI_EXISTS=False`)* | None validated | `WP-5B-06` |
| `DEP-5B-02` | `llama-server` build 12864 socket, `Host`, shutdown, and key-read behavior | **Partially Validated** *(Gate 1 `CLOSED — ACCEPTED WITH OBSERVATION`)* | **Validated:** `--api-key-file` `READ_ONCE_AT_STARTUP` in router mode (`b12864`). **Unverified:** native `Host`-header rejection, inherited socket support, `/shutdown` endpoint | `WP-5B-01` (key-read timing), `WP-5B-03` (socket/`Host`), `WP-5B-05` (`/shutdown`) |
| `DEP-5B-03` | Windows 10 build 19045 Job Object, TCP (`GetExtendedTcpTable`), reparse-point (`FILE_FLAG_OPEN_REPARSE_POINT`), and DACL API feasibility | **Partially Validated** *(Gate 1 `CLOSED — ACCEPTED WITH OBSERVATION`)* | **Validated (API-level):** `dacl_option_c` (`SetNamedSecurityInfoW`/`GetNamedSecurityInfoW`), `MoveFileExW` atomic rename, `FlushFileBuffers` (API-level only). **Unverified:** `Win32 JobObject`, `GetExtendedTcpTable`, `FILE_FLAG_OPEN_REPARSE_POINT`, AV filter interference | `WP-5B-01` (DACLs/rotation/flush), `WP-5B-02` (`FILE_FLAG_OPEN_REPARSE_POINT`), `WP-5B-03` (`JobObject`/`GetExtendedTcpTable`) |
| `DEP-5B-04` | TPM monotonic-counter feasibility | **`UNVERIFIED`** | None validated | `WP-5B-05` *(only if `DEC-5B-01` Opt 3 chosen)* |
| `DEP-5B-05` | Vite development port (`App\vite.config.ts`) | **`UNVERIFIED`** | None validated | `WP-5B-06` |
| `DEP-5B-06` | Local FLUX.2 runtime (`stable-diffusion.cpp` absent from `Runtime_And_Tools\`); out of scope for the current Gate 0 implementation sequence | **`OUT OF SCOPE`** | Excluded from MP-5B | None in MP-5B *(post-MP-5B)* |
