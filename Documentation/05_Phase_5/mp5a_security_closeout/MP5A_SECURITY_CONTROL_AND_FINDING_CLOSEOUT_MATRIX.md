# MP-5A SECURITY CONTROL AND FINDING CLOSEOUT MATRIX — KAATYA

- **Document ID:** `P5-SEC-CLOSE-002`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Status Rule:** **ALL `26` CONTROLS (`SEC-SC-01`–`SEC-SC-15` AND `SEC-SC-16-PROPOSED`–`SEC-SC-26-PROPOSED`) REMAIN `NOT IMPLEMENTED` / `NOT TESTED` / `NOT RUNTIME-VERIFIED`.**

---

## 1. Security Plan Review Findings Closeout (`SPR-F01` – `SPR-F08`)

| Finding ID | Original Severity | Remediation Spec Reference | Proposed Control(s) | Future Test IDs (`NOT TESTED`) | Residual Risk & Dependencies | Closeout Status |
|---|---|---|---|---|---|---|
| `SPR-F01` | **High** | `P5-SEC-REM-001` Sec 5.1 | `SEC-SC-16-PROPOSED`, `SEC-SC-17-PROPOSED` (clarifies `SEC-SC-11`, `12`) | `SEC-TEST-A01`–`A05` | User could approve allowed workspace delete via social engineering; depends on Phase 6 Rust Core | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` |
| `SPR-F02` | **High** | `P5-SEC-REM-001` Sec 5.2 | `SEC-SC-18-PROPOSED`, `SEC-SC-19-PROPOSED`, `SEC-SC-20-PROPOSED` (clarifies `01`, `03`, `04`, `13`, `14`) | `SEC-TEST-B01`–`B06` | **`ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`**; Alt B lifecycle unvalidated | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` |
| `SPR-F03` | **High** | `P5-SEC-REM-001` Sec 5.3 | `SEC-SC-21-PROPOSED` (clarifies `SEC-SC-06`, `07`, `08`, `10`) | `SEC-TEST-C01`–`C05` | `llama-server.exe` `Host`/socket-inheritance unverified (`BLOCKED BY DEPENDENCY`); DNS-rebinding `NOT VERIFIED` across Layers 1–3 | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` / `BLOCKED BY DEPENDENCY` |
| `SPR-F04` | **High** | `P5-SEC-REM-001` Sec 5.4 | `SEC-SC-22-PROPOSED` (clarifies `SEC-SC-04`, `14`, `15`) | `SEC-TEST-D01`–`D05` | Best-effort cleanup only (no physical SSD/NTFS erasure guarantee); `SYSTEM`/Admins have host privileges; L76 shorthand noted | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` / `BLOCKED BY DEPENDENCY` |
| `SPR-F05` | **Medium** | `P5-SEC-REM-001` Sec 5.5 | `SEC-SC-23-PROPOSED` (clarifies `SEC-SC-11`) | `SEC-TEST-E01`–`E04` | Residual handoff window on `llama-server.exe -m <path>` (mitigated by read-only `Models\` ACLs) | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` |
| `SPR-F06` | **Medium** | `P5-SEC-REM-001` Sec 5.6 | `SEC-SC-24-PROPOSED` (`UD-MP4B-005` / `SEC-002`) | `SEC-TEST-F01`–`F04` | Same-user malware can call DPAPI; approved prompts subject to provider retention; spending caps `REQUIRES USER DECISION` | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` |
| `SPR-F07` | **Medium** | `P5-SEC-REM-001` Sec 5.7 | `SEC-SC-25-PROPOSED` (clarifies `SEC-SC-15`) | `SEC-TEST-G01`–`G03` | Native third-party DLL panic could write OS crash dump; retention/size limits `REQUIRES USER DECISION` | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` |
| `SPR-F08` | **Low** | `P5-SEC-REM-001` Sec 5.8 | `SEC-SC-26-PROPOSED` (clarifies `SEC-SC-01`, `02`, `09`, `10`) | `SEC-TEST-H01`–`H03` | `App\src-tauri` absent (`APP_SRC_TAURI_EXISTS=False`); Tauri/WebView2 `NOT RUNTIME-VERIFIED` | `DOCUMENTED` / `NOT IMPLEMENTED` / `NOT RUNTIME-VERIFIED` / `BLOCKED BY DEPENDENCY` |

---

## 2. Original Security Controls Closeout (`SEC-SC-01` – `SEC-SC-15`)

| Control ID | Remediation Reference | Future Test IDs | Implementation Status | Testing Status | Runtime Verification Status | Key Dependency / Residual Risk |
|---|---|---|---|---|---|---|
| `SEC-SC-01` | `P5-SEC-REM-001` Sec 5.2, 5.8 | `SEC-TEST-B04`, `H01` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `App\src-tauri` unbuilt (`BLOCKED BY DEPENDENCY`) |
| `SEC-SC-02` | `P5-SEC-REM-001` Sec 5.8 | `SEC-TEST-H02` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `tauri.conf.json` unbuilt (`BLOCKED BY DEPENDENCY`) |
| `SEC-SC-03` | `P5-SEC-REM-001` Sec 5.2 | `SEC-TEST-B02`, `D01` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Phase 6 Rust Core `BCryptGenRandom` wrapper |
| `SEC-SC-04` | `P5-SEC-REM-001` Sec 5.2, 5.4 | `SEC-TEST-B02`, `C05`, `D01`–`D04` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `b12864` key read timing; best-effort cleanup only |
| `SEC-SC-05` | `P5-SEC-REM-001` Sec 5.3 | `SEC-TEST-C05` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `whisper-cli.exe` socket poll unexecuted |
| `SEC-SC-06` | `P5-SEC-REM-001` Sec 5.3 | `SEC-TEST-C02` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Loopback stops LAN only; requires `Host` + auth |
| `SEC-SC-07` | `P5-SEC-REM-001` Sec 5.3 | `SEC-TEST-C01` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `GetExtendedTcpTable` PID check; socket-inheritance `NOT VERIFIED` |
| `SEC-SC-08` | `P5-SEC-REM-001` Sec 5.3 | `SEC-TEST-C03`, `C04` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | CORS != auth; dev/prod origin separation unbuilt |
| `SEC-SC-09` | `P5-SEC-REM-001` Sec 5.8 | `SEC-TEST-H02` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Exact WebView2 prod origin `NOT RUNTIME-VERIFIED` |
| `SEC-SC-10` | `P5-SEC-REM-001` Sec 5.3, 5.8 | `SEC-TEST-C04`, `H01` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `App\vite.config.ts` has no dev port; `App\src-tauri` absent |
| `SEC-SC-11` | `P5-SEC-REM-001` Sec 5.1, 5.5 | `SEC-TEST-A02`, `E01`–`E03` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Handle-based upgrade (`SEC-SC-23-PROPOSED`); `Models\` ACLs |
| `SEC-SC-12` | `P5-SEC-REM-001` Sec 5.1 | `SEC-TEST-A01`, `A02` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Must pair with `SEC-SC-16-PROPOSED` for model tool calls |
| `SEC-SC-13` | `P5-SEC-REM-001` Sec 5.2, 5.4 | `SEC-TEST-B01`, `B05`, `D04` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Win32 JobObject behavior `NOT TESTED` on Win10 |
| `SEC-SC-14` | `P5-SEC-REM-001` Sec 5.2, 5.4 | `SEC-TEST-B01`, `B03`, `B05`, `B06`, `D03`, `D04` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | `llama-server.exe` `/shutdown` unverified (`BLOCKED BY DEPENDENCY`) |
| `SEC-SC-15` | `P5-SEC-REM-001` Sec 5.7 | `SEC-TEST-G01`, `G02`, `H03` | `NOT IMPLEMENTED` | `NOT TESTED` | `NOT RUNTIME-VERIFIED` | Retention/size caps `REQUIRES USER DECISION` |

---

## 3. Proposed New Security Controls Closeout (`SEC-SC-16-PROPOSED` – `SEC-SC-26-PROPOSED`)

| Proposed Control ID | Remediation Reference | Finding(s) | Future Test IDs | Current Status |
|---|---|---|---|---|
| `SEC-SC-16-PROPOSED` | `P5-SEC-REM-001` Sec 5.1 | `SPR-F01` | `SEC-TEST-A01`, `A04`, `A05` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` |
| `SEC-SC-17-PROPOSED` | `P5-SEC-REM-001` Sec 5.1 | `SPR-F01` | `SEC-TEST-A02`, `A03`, `A05` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` |
| `SEC-SC-18-PROPOSED` | `P5-SEC-REM-001` Sec 5.2 | `SPR-F02` | `SEC-TEST-B01`, `B02`, `B05`, `B06` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` |
| `SEC-SC-19-PROPOSED` | `P5-SEC-REM-001` Sec 5.2 | `SPR-F02` | `SEC-TEST-B03`, `B06` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` *(Anti-rollback not guaranteed)* |
| `SEC-SC-20-PROPOSED` | `P5-SEC-REM-001` Sec 5.2 | `SPR-F02` | `SEC-TEST-B04` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` |
| `SEC-SC-21-PROPOSED` | `P5-SEC-REM-001` Sec 5.3 | `SPR-F03` | `SEC-TEST-C01`–`C05` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` / `BLOCKED BY DEPENDENCY` |
| `SEC-SC-22-PROPOSED` | `P5-SEC-REM-001` Sec 5.4 | `SPR-F04` | `SEC-TEST-B06`, `D01`–`D05` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` / `BLOCKED BY DEPENDENCY` |
| `SEC-SC-23-PROPOSED` | `P5-SEC-REM-001` Sec 5.5 | `SPR-F05` | `SEC-TEST-A04`, `E01`–`E04` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` |
| `SEC-SC-24-PROPOSED` | `P5-SEC-REM-001` Sec 5.6 | `SPR-F06` | `SEC-TEST-F01`–`F04` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` |
| `SEC-SC-25-PROPOSED` | `P5-SEC-REM-001` Sec 5.7 | `SPR-F07` | `SEC-TEST-G01`–`G03` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT TESTED` / `REQUIRES USER DECISION` |
| `SEC-SC-26-PROPOSED` | `P5-SEC-REM-001` Sec 5.8 | `SPR-F08` | `SEC-TEST-H01`–`H03` | `PROPOSED` / `NOT IMPLEMENTED` / `NOT RUNTIME-VERIFIED` / `BLOCKED BY DEPENDENCY` |
