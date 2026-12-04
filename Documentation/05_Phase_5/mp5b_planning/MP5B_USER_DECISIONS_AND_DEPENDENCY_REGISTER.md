# MP-5B USER DECISIONS AND DEPENDENCY REGISTER — KAATYA

- **Document ID:** `P5-MP5B-PLAN-003`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Notice:** **DOCUMENTATION-ONLY PLANNING — NO IMPLEMENTATION AUTHORIZED.** Recommendations below are advisory only and do **not** constitute user decisions.

---

## 1. Decision Categorization (Global vs. Work-Package-Specific vs. Deferred)

1. **Category 1 — Global Implementation Authorization:** Required before any MP-5B implementation begins (`Gate 0`: overall scope, WP scope & exclusions, threat model & boundaries, implementation order, rollback/recovery expectations, permitted files/subsystems).
2. **Category 2 — Work-Package-Specific Prerequisites:** Block only the specific package(s) that depend on them (`DEC-5B-01` & `DEC-5B-04` -> `WP-5B-05`; `DEC-5B-02` -> `WP-5B-07`; `DEP-5B-01`/`05` -> `WP-5B-06`; `DEP-5B-02` -> `WP-5B-03`/`05`; `DEP-5B-03` -> `WP-5B-01`/`02`/`03`; Alt B lifecycle validation -> `WP-5B-05` acceptance). *(Note: `DEC-5B-03`, `DEC-5B-05`, and `DEC-5B-06` are now `APPROVED — USER CONFIRMED — DESIGN ONLY`; this does NOT authorize implementation, and `WP-5B-01` still requires `DEP-5B-02`/`03` validation and `DEC-5B-06` engineering specification.)*
3. **Category 3 — Deferred Decisions That Need Not Block Unrelated Work:** `UD-MP4B-003` (final Coordinator model), `UD-MP4B-002` (numeric memory reserve), `UD-MP4B-001` (Alt B lifecycle validation), and `UD-MP4B-005` (hybrid image-gen policy). Specifically, `UD-MP4B-003` and `UD-MP4B-002` are **NOT** universal prerequisites for `WP-5B-01`, `02`, `03`, `04`, or `06`.

---

## 2. Work-Package-Specific Unresolved User Decisions (`USER DECISION REQUIRED`)

### `DEC-5B-01` — SQLite Checkpoint Authenticity & Anti-Rollback Trust-Anchor Strategy (`SEC-SC-19-PROPOSED` / `WP-5B-05`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-05` checkpoint authenticity/anti-rollback; `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`)*
- **Distinction of Properties (8 Separate Concepts):** (1) *Accidental corruption* (bit rot/torn write), (2) *Unauthorized modification*, (3) *Checkpoint authenticity* (produced by key-holding Rust Core), (4) *Replay of an older authentic checkpoint*, (5) *Rollback and freshness* (detecting older valid snapshots), (6) *Crash consistency & atomic replacement* (`BEGIN IMMEDIATE` + `wal_checkpoint(TRUNCATE)`), (7) *Same-user compromise* (malware under user SID), (8) *Privileged compromise* (Admin/`SYSTEM`).
- **Mandatory Rule:** **A counter stored only inside SQLite is rolled back with SQLite. A DPAPI-protected HMAC key alone does NOT establish rollback resistance against same-user compromise.**

| Option | Protects | Does NOT Protect | Survives Old DB Snapshot? | Same-User Malware? | Admin / `SYSTEM`? | Dependencies & Recovery | Perf / Reliability & Validation Needed |
|---|---|---|---|---|---|---|---|
| **Opt 1: Corruption Detection Only** (Atomic SQLite + digest) | Accidental corruption & crash consistency | External tampering, authenticity, replay, rollback | **No** | Defeated | Defeated | Zero external keys; easiest backup/restore | `<1 ms`; validate with `SEC-TEST-B03a` |
| **Opt 2A: DPAPI Key + DB-Stored Counter** | Accidental corruption + external unprivileged edit (`Class 2`) | **Rollback** (counter rolls back with DB), same-user/admin | **No** | Defeated (DPAPI + file access) | Defeated | User-scoped DPAPI; no separate counter file | `<1 ms`; cannot claim anti-rollback |
| **Opt 2B: DPAPI Key + Separate Windows-Profile Freshness Anchor** (e.g., separate DPAPI-sealed counter file/registry key) | Corruption + `Class 2` external edit + accidental DB-only snapshot restore | **Same-user malware** (can invoke user DPAPI & overwrite user registry/file), Admin/`SYSTEM` | Only if old DB restored *without* rolling back the separate anchor | **Defeated** (same-user can reset anchor) | Defeated | Anchor desync on backup restore blocks load; needs explicit recovery policy | `<2 ms`; validate desync & `Class 2` (`UNVERIFIED`) |
| **Opt 3: TPM 2.0 Monotonic / NV Counter** | Hardware-anchored freshness (if OS-gated) | Privileged Admin/`SYSTEM` | **Yes** (if NV write succeeds) | Resisted only if OS/ACL gates TPM NV from normal user code | Defeated | Requires TPM 2.0 hardware, Windows TBS/NV permissions, NV wear/quota | `UNVERIFIED` on host Win10 `i3-6100T`; TPM feasibility probe required |
| **Opt 4: Remote Trusted Service** | External freshness anchor | Privileged local host, offline use | **Yes** (when online) | Resisted for remote-anchored state | Defeated locally | **Breaks local-first offline requirement (`NFR-006`)** | Network latency; fails closed offline |

- **Advisory Recommendation (Not Selected):** Adopt **Opt 1** or **Opt 2B** with explicit `Class 3`/`Class 4` rollback exclusion for v1, or authorize a bounded `Opt 3` TPM feasibility study before `WP-5B-05` Gate 1.

### `DEC-5B-02` — Cloud Image-Generation Spending Policy & Guarantees (`SEC-SC-24-PROPOSED` / `WP-5B-07`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-07` only; does NOT block `WP-5B-01`–`06`)*
- **Honest Enforcement Scope (Consistent with Unresolved SQLite Rollback):**
  - **Per-operation user approval:** Enforces a local consent boundary (`DEC-005` default).
  - **Local SQLite budget ledger:** Provides accounting and **best-effort budget enforcement only**—**NOT** a guaranteed hard spending cap while SQLite rollback resistance is unresolved.
  - **Provider-side account/API limits:** A true hard spending cap requires a provider-supported server-side limit (`UNVERIFIED` per provider). If none exists, the UI must disclose that limitation.
  - **Failure & Edge Cases:** Network/service unavailable -> fail closed; ledger corrupt/inconsistent -> fail closed; restoration of an older ledger snapshot -> resets local counters unless external anti-rollback exists; concurrent/duplicate requests -> single-flight lock + `idempotency_key` + explicit retry confirmation; retry/timeout uncertainty & provider billing/reporting delays -> local ledger can lag actual provider billing.
- **Decision Required:** User must specify numeric spending thresholds/caps (no currency or rupee cap invented here) and approval policy (`DEC-005`).

### `DEC-5B-03` — Log Retention Duration, Rotation & Disk Quota (`SEC-SC-25-PROPOSED` / `WP-5B-01`)
- **Status:** **`DEC-5B-03 — APPROVED — USER CONFIRMED — DESIGN ONLY`** *(Does NOT authorize implementation.)*
- **Approved Values:**
  - Retention period: **`90 days`**
  - Maximum individual log file size: **`25 MiB`**
  - Total log storage quota: **`500 MiB`**
  - Ordinary operational log allocation: **`400 MiB`**
  - Reserved security audit log allocation: **`100 MiB`** (`400 MiB + 100 MiB = 500 MiB`)
- **Related Policy:** Security audit-reserve exhaustion policy is approved under **`DEC-5B-06 — APPROVED — USER CONFIRMED — DESIGN ONLY`**.

### `DEC-5B-04` — `EventRouter` Deferred Queue Max Depth & Expiry TTL (`SEC-SC-20-PROPOSED` / `WP-5B-05`)
- **Status:** **`USER DECISION REQUIRED`** *(Blocks `WP-5B-05`)*
- **Decision Required:** User must approve max deferred event count, expiry TTL, and overflow behavior (reject low-priority background work fail-closed while preserving user cancel/security events). *(No numeric values invented here.)*

### `DEC-5B-05` — Windows DACL Access & Recovery Policy (`SEC-SC-22-PROPOSED`, `25-PROPOSED` / `WP-5B-01`)
- **Status:** **`DEC-5B-05 — APPROVED — USER CONFIRMED — DESIGN ONLY`** (`Option C`) *(Does NOT authorize implementation.)*
- **Protected Boundaries:** `%LOCALAPPDATA%\KAATYA\run\` (`*.key`) and `%LOCALAPPDATA%\KAATYA\logs\` (`*.log`).
- **Approved Principals (`Option C`):**
  - Current KAATYA application user SID: **Permitted**
  - `SYSTEM`: **Permitted**
  - `Administrators`: **Permitted**
- **Mandatory Invariants:** Owner SID == current application user SID; inheritance disabled (`PROTECTED_DACL_SECURITY_INFORMATION`); explicit ACEs only; **zero** ACEs for `Users`, `Everyone`, `Authenticated Users`, or `ALL APPLICATION PACKAGES`. Do not broaden access beyond the approved principals without a new user decision.
- **Future Verification:** `icacls` / Win32 `GetNamedSecurityInfoW` inspection (`SEC-TEST-D01`, `D02`, `G01` — `NOT EXECUTED`).

### `DEC-5B-06` — Security Audit-Log Reserve Exhaustion Policy (`100 MiB` Reserve Full) (`SEC-SC-25-PROPOSED` / `WP-5B-01`)
- **Status:** **`DEC-5B-06 — APPROVED — USER CONFIRMED — DESIGN ONLY`** *(User explicitly stated: "I approve DEC-5B-06." Not implemented, tested, or technically proven.)*
- **Approved Policy:**
  1. Warn the user before the `100 MiB` security audit reserve becomes full.
  2. Never silently delete security audit records to make room.
  3. If required audit recording is unavailable, temporarily block security-sensitive actions that require that audit record.
  4. Continue safe ordinary functionality wherever possible.
  5. Alert the user when logging fails or the security reserve is exhausted.
  6. Resume affected functionality safely after logging capacity is restored.
- **Unresolved Engineering Details Requiring Future Specification & Validation (Not Settled):**
  - Warning thresholds and escalation behavior.
  - Definition and classification of mandatory-audit actions.
  - Logger failure behavior and fallback alert mechanism.
  - Recovery procedure after capacity is restored.
  - Handling of emergency records and concurrent writes.
  - Interaction between the `90-day` retention rule and the `100 MiB` reserved capacity.

---

## 3. Deferred Project Decisions (`Category 3` — Do Not Block Unrelated Security Work)

| Decision ID | Authoritative Status | Impact on MP-5B |
|---|---|---|
| `UD-MP4B-001` | Alternative B decided; lifecycle validation **`OUTSTANDING`** | Blocks lifecycle-dependent acceptance in `WP-5B-05` only; does not block `WP-5B-01`–`04`, `06`. |
| `UD-MP4B-002` | Test first, then determine safe limit; numeric reserve **`NOT APPROVED`** | Does not block `WP-5B-01`–`04`, `06`, `07`. |
| `UD-MP4B-003` | All 3 candidates tested; final Coordinator model **`NOT SELECTED`** | Does not block `WP-5B-01`–`04`, `06`, `07`. |
| `UD-MP4B-004` | Review plan, then build; implementation **`NOT AUTHORIZED`** | Global Gate 0 boundary. |
| `UD-MP4B-005` | Hybrid direction decided (online-first, local later) | Local diffusion out-of-scope for MP-5B; cloud path gated by `DEC-5B-02` in `WP-5B-07`. |

---

## 4. Technical Dependencies (`UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED`)

| Dependency ID | Affected Work Package(s) | Technical Unknown / Prerequisite | Current Status |
|---|---|---|---|
| `DEP-5B-01` | `WP-5B-06` | `App\src-tauri` and `tauri.conf.json` absent (`APP_SRC_TAURI_EXISTS=False`); Win10 WebView2 prod origin (`tauri.localhost` vs `tauri://localhost`) & `connect-src` unverified | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-02` | `WP-5B-03`, `05`, `01` | `llama-server.exe` (`b12864`) inherited socket support, native `Host` validation vs Rust proxy need, `/shutdown` endpoint, and `--api-key-file` read timing unverified | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-03` | `WP-5B-01`, `02`, `03` | Win10 Build 19045 Rust behavior for Win32 JobObject, `GetExtendedTcpTable`, `FILE_FLAG_OPEN_REPARSE_POINT`, `SetNamedSecurityInfoW` | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-04` | `WP-5B-05` | Win10 TPM 2.0 monotonic-counter availability/permissions (only if `DEC-5B-01` Opt 3 selected) | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-05` | `WP-5B-06` | `App\vite.config.ts` defines no dev port yet | `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED` |
| `DEP-5B-06` | *(Post-MP-5B)* | Local FLUX.2 runtime (`stable-diffusion.cpp`) absent from `Runtime_And_Tools\`; feasibility separate | `OUT OF SCOPE FOR MP-5B` |
