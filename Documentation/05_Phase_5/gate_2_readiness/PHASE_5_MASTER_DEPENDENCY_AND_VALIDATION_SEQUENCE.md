# KAATYA Phase 5 — Master Dependency, Work-Package Readiness & Validation Sequence

**Document ID:** `P5-MASTER-SEQ-001`  
**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit` (`main`)  
**Date:** `2026-12-05`  
**Gate 0 Status:** **`NOT PASSED`** · **Overall Gate 1 Formal Status:** **`NOT PASSED`** · **`WP-5B-01`-Scoped Gate 1 Evidence Closure:** **`CLOSED — ACCEPTED WITH OBSERVATION`** · **Gate 2 Status:** **`NOT PASSED`**  
**Work Packages `WP-5B-01` through `WP-5B-07`:** **`NOT AUTHORIZED`**

---

## 1. Authoritative Technical Dependency Breakdown (`DEP-5B-01` – `DEP-5B-06`)

*(Validating one subcomponent never validates an entire dependency.)*

| Dependency | Validated Subcomponents | Unverified Subcomponents | Dependent WPs | Evidence Needed to Close | Bounded Validation & Auth Required? |
|---|---|---|---|---|---|
| `DEP-5B-01` | None | `App\src-tauri` scaffold (`APP_SRC_TAURI_EXISTS=False`), Win10 WebView2 prod origin (`tauri.localhost` vs `tauri://localhost`), `connect-src` CSP | `WP-5B-06` | Created `src-tauri` scaffold + `SEC-TEST-H01`–`H03` DevTools captures | Yes — requires `WP-5B-06` / scaffold authorization |
| `DEP-5B-02` | `--api-key-file` `READ_ONCE_AT_STARTUP` (`b12864` router mode, `127.0.0.1:58715`) | Native `Host`-header rejection vs Rust proxy, inherited socket support, `/shutdown` endpoint | `WP-5B-01` (done), `WP-5B-03` (`Host`/socket), `WP-5B-05` (`/shutdown`) | Bounded probe of `b12864` `Host` validation, socket inheritance, and `/shutdown` exit behavior | Yes — bounded Gate 1/2 probe requires explicit user authorization |
| `DEP-5B-03` | `dacl_option_c` (programmatic ACE tuple match), `MoveFileExW` share-delete, `FlushFileBuffers` (API-level only) | `Win32 JobObject`, `GetExtendedTcpTable`, `FILE_FLAG_OPEN_REPARSE_POINT`, AV filter interference, power-loss durability | `WP-5B-01` (bounded APIs done; `OBS-G1-01` for prod), `WP-5B-02` (reparse), `WP-5B-03` (JobObject/TCP) | Bounded Win32 probe for `FILE_FLAG_OPEN_REPARSE_POINT`, `JobObject`, `GetExtendedTcpTable` | Yes — bounded probe requires explicit user authorization |
| `DEP-5B-04` | None | Win10 TPM 2.0 monotonic-counter availability & TBS/NV permissions | `WP-5B-05` *(only if `DEC-5B-01` Opt 3 chosen)* | Bounded TPM/TBS feasibility probe | Only if user selects `DEC-5B-01` Opt 3; requires explicit auth |
| `DEP-5B-05` | None | `App/vite.config.ts` dev server port | `WP-5B-06` | Defined dev port + `SEC-TEST-H01`–`H03` | Yes — requires `WP-5B-06` authorization |
| `DEP-5B-06` | N/A | Local FLUX.2 runtime (`stable-diffusion.cpp` absent) | None in MP-5B (`OUT OF SCOPE`) | Separate post-MP-5B feasibility | Out of scope for MP-5B |

---

## 2. Work-Package Readiness Matrix (`WP-5B-01` – `WP-5B-07`)

All seven work packages remain **`NOT AUTHORIZED`**:

1. **`WP-5B-01` — Secrets, DACL, and Logging** *(Can proceed first once authorized; `OBS-G1-01` applies)*
   - **Scope:** CSPRNG bearer keys, Option C DACLs (`run\`, `logs\`), unified redaction, CRLF/ANSI escaping, orphan sweep, `400/100 MiB` quota + `DEC-5B-06` / `G2-DEC-01`–`07`.
   - **Prerequisites & Approved Decisions:** Gate 0 global auth; `DEC-5B-03`, `DEC-5B-05` (`Option C`), `DEC-5B-06`, `G2-DEC-01`–`07` (`USER APPROVED — DESIGN POLICY ONLY`).
   - **Unresolved Decisions / Unverified Deps:** None for user design; `DEP-5B-02` key-read & `DEP-5B-03` DACL/rotation/API flush passed bounded Gate 1 (`OBS-G1-01` pending in prod).
   - **Required Evidence & Acceptance:** `SEC-TEST-D01`–`D05`, `G01`–`G03`; **all 5 `OBS-G1-01` ACE-header validation criteria**; `0` leaked secrets.
   - **Security Boundaries & Auth Needed:** `TB-5` (`%LOCALAPPDATA%\KAATYA\run\`, `logs\`); requires **explicit `WP-5B-01` implementation authorization**.
2. **`WP-5B-02` — Handle and Filesystem** *(Blocked by `WP-5B-01` + `DEP-5B-03` reparse-point)*
   - **Scope:** Handle-based FS I/O, `FILE_FLAG_OPEN_REPARSE_POINT`, object ID check, `\\?\`/UNC/ADS rejection.
   - **Unverified Deps:** `DEP-5B-03` (`FILE_FLAG_OPEN_REPARSE_POINT`).
   - **Required Evidence:** `SEC-TEST-E01`–`E04`; requires explicit `WP-5B-02` auth.
3. **`WP-5B-03` — Process, Loopback, and CLI** *(Blocked by `WP-5B-01`/`02` + `DEP-5B-02`/`03`)*
   - **Scope:** Win32 JobObject tree containment, `127.0.0.1` bind, `GetExtendedTcpTable` PID check, Layer 1 `Host` allowlist, CORS `*` removal, `whisper-cli.exe` `0`-socket check.
   - **Unverified Deps:** `DEP-5B-02` (`Host`/socket), `DEP-5B-03` (`JobObject`, `GetExtendedTcpTable`).
   - **Required Evidence:** `SEC-TEST-C01`–`C05`; requires explicit `WP-5B-03` auth.
4. **`WP-5B-04` — Model Isolation and Tool Authorization** *(Blocked by `WP-5B-01`/`02`)*
   - **Scope:** Tool allowlist, strict JSON schema, categorized OS/FS policy, non-model-forged UI confirmation tokens.
   - **Required Evidence:** `SEC-TEST-A01`–`A05`; requires explicit `WP-5B-04` auth.
5. **`WP-5B-05` — Alternative B Lifecycle, SQLite, and EventRouter** *(Blocked by `DEC-5B-01`, `DEC-5B-04`, `UD-MP4B-001`, `DEP-5B-02` `/shutdown`, `WP-5B-01`/`03`/`04`)*
   - **Scope:** 12-step Alt B unload/reload, `generation_id` fencing, `K_{G+1}` rotation, SQLite checkpoints (`DEC-5B-01`), `EventRouter` deferred queue (`DEC-5B-04`).
   - **Required Evidence:** `SEC-TEST-B01`–`B06`; requires explicit `WP-5B-05` auth.
6. **`WP-5B-06` — Tauri IPC, CSP, and Origins** *(Blocked by `DEP-5B-01`, `DEP-5B-05`, `WP-5B-01`–`05`)*
   - **Scope:** Tauri v2 `capabilities/*.json`, WebView2 CSP, navigation lock, dev/prod origin separation, `SCR-11`/Top Bar alert surface.
   - **Required Evidence:** `SEC-TEST-H01`–`H03` (+ L2/3 `C03`/`C04`); requires explicit `WP-5B-06` auth.
7. **`WP-5B-07` — Cloud Image Generation and Budget** *(Blocked by `DEC-5B-02`, `WP-5B-01`/`04`/`05`/`06`)*
   - **Scope:** DPAPI provider keys, pre-op disclosure, EXIF/path stripping, single-flight + `idempotency_key`, best-effort local SQLite ledger.
   - **Required Evidence:** `SEC-TEST-F01`–`F04`; requires explicit `WP-5B-07` auth (`DEP-5B-06` `OUT OF SCOPE`).

---

## 3. Recommended Dependency-Ordered Sequence (Minimizes Rework)

1. User resolves or explicitly scopes out applicable Gate 0 decisions (`DEC-5B-01`, `DEC-5B-02`, `DEC-5B-04` in `GATE_0_REMAINING_USER_DECISIONS_PACKAGE.md`) and grants Category 1 Global Implementation Authorization -> **Gate 0 passes**.
2. `WP-5B-01`-scoped Gate 1 evidence closure is recognized (`CLOSED — ACCEPTED WITH OBSERVATION`; already completed, no rerun).
3. `WP-5B-01` Gate 2 controlled pre-implementation readiness review (`OBS-G1-01` 5-pt ACE criteria, `i3-6100T`/HDD constraints, rollback/recovery) -> **Gate 2 passes for `WP-5B-01`**.
4. Separate explicit `WP-5B-01` implementation authorization -> `WP-5B-01` implementation -> **Gate 3** (`SEC-TEST-D01`–`D05`, `G01`–`G03`) -> **Gate 4** final acceptance.
5. Bounded validation before `WP-5B-02`/`03`/`05`: authorize bounded probes for `DEP-5B-03` (`FILE_FLAG_OPEN_REPARSE_POINT`, `JobObject`, `GetExtendedTcpTable`), `DEP-5B-02` (`Host`, socket inheritance, `/shutdown`), and `DEP-5B-04` (only if `DEC-5B-01` Opt 3 chosen) -> `WP-5B-02` -> `03` -> `04` -> `05` (with `UD-MP4B-001` Alt B validation) -> `06` -> `07`.
