# MP-5B FINAL ACCEPTANCE AND OPEN ITEMS REGISTER — KAATYA

- **Document ID:** `P5-MP5B-CLOSE-002`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Separation Rule:** **Accepted planning documentation is strictly separate from unimplemented security controls (`NOT IMPLEMENTED / NOT TESTED`) and unexecuted future tests (`PLANNED ONLY / NOT EXECUTED`).**

---

## 1. Planning Deliverable Acceptance Status (`52bff6b126a36c28b1ca3c0fbe567c608c69270b`)

| Deliverable | Planning Status | SHA-256 (Verified Remote & Local) |
|---|---|---|
| `MP5B_IMPLEMENTATION_MASTER_PLAN.md` | `READY FOR FINAL ACCEPTANCE / CLOSEOUT` | `1f9bbb8b4fa7b307c7dfdf7cdbb8f42d7b8ccd5903ca2840fa6ed148e321b551` |
| `MP5B_WORK_PACKAGE_AND_ACCEPTANCE_MATRIX.md` | `READY FOR FINAL ACCEPTANCE / CLOSEOUT` | `0c9328603065d9953904276dadda5a80198bb9a4a93270773e741265a6087d13` |
| `MP5B_USER_DECISIONS_AND_DEPENDENCY_REGISTER.md` | `READY FOR FINAL ACCEPTANCE / CLOSEOUT` | `62bd08661423b3918e85847cd9657612cbd7add5f9d9712712f1f39a1845c345` |
| `MP5B_IMPLEMENTATION_AUTHORIZATION_GATE.md` | `READY FOR FINAL ACCEPTANCE / CLOSEOUT` | `33480d0c5f465c3633ab8b2495765b8e40ad322ea3c3d71019243b5e586cec49` |
| `MP5B_PLANNING_SHA256SUMS.txt` | `READY FOR FINAL ACCEPTANCE / CLOSEOUT` | `1cce0d7e3927b39a8fc07e9c8c1f63569038edafd59126cc8687e726bfa163eb` |

---

## 2. Seven Work Packages & Unresolved Prerequisites (`NOT STARTED / NOT AUTHORIZED`)

| Work Package | Implementation Status | Unresolved Global & Package-Specific Prerequisites |
|---|---|---|
| `WP-5B-01` (Secrets, DACLs, Logging) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `DEC-5B-03` (log retention/quota), `DEC-5B-05` (DACL policy), `DEP-5B-02` (`b12864` key-read timing), `DEP-5B-03` (Win10 DACL APIs) |
| `WP-5B-02` (Handle-Based FS) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `WP-5B-01`, `DEP-5B-03` (`FILE_FLAG_OPEN_REPARSE_POINT`) |
| `WP-5B-03` (Process, Loopback, `Host`, CLI) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `WP-5B-01`, `02`, `DEP-5B-02` (socket/`Host`), `DEP-5B-03` (JobObject/`GetExtendedTcpTable`) |
| `WP-5B-04` (Model Isolation & Tool Auth) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `WP-5B-01`, `02` |
| `WP-5B-05` (Alt B Lifecycle, SQLite, `EventRouter`) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `WP-5B-01`, `03`, `04`, `DEC-5B-01` (SQLite trust anchor), `DEC-5B-04` (queue depth/TTL), `DEP-5B-02` (`/shutdown`), Alt B lifecycle validation |
| `WP-5B-06` (Tauri v2 IPC, CSP, Origins) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `WP-5B-01`–`05`, `DEP-5B-01` (`App\src-tauri` scaffold), `DEP-5B-05` (`vite.config.ts` dev port) |
| `WP-5B-07` (Cloud Image Gen & Budget) | `NOT STARTED / NOT AUTHORIZED` | Gate 0, `WP-5B-01`, `04`, `05`, `06`, `DEC-5B-02` (cloud spending policy & thresholds) |

---

## 3. Five Established User Decisions & Five Open Design Decisions

### 3.1 Established User Decisions (`UD-MP4B-001` – `UD-MP4B-005`)
- `UD-MP4B-001`: Alternative B decided (unload Coordinator for heavy tasks); **Coordinator Alternative B lifecycle validation: `OUTSTANDING`**.
- `UD-MP4B-002`: Test first, then determine safe limit; **Numeric memory reserve: `NOT APPROVED`**.
- `UD-MP4B-003`: All three candidates tested; **Final Coordinator model: `NOT SELECTED`**.
- `UD-MP4B-004`: Review security plan, then build; **MP-5B security implementation: `NOT STARTED / NOT AUTHORIZED`**.
- `UD-MP4B-005`: Hybrid direction decided (online-first, local later); feasibility/implementation separate.

### 3.2 Open Security-Design Decisions (`USER DECISION REQUIRED`)
1. `DEC-5B-01` — SQLite anti-rollback strategy (`Opt 1` corruption-only vs `Opt 2A`/`2B` DPAPI-HMAC vs `Opt 3` TPM 2.0 study).
2. `DEC-5B-02` — Cloud spending policy and thresholds (blocks `WP-5B-07` only; local SQLite ledger is best-effort, not a guaranteed hard cap).
3. `DEC-5B-03` — Log retention, rotation, and disk quota.
4. `DEC-5B-04` — `EventRouter` deferred queue depth and TTL.
5. `DEC-5B-05` — DACL access and recovery policy (`Opt A` Owner-only vs `Opt B` Owner+`SYSTEM` vs `Opt C` Owner+`SYSTEM`+`Administrators`).

---

## 4. Technical Dependencies & Remaining Observations

- **Unverified Technical Dependencies (`UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED`):**
  - `DEP-5B-01`: `App\src-tauri` absent (`APP_SRC_TAURI_EXISTS=False`); Windows 10 WebView2 prod origin & CSP unverified.
  - `DEP-5B-02`: `llama-server.exe` (`b12864`) inherited socket support, native `Host` validation vs Rust reverse proxy need, `/shutdown` endpoint, and `--api-key-file` read timing unverified.
  - `DEP-5B-03`: Windows 10 Build 19045 Rust behavior for JobObjects, `GetExtendedTcpTable`, `FILE_FLAG_OPEN_REPARSE_POINT`, and protected DACLs unverified.
  - `DEP-5B-04`: Windows 10 TPM 2.0 monotonic-counter availability/permissions unverified.
  - `DEP-5B-05`: `App\vite.config.ts` dev port unconfigured.
  - `DEP-5B-06`: Local diffusion runtime (`stable-diffusion.cpp`) absent and out-of-scope for MP-5B.
- **Remaining Observations & Limitations:**
  - `DOC-MAINT-01`: `MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` L76 `T-06` shorthand (`owner DACL`, `zero/delete + boot sweep`) remains logged as a future controlled revision item; the accepted MP-5A package is preserved untouched.
  - All `26` security controls remain `NOT IMPLEMENTED / NOT TESTED`, and all `35` future security tests remain `PLANNED ONLY / NOT EXECUTED`.
