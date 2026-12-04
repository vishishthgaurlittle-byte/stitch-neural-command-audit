# MP-5A SECURITY OPEN DECISIONS AND DEPENDENCIES — KAATYA

- **Document ID:** `P5-SEC-CLOSE-003`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Governance Rule:** User decisions, technical validation, and implementation authorization are strictly separate gates. No numeric values, model winners, or architectural tiers are selected on the user's behalf.

---

## 1. Five Established User Decisions (`UD-MP4B-001` – `UD-MP4B-005`)

| Decision ID | User Decision (Already Decided) | Validation & Implementation Status |
|---|---|---|
| `UD-MP4B-001` | **Alternative B decided:** unload/switch off the main Coordinator for heavy tasks and restart afterward. | **`COORDINATOR LIFECYCLE VALIDATION: OUTSTANDING.`** Not implemented or tested. |
| `UD-MP4B-002` | **Test first, then determine a safe memory limit.** | **`NUMERIC MEMORY RESERVE: NOT APPROVED.`** Isolated MP-5A-R memory observations do not establish a system-wide reserve. |
| `UD-MP4B-003` | **Test all three Coordinator candidates first.** | **`FINAL COORDINATOR MODEL: NOT SELECTED.`** All three candidates tested; selection remains pending the user's choice. |
| `UD-MP4B-004` | **Review the security plan, then build.** | Review (`af418836...`) & remediation design (`f5ccd508...`) completed. **`SECURITY IMPLEMENTATION: NOT AUTHORIZED.`** |
| `UD-MP4B-005` | **Hybrid image-generation direction:** online-first, local later. | Product direction recorded (`DEC-003`, `DEC-005`). Feasibility and implementation remain separate. |

---

## 2. Four Unresolved Security-Design Decisions (`REQUIRES USER DECISION`)

| Decision Area | Control(s) | Options / What Must Be Decided | Trade-Offs & Security Consequence |
|---|---|---|---|
| **1. SQLite checkpoint authenticity & anti-rollback tier** | `SEC-SC-19-PROPOSED` (`SPR-F02`) | **Opt 1:** Atomic SQLite + digest (corruption-only) vs. **Opt 2:** DPAPI-HMAC + external OS-protected counter (vs. Class 2 external modification) vs. **Opt 3:** Investigate TPM 2.0 monotonic counter feasibility. | Opt 1 makes no tamper/rollback claim; Opt 2 resists Class 2 but **cannot** resist Class 3 same-user malware and risks lockout on backup restore; Opt 3 requires unverified hardware/OS support. **`ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`.** |
| **2. Cloud image-generation numeric spending limits** | `SEC-SC-24-PROPOSED` (`SPR-F06`) | Exact per-operation, daily, and monthly spending caps plus cooldown thresholds. | Prevents runaway API spend; fail-closed when budget ledger is unavailable. |
| **3. Log retention duration & max storage size** | `SEC-SC-25-PROPOSED` (`SPR-F07`) | Exact retention duration (days) and maximum disk quota (MiB) for `%LOCALAPPDATA%\KAATYA\logs\`. | Bounds disk usage on `150 GiB` HDD while preserving auditability. |
| **4. `EventRouter` deferred queue max depth & TTL** | `SEC-SC-20-PROPOSED` (`SPR-F02`) | Exact maximum queued event count and expiry TTL across Alternative B unloads. | Prevents unbounded queue growth while avoiding silent drop of security/cancel events. |

---

## 3. Technical Dependencies (`BLOCKED BY DEPENDENCY` — Separate from User Decisions)

1. **`App\src-tauri` scaffold absent (`APP_SRC_TAURI_EXISTS=False`):** Blocks runtime verification of Tauri v2 IPC capabilities (`SEC-SC-01`, `10`, `26-PROPOSED`), WebView2 CSP (`SEC-SC-02`, `09`), and exact Windows 10 production origin string (`tauri.localhost` vs. `tauri://localhost`).
2. **`llama-server.exe` (`b12864`) unverified runtime capabilities:**
   - Whether it supports inherited listening socket handles (`SEC-SC-07`, `21-PROPOSED`).
   - Whether it enforces strict `Host`-header rejection natively or requires a Rust loopback reverse proxy (`SEC-SC-21-PROPOSED`).
   - Whether it exposes a clean `/shutdown` endpoint (`SEC-SC-14`).
   - Whether `--api-key-file` is read once at startup or continuously (`SEC-SC-04`, `22-PROPOSED`), and whether pipe/fd key delivery is supported.
3. **Windows 10 runtime & hardware primitives (`NOT TESTED`):**
   - Win32 JobObject `KILL_ON_JOB_CLOSE` handle inheritance (`SEC-SC-13`).
   - `GetExtendedTcpTable` PID-to-port verification (`SEC-SC-21-PROPOSED`).
   - Windows TPM 2.0 monotonic-counter availability/permissions if Opt 3 is ever explored (`SEC-SC-19-PROPOSED`).
4. **Local diffusion runtime absent:** `stable-diffusion.cpp` is not installed in `Runtime_And_Tools\`; local FLUX.2 feasibility remains uninvestigated (`UD-MP4B-005`).

---

## 4. Explicit Separation of Gates

1. **User Decisions:** Establish product and risk-tolerance direction (`UD-MP4B-001`–`005` + Section 2 items).
2. **Validation:** Proves runtime behavior via controlled empirical tests (`MP-5A` benchmarks were isolated; Alternative B lifecycle & security tests remain `NOT TESTED`).
3. **Implementation Authorization:** Requires a separate explicit user instruction. **Neither MP-5A closeout nor MP-5A remediation design authorizes security implementation or MP-5B.**
