# MP-5B USER DECISIONS AND DEPENDENCY REGISTER — KAATYA

- **Document ID:** `P5-MP5B-PLAN-003`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Notice:** **DOCUMENTATION-ONLY PLANNING — NO IMPLEMENTATION AUTHORIZED.** Recommendations below are advisory only and do **not** constitute user decisions.

---

## 1. Unresolved User Decisions (`USER DECISION REQUIRED`)

### `DEC-5B-01` — SQLite Checkpoint Authenticity & Anti-Rollback Trust-Anchor Strategy (`SEC-SC-19-PROPOSED` / `WP-5B-05`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocking `WP-5B-05` implementation; `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`)*
- **Why It Matters:** A plain checksum detects accidental corruption (`Class 1`) only; a MAC/HMAC authenticates bytes against external modification (`Class 2`) but does not prevent rollback if an attacker replaces both the DB and its internal counter. Same-user malware (`Class 3`) can access user files and user-scoped DPAPI, and privileged attackers (`Class 4`) control the host OS.
- **Options:**
  1. **Option 1 — Atomic SQLite + Integrity Digest (Corruption-Only):** Resists `Class 1` accidental corruption/crash; zero key custody; easiest backup/restore; makes **no** tamper or rollback claim.
  2. **Option 2 — DPAPI-Sealed HMAC + External OS-Protected Counter:** Resists `Class 1` and `Class 2` (other local users/offline file edits); **does not** resist `Class 3` same-user malware or `Class 4` Admin/SYSTEM; backup/restore of DB without counter triggers lockout.
  3. **Option 3 — Hardware-Backed Monotonic Counter Feasibility Study (e.g., TPM 2.0 NV):** Evaluates whether host TPM 2.0 NV counters are available, accessible without admin elevation, and fast enough on Win10 `i3-6100T` before committing.
- **Reversibility & Resource Impact:** Opt 1 -> Opt 2 is additive via schema migration; Opt 3 requires hardware/OS testing first. Opt 1/2 add negligible CPU/RAM overhead (`<1 ms` per unload).
- **Evidence Needed to Decide:** User's threat-model boundary preference (whether `Class 3` same-user rollback is out-of-scope or requires a separate TPM feasibility study).
- **Advisory Recommendation (Not Selected):** Adopt **Option 1** or **Option 2** with explicit `Class 3`/`Class 4` threat-model exclusion for v1, or authorize a bounded TPM feasibility check (`Option 3`) before `WP-5B-05` Gate 1.

### `DEC-5B-02` — Cloud Image-Generation Numeric Spending Limits & Approval Behavior (`SEC-SC-24-PROPOSED` / `WP-5B-07`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocking `WP-5B-07`)*
- **Why It Matters:** Prevents accidental or model-looped cloud API overspend (`UD-MP4B-005`).
- **Options:** User must specify numeric ceilings (per-operation confirmation threshold, daily cap, monthly cap, and retry cooldown) and confirm whether per-request confirmation remains universal (`DEC-005` default) or allows revocable workspace opt-in up to a cap. *(No currency/numeric values invented here.)*
- **Security & Resource Consequences:** Fail-closed when SQLite budget ledger is unavailable; negligible CPU/RAM impact.
- **Reversibility:** High (configurable policy stored in SQLite/settings).
- **Evidence Needed:** User-approved numeric caps and currency/provider tier preference.

### `DEC-5B-03` — Log Retention Duration, Rotation & Disk Quota (`SEC-SC-25-PROPOSED` / `WP-5B-01`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocking `WP-5B-01` final config)*
- **Why It Matters:** Bounds disk usage on the `150 GiB` HDD while preserving security auditability (`SCR-11`).
- **Options:** User must specify retention duration (days), max single-file rotation size (MiB), and total log storage cap (MiB), plus whether operational logs auto-purge while security audit logs retain longer within the cap. *(No numeric values invented here.)*
- **Reversibility:** High (runtime policy configuration).

### `DEC-5B-04` — `EventRouter` Deferred Queue Max Depth & Expiry TTL (`SEC-SC-20-PROPOSED` / `WP-5B-05`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocking `WP-5B-05`)*
- **Why It Matters:** Bounds memory/SQLite queue growth while the Coordinator is unloaded during heavy tasks (`~15–35s` HDD load + task runtime) without silently dropping cancel/security events.
- **Options:** User must approve max deferred event count and expiry TTL (seconds/minutes), plus overflow policy (reject new low-priority background work fail-closed while preserving user cancel/security events). *(No numeric values invented here.)*
- **Reversibility:** High (Rust Core config).

### `DEC-5B-05` — Additional Governance Decisions Already Pending Outside Security (`UD-MP4B-002`, `UD-MP4B-003`)
- **Status:** **`USER DECISION REQUIRED`** *(Preserved)*
- **Items:** (1) Final Coordinator model selection (`UD-MP4B-003`: `Qwen3-1.7B-Q4_K_M` vs `SmolLM2-1.7B-Instruct-Q4_K_M` vs `qwen2.5-1.5b-instruct-q4_k_m` — **not selected here**); (2) System-wide memory testing & numeric reserve approval (`UD-MP4B-002` — **not approved here**); (3) Optional `SYSTEM`/`Administrators` ACE inclusion policy confirmation for `SEC-SC-22-PROPOSED` / `25-PROPOSED` DACLs (vs. pure current-user ACEs if OS handle mechanics permit).

---

## 2. Technical Dependencies (`UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED`)

| Dependency ID | Affected Work Package(s) | Technical Unknown / Prerequisite | Current Status |
|---|---|---|---|
| `DEP-5B-01` | `WP-5B-06` | `App\src-tauri` and `tauri.conf.json` do not exist (`APP_SRC_TAURI_EXISTS=False`); exact Windows 10 WebView2 production origin (`tauri.localhost` vs `tauri://localhost`) and `connect-src` behavior unverified | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-02` | `WP-5B-03`, `05`, `01` | `llama-server.exe` (`b12864`) support for: (a) inherited listening socket handles, (b) native strict `Host`-header rejection vs needing a Rust loopback reverse proxy, (c) clean `/shutdown` endpoint, and (d) startup-only vs continuous `--api-key-file` reads / pipe delivery | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-03` | `WP-5B-01`, `02`, `03` | Windows 10 Build 19045 Rust behavior for Win32 JobObject `KILL_ON_JOB_CLOSE`, `GetExtendedTcpTable` PID-port check, `FILE_FLAG_OPEN_REPARSE_POINT`, and `SetNamedSecurityInfoW` protected DACLs | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-04` | `WP-5B-05` | Windows 10 TPM 2.0 monotonic-counter availability/permissions (only relevant if user selects `DEC-5B-01` Opt 3) | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-05` | `WP-5B-06` | `App\vite.config.ts` currently defines no dev server port; must pin explicit dev port for `SEC-SC-10` / `21-PROPOSED` dev-only allowlist | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-06` | *(Post-MP-5B)* | Local FLUX.2 diffusion runtime (`stable-diffusion.cpp`) absent from `Runtime_And_Tools\`; feasibility separate per `UD-MP4B-005` | `OUT OF SCOPE FOR MP-5B` |
