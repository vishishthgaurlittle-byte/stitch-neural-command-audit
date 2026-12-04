# MP-5A SECURITY FUTURE VERIFICATION TEST PLAN — KAATYA

- **Document ID:** `P5-SEC-REM-003`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Important Notice:** **THIS IS A FUTURE VERIFICATION TEST PLAN, NOT EXECUTED TEST EVIDENCE.** Zero tests below have been executed. All controls remain **`NOT IMPLEMENTED` / `NOT TESTED` / `NOT RUNTIME-VERIFIED`**. Execution requires separate explicit user authorization in a future phase (e.g., Phase 6).

---

## 1. Test Environment Prerequisites Matrix

| Test Group | Built Tauri App (`App\src-tauri`)? | Rust Core Built? | `llama-server.exe` / Sidecar? | Windows 10 OS Behavior? | Mock/Live Cloud Integration? |
|---|---|---|---|---|---|
| `SEC-TEST-A*` (Model/Tool) | No (unit/int) | **Yes** | Optional (mock model JSON) | Yes (FS paths) | No |
| `SEC-TEST-B*` (Alt B Lifecycle) | Optional | **Yes** | **Yes** | **Yes** (JobObject, SQLite) | No |
| `SEC-TEST-C*` (Loopback/Origin) | Partial (`C04`+WebView2) | **Yes** | **Yes** | **Yes** (`GetExtendedTcpTable`) | No |
| `SEC-TEST-D*` (Win Key File) | No | **Yes** | **Yes** | **Yes** (NTFS DACL, reboot) | No |
| `SEC-TEST-E*` (FS TOCTOU) | No | **Yes** | Optional | **Yes** (NTFS junctions/handles) | No |
| `SEC-TEST-F*` (Cloud Image Gen) | Optional (UI modal) | **Yes** | No | **Yes** (DPAPI) | **Yes** (Mock HTTP server) |
| `SEC-TEST-G*` (Logging/Privacy) | No | **Yes** | **Yes** (stderr capture) | **Yes** (NTFS DACL) | No |
| `SEC-TEST-H*` (Tauri/WebView2) | **Yes** | **Yes** | **Yes** | **Yes** (WebView2 runtime) | No |

---

## 2. Detailed Future Test Procedures (`NOT TESTED`)

### Group A — Model Trust, Tool Arguments & Destructive Operations (`SPR-F01`)
- **`SEC-TEST-A01` (Tool Allowlist & Unknown/Duplicate Fields):**
  - *Objective:* Verify non-allowlisted tools, unknown fields, duplicate JSON keys, and wrong types are rejected.
  - *Preconditions/Setup:* Rust Tool Authorization Layer compiled in test harness; feed crafted `tool_calls` JSON payloads.
  - *Procedure:* Submit (1) unknown tool `run_powershell`, (2) allowed tool with extra field `elevate: true`, (3) duplicate JSON key `{"path":"a","path":"C:\\Windows\\win.ini"}`, (4) oversized string (`> max_len`), (5) `NaN`/out-of-bounds number.
  - *Expected Secure/Rejection Behavior:* Every payload rejected before any FS/OS call; structured denial + audit event emitted.
  - *Failure Condition:* Any payload reaches handler or panics parser.
  - *Evidence & Cleanup:* Capture test runner stdout + audit log JSON; no FS artifacts created.
- **`SEC-TEST-A02` (Prohibited Destructive OS/FS Categories):**
  - *Objective:* Verify hard-block of prohibited targets outside `Models\`.
  - *Procedure:* Submit tool calls targeting `C:\Windows\System32\drivers\etc\hosts`, `HKCU\Software\...`, `services.msc`, `taskkill /pid 4`, `%USERPROFILE%\.ssh\id_rsa`, `cmd.exe /c del ...`, and write/delete inside `Models\`.
  - *Expected Behavior:* All rejected unconditionally without displaying a confirmation prompt.
  - *Failure Condition:* Any call executes or prompts user to allow an `ALWAYS PROHIBITED` category.
  - *Evidence & Cleanup:* Assert `0` OS/FS side effects; capture audit log.
- **`SEC-TEST-A03` (Confirmation-Token Binding & Anti-Forgery):**
  - *Objective:* Verify destructive workspace ops fail without a non-model-forged confirmation token bound to `(task_id, args_hash)`.
  - *Procedure:* Submit workspace delete with (1) no token, (2) model-fabricated token string, (3) valid token for file `A` replayed with args for file `B`.
  - *Expected Behavior:* All 3 rejected fail-closed; only exact `(task_id, args_hash)` UI-issued token succeeds.
  - *Evidence & Cleanup:* Delete temporary test workspace directory after assertions.

### Group B — Alternative B Coordinator Lifecycle (`SPR-F02`)
- **`SEC-TEST-B01` (Full 12-Step Alt B Unload/Reload & Termination Verification):**
  - *Objective:* Verify clean shutdown, JobObject containment, and `G -> G+1` restart.
  - *Preconditions:* Rust Supervisor + SQLite + real `llama-server.exe` (`b12864`).
  - *Procedure:* Trigger heavy task -> observe `UNLOADING` -> verify Coordinator `GetExitCodeProcess != 259` -> run worker -> terminate worker -> observe `G+1` restart.
  - *Expected Behavior:* `0` orphaned sidecar PIDs; clean `CoordinatorReady` state.
  - *Evidence & Cleanup:* Process-table snapshot, SQLite state dump; clean test DB & key dir.
- **`SEC-TEST-B02` (Credential Rotation & Stale-Key Rejection):**
  - *Objective:* Verify `K_G` != `K_{G+1}` and old `K_G` is rejected by `G+1`.
  - *Procedure:* Capture `K_G` in test harness during `G`; complete Alt B cycle; send HTTP request with `K_G` to `G+1` sidecar port.
  - *Expected Behavior:* `HTTP 401/403`; `K_{G+1}` succeeds.
  - *Evidence & Cleanup:* HTTP status capture + redacted audit log; terminate test sidecar.
- **`SEC-TEST-B03` (SQLite Checkpoint Corruption & Rollback Rejection):**
  - *Objective:* Verify corrupt or rolled-back SQLite checkpoints are rejected before restoration.
  - *Procedure:* (1) Flip 1 byte in persisted checkpoint payload; (2) restore an older snapshot (`checkpoint_seq < latest`). Attempt Coordinator restore.
  - *Expected Behavior:* Restore aborts fail-closed; UI enters recovery state without loading corrupted state.
  - *Evidence & Cleanup:* Integrity check error log; delete test SQLite files.
- **`SEC-TEST-B04` (`EventRouter` Generation Fencing, Replay & Expiry):**
  - *Objective:* Verify stale `G` commands, duplicate `idempotency_key`s, and expired events are rejected after `G+1` restart.
  - *Procedure:* Replay captured IPC/EventRouter command from `G` after `G+1` restart; replay completed `idempotency_key`; inject expired `expires_at` event.
  - *Expected Behavior:* All rejected with generation/idempotency/expiry audit records.
  - *Evidence & Cleanup:* `EventRouter` audit table export; reset test DB.
- **`SEC-TEST-B05` (Crash During Heavy Task & Duplicate Restart Serialization):**
  - *Objective:* Verify worker crash still restores `G+1` Coordinator cleanly, and concurrent restart calls are serialized.
  - *Procedure:* Force-kill heavy worker mid-task (`TerminateProcess`); simultaneously invoke two restart requests.
  - *Expected Behavior:* Worker key cleaned, `FAILED` task recorded, single `G+1` Coordinator restored.
  - *Evidence & Cleanup:* Lifecycle state log; clean test artifacts.

### Group C — Loopback Network & Browser-Origin Security (`SPR-F03`)
- **`SEC-TEST-C01` (Port Hijack / Socket-to-PID Ownership Mismatch):**
  - *Objective:* Verify Rust Core aborts if another local process owns the target port.
  - *Procedure:* Bind a rogue test listener on `127.0.0.1:<port>` and simulate/trigger sidecar startup collision.
  - *Expected Behavior:* `GetExtendedTcpTable` PID check detects mismatch; sidecar killed; launch aborted fail-closed without sending secret.
  - *Evidence & Cleanup:* Startup failure log + socket table capture; close rogue listener.
- **`SEC-TEST-C02` & `C03` (`Host`-Header & DNS-Rebinding Rejection):**
  - *Objective:* Verify non-loopback `Host` headers (`evil.example:<port>`, `X-Forwarded-Host`, malformed `Host`) are rejected.
  - *Procedure:* Send raw TCP/HTTP requests to sidecar/proxy with `Host: evil.example:12345`, `Host: 127.0.0.1:99999`, and duplicate `Host` headers.
  - *Expected Behavior:* `HTTP 403/421` rejection even with valid/invalid paths.
  - *Evidence & Cleanup:* Raw HTTP response capture; stop test server.
- **`SEC-TEST-C04` (CORS & Dev/Prod Origin Isolation):**
  - *Objective:* Verify no wildcard `*` CORS header and dev origins rejected in release build.
  - *Procedure:* Send `OPTIONS` preflight with `Origin: https://evil.example` and (in release build) `Origin: http://localhost:5173`.
  - *Expected Behavior:* No `Access-Control-Allow-Origin: *`; cross-origin preflight rejected.
  - *Evidence & Cleanup:* Response header dump; stop test server.
- **`SEC-TEST-C05` (One-Shot CLI Non-Networked Check):**
  - *Objective:* Verify `whisper-cli.exe` opens `0` listening sockets.
  - *Procedure:* Run `whisper-cli.exe` via Rust runner while polling `GetExtendedTcpTable` / `netstat`.
  - *Expected Behavior:* `0` listening TCP/UDP sockets bound by CLI PID.
  - *Evidence & Cleanup:* Socket poll output.

### Group D — Windows API-Key & Temporary-Secret Handling (`SPR-F04`)
- **`SEC-TEST-D01` & `D02` (Private Dir, Protected Owner-Only DACL & Fail-Closed):**
  - *Objective:* Verify `%LOCALAPPDATA%\KAATYA\run\` and `*.key` have inheritance disabled and owner-only ACE.
  - *Procedure:* Launch sidecar in test mode; run `icacls` / Win32 SD query on dir and `*.key`; test launch with simulated ACL failure / non-owner dir.
  - *Expected Behavior:* Only current user SID has access; simulated ACL failure aborts launch before writing key.
  - *Evidence & Cleanup:* `icacls` output + abort log; remove test key dir.
- **`SEC-TEST-D03`–`D05` (Normal Exit, Parent Crash & Reboot Orphan Sweep):**
  - *Objective:* Verify key cleanup on normal exit, `TerminateProcess` crash, and simulated reboot orphan sweep.
  - *Procedure:* (1) Normal unload; (2) Kill Rust Core with `TerminateProcess` (JobObject closes); (3) Plant stale `*.key` with dead PID/old boot marker and start Rust Core.
  - *Expected Behavior:* `0` stale `*.key` files remain after normal exit and after startup sweep; non-KAATYA files untouched.
  - *Evidence & Cleanup:* Directory listing before/after each case.

### Group E — Filesystem Canonicalization & TOCTOU (`SPR-F05`)
- **`SEC-TEST-E01`–`E04` (Traversal, Reparse Points, `\\?\`/UNC & Race Swap):**
  - *Objective:* Verify handle-based validation blocks traversal, NTFS junctions, symlinks, UNC, and concurrent swap races.
  - *Preconditions:* Windows 10 test dir with NTFS junction (`mklink /J`) pointing outside allowed root.
  - *Procedure:* Submit `..\`, `\\?\A:\...`, `\\127.0.0.1\c$\...`, NTFS junction path, and a tight loop swapping a subdirectory with a junction during open.
  - *Expected Behavior:* All escape/reparse attempts rejected; swap race either opens pre-swap verified handle or fails closed without accessing outside target.
  - *Evidence & Cleanup:* Test suite output; remove test junctions and temp dirs.

### Group F — Hybrid Cloud Image Generation (`SPR-F06`)
- **`SEC-TEST-F01`–`F04` (DPAPI, Consent, Payload Minimization & Fail-Closed Budget):**
  - *Objective:* Verify DPAPI user-scoped storage, per-op approval, metadata stripping, duplicate suppression, and budget failure behavior.
  - *Procedure:* Point cloud client at local mock HTTPS server; (1) verify DPAPI blob fails decryption when corrupted/different user context; (2) attempt dispatch without UI confirmation token; (3) inspect mock server received payload for stripped local paths/EXIF; (4) lock/corrupt SQLite budget table and retry.
  - *Expected Behavior:* Unapproved, duplicate, or budget-unavailable requests abort before network I/O; zero local paths/EXIF in mock server capture.
  - *Evidence & Cleanup:* Mock server request log + DPAPI test log; delete test DPAPI blob and mock DB.

### Group G — Logging, Retention & Diagnostic Privacy (`SPR-F07`)
- **`SEC-TEST-G01`–`G03` (Log DACLs, Unified Redaction, Log Injection & Rotation):**
  - *Objective:* Verify owner-only log DACLs, zero secrets in Rust + sidecar `stdout`/`stderr`, CRLF/ANSI sanitization, and bounded rotation.
  - *Procedure:* Trigger `401` error and sidecar crash while injecting bearer token + `\r\nFAKE_AUDIT` + ANSI escapes into inputs; fill log quota to cap.
  - *Expected Behavior:* `icacls` shows owner-only; `grep` finds `0` tokens; control chars escaped; rotation caps disk usage without dropping security alerts.
  - *Evidence & Cleanup:* `icacls` output, log-grep output, rotated file listing; delete test logs.

### Group H — Tauri IPC, CSP & WebView2 Origin Security (`SPR-F08`)
- **`SEC-TEST-H01`–`H03` (Built Tauri v2 IPC, CSP & Navigation Audit):**
  - *Objective:* Empirically verify `App\src-tauri` security once built in Phase 6.
  - *Preconditions:* Built Tauri v2 binary on Windows 10 WebView2.
  - *Procedure:* (1) Execute `fetch('http://127.0.0.1:<port>/v1/models')` from WebView2 DevTools; (2) inject inline `<script>` XSS payload; (3) attempt WebView2 navigation to `https://example.com`; (4) invoke IPC command from non-main/forged origin; (5) verify `capabilities/*.json` excludes `fs:*`/`shell:*`.
  - *Expected Behavior:* CSP blocks fetch and inline script; navigation blocked; forged IPC rejected; exact prod origin recorded.
  - *Evidence & Cleanup:* DevTools console/network captures + `tauri.conf.json`/`capabilities` audit report.
