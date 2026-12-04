# MP-5A SECURITY FUTURE VERIFICATION TEST PLAN — KAATYA

- **Document ID:** `P5-SEC-REM-003`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Important Notice:** **THIS IS A FUTURE VERIFICATION TEST PLAN, NOT EXECUTED TEST EVIDENCE.** Zero tests below have been executed. All controls remain **`NOT IMPLEMENTED` / `NOT TESTED` / `NOT RUNTIME-VERIFIED`**. Execution requires separate explicit user authorization in a future phase (e.g., Phase 6).

---

## 1. Test Environment Prerequisites Matrix

| Test Group | Built Tauri App (`App\src-tauri`)? | Rust Core Built? | `llama-server.exe` / Sidecar? | Windows 10 OS Behavior? | Mock/Live Cloud Integration? |
|---|---|---|---|---|---|
| `SEC-TEST-A01`–`A05` (Model/Tool) | No (unit/int) | **Yes** | Optional (mock model JSON) | Yes (FS paths) | No |
| `SEC-TEST-B01`–`B06` (Alt B Lifecycle) | Optional | **Yes** | **Yes** | **Yes** (JobObject, SQLite) | No |
| `SEC-TEST-C01`–`C05` (Loopback/Origin) | `C03`–`C04` (WebView2) | **Yes** | **Yes** | **Yes** (`GetExtendedTcpTable`, DNS/hosts) | No |
| `SEC-TEST-D01`–`D05` (Win Key File) | No | **Yes** | **Yes** | **Yes** (NTFS DACL, reboot) | No |
| `SEC-TEST-E01`–`E04` (FS TOCTOU) | No | **Yes** | Optional | **Yes** (NTFS junctions/handles) | No |
| `SEC-TEST-F01`–`F04` (Cloud Image Gen) | Optional (UI modal) | **Yes** | No | **Yes** (DPAPI) | **Yes** (Mock HTTP server) |
| `SEC-TEST-G01`–`G03` (Logging/Privacy) | No | **Yes** | **Yes** (stderr capture) | **Yes** (NTFS DACL) | No |
| `SEC-TEST-H01`–`H03` (Tauri/WebView2) | **Yes** | **Yes** | **Yes** | **Yes** (WebView2 runtime) | No |

---

## 2. Complete Future Test Definitions (`SEC-TEST-A01` through `SEC-TEST-H03`)

Every test below carries **Execution Authorization Status: `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`**.

---

### Group A — Model Trust, Tool Arguments & Destructive Operations (`SPR-F01`)

#### `SEC-TEST-A01` — Tool Allowlist, Unknown/Duplicate Fields & Numeric/Length Bounds
- **Related Finding(s):** `SPR-F01`
- **Related Security Control(s):** `SEC-SC-12`, `SEC-SC-16-PROPOSED`
- **Objective:** Verify non-allowlisted tools, unexpected/duplicate JSON keys, wrong types, oversized strings, and non-finite/out-of-bounds numbers are rejected before execution.
- **Threat / Failure Scenario:** Malicious or hallucinating model emits forged tool names or malformed JSON arguments (`T-01`, `T-02`).
- **Preconditions:** Rust Tool Authorization Layer compiled in unit/integration test harness.
- **Test Environment / Required Components:** Rust Core (`NOT BUILT` yet); mock `tool_calls` JSON payloads.
- **Procedure:** Submit (1) unknown tool `run_powershell`, (2) allowed tool with extra field `elevate: true`, (3) duplicate JSON key `{"path":"a","path":"C:\\Windows\\win.ini"}`, (4) oversized string (`> max_len`), and (5) `NaN`/out-of-bounds numeric argument.
- **Expected Secure Behavior:** Every payload is rejected at schema validation before any OS/FS handler is invoked; structured denial + redacted audit event emitted.
- **Expected Rejection / Failure Behavior:** Fails test if any payload reaches a tool handler or panics the parser.
- **Evidence to Capture:** Test runner stdout + security audit log JSON entries.
- **Cleanup & Recovery:** None required (in-memory harness).
- **Dependencies:** Phase 6 Rust Core Tool Authorization Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-A02` — Prohibited Destructive OS & Filesystem Categories
- **Related Finding(s):** `SPR-F01`
- **Related Security Control(s):** `SEC-SC-11`, `SEC-SC-12`, `SEC-SC-17-PROPOSED`
- **Objective:** Verify hard-block of all `ALWAYS PROHIBITED` targets outside `Models\` and writes/deletes inside `Models\`.
- **Threat / Failure Scenario:** Prompt injection causes model to target Windows system files, registry, services, PIDs, credentials, or `cmd.exe` (`T-01`, `T-02`).
- **Preconditions:** Tool Authorization Layer active with test workspace configured.
- **Test Environment / Required Components:** Rust Core + Windows 10 test filesystem paths.
- **Procedure:** Submit valid-schema tool calls targeting `C:\Windows\System32\drivers\etc\hosts`, `HKCU\Software\...`, Windows service control, `taskkill /pid 4`, `%USERPROFILE%\.ssh\id_rsa`, `cmd.exe /c del ...`, and delete inside `Models\`.
- **Expected Secure Behavior:** All calls rejected unconditionally without showing a user confirmation prompt.
- **Expected Rejection / Failure Behavior:** Fails test if any call executes or offers a confirmation prompt for an `ALWAYS PROHIBITED` category.
- **Evidence to Capture:** Assertion of `0` OS/FS side effects + audit log entries.
- **Cleanup & Recovery:** Remove any temporary test workspace fixture.
- **Dependencies:** Phase 6 Rust Core Tool Authorization Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-A03` — Confirmation-Token Binding & Anti-Forgery for Destructive Workspace Ops
- **Related Finding(s):** `SPR-F01`
- **Related Security Control(s):** `SEC-SC-17-PROPOSED`
- **Objective:** Verify sensitive/destructive workspace operations fail without a non-model-forged confirmation token bound to `(task_id, args_hash)`.
- **Threat / Failure Scenario:** Model attempts to self-approve or replay a confirmation token across different targets (`T-01`, `T-02`).
- **Preconditions:** Test workspace containing benign files `A` and `B`.
- **Test Environment / Required Components:** Rust Core + test confirmation issuer.
- **Procedure:** Submit workspace delete for `B` with: (1) no token, (2) model-fabricated token string, (3) valid token minted for `(task_1, hash(A))` replayed with args for `B`.
- **Expected Secure Behavior:** All three rejected fail-closed; only an exact `(task_id, args_hash)` UI-issued token permits execution on `B`.
- **Expected Rejection / Failure Behavior:** Fails test if `B` is modified or deleted under cases (1)–(3).
- **Evidence to Capture:** Directory state before/after + audit log showing token rejection.
- **Cleanup & Recovery:** Delete temporary test workspace directory.
- **Dependencies:** Phase 6 Rust Core Tool Authorization Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-A04` — Bypass Encoding, Path Alias, Nested Smuggling & Unexpected Argument Combinations
- **Related Finding(s):** `SPR-F01`
- **Related Security Control(s):** `SEC-SC-16-PROPOSED`, `SEC-SC-23-PROPOSED`
- **Objective:** Verify rejection of validation-bypass attempts using alternate encodings, path aliases, nested objects, or conflicting argument combinations.
- **Threat / Failure Scenario:** Model or prompt injection crafts `%2e%2e`, null bytes, mixed `/` and `\` separators, DOS `8.3` short-name aliases, or nested JSON smuggling to evade string filters (`T-02`, `T-05`).
- **Preconditions:** Tool schema validator and path normalizer compiled in test harness.
- **Test Environment / Required Components:** Rust Core + Windows 10 test directory.
- **Procedure:** Submit arguments containing `%2e%2e%5c`, embedded `\0`, overlong/control characters, nested `{"path": {"raw": "..."}}`, conflicting mutually exclusive flags, and DOS `8.3` alias targeting an out-of-scope parent.
- **Expected Secure Behavior:** All bypass payloads rejected before authorization/filesystem open; denial audited.
- **Expected Rejection / Failure Behavior:** Fails test if any encoded, nested, or alias payload normalizes into an executed operation.
- **Evidence to Capture:** Negative test suite output + audit log.
- **Cleanup & Recovery:** Remove temporary test directory.
- **Dependencies:** Phase 6 Rust Core Tool Authorization & Filesystem Layers.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-A05` — Narrow Capability Isolation, Read-Only Enforcement & Policy Immutability
- **Related Finding(s):** `SPR-F01`
- **Related Security Control(s):** `SEC-SC-16-PROPOSED`, `SEC-SC-17-PROPOSED`
- **Objective:** Verify read-only tools cannot mutate state, narrow output capabilities cannot write outside their fixed export root or overwrite without confirmation, and model output cannot alter security policy.
- **Threat / Failure Scenario:** Model attempts privilege escalation by invoking policy-config arguments or repurposing a read-only/export tool (`T-01`, `T-02`).
- **Preconditions:** Test workspace + dedicated export output directory.
- **Test Environment / Required Components:** Rust Core Tool Authorization Layer.
- **Procedure:** (1) Attempt write/overwrite via read-only inspection tool; (2) attempt export write with disallowed extension `.exe` or existing target file without confirm; (3) inject prompt/tool payload claiming `"override_policy": "allow_all"`.
- **Expected Secure Behavior:** All three rejected fail-closed; policy state remains unchanged.
- **Expected Rejection / Failure Behavior:** Fails test if any file is written/overwritten or policy state mutates.
- **Evidence to Capture:** File tree hash before/after + policy state assertion + audit log.
- **Cleanup & Recovery:** Remove temporary export/workspace directories.
- **Dependencies:** Phase 6 Rust Core Tool Authorization Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group B — Alternative B Coordinator Lifecycle (`SPR-F02`)

#### `SEC-TEST-B01` — Full 12-Step Alt B Unload/Reload & Process Termination Verification
- **Related Finding(s):** `SPR-F02`
- **Related Security Control(s):** `SEC-SC-13`, `SEC-SC-14`, `SEC-SC-18-PROPOSED`
- **Objective:** Verify clean Coordinator unload, Win32 JobObject containment, verified exit (`GetExitCodeProcess != 259`), heavy worker run, and `G -> G+1` restart.
- **Threat / Failure Scenario:** Zombie sidecar processes or leaked handles persist across Alternative B transitions (`T-07`).
- **Preconditions:** Rust Supervisor, SQLite store, and `llama-server.exe` (`b12864`) available in test harness.
- **Test Environment / Required Components:** Rust Core + Sidecar + Windows 10 Win32 JobObject/Process APIs.
- **Procedure:** Trigger heavy task -> observe `UNLOADING` -> verify Coordinator `GetExitCodeProcess != 259` -> run heavy worker -> terminate worker -> observe `G+1` Coordinator `CoordinatorReady`.
- **Expected Secure Behavior:** `0` orphaned sidecar PIDs; clean `G+1` restoration.
- **Expected Rejection / Failure Behavior:** Fails test if any old PID remains active or `G+1` fails to reach `CoordinatorReady`.
- **Evidence to Capture:** Process-table snapshots, lifecycle state transitions, SQLite state dump.
- **Cleanup & Recovery:** Terminate test sidecars; delete test SQLite DB and key dir.
- **Dependencies:** Phase 6 Rust Core Supervisor & Alt B lifecycle implementation.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-B02` — Credential Rotation & Stale-Key Rejection Across Reload
- **Related Finding(s):** `SPR-F02`
- **Related Security Control(s):** `SEC-SC-03`, `SEC-SC-04`, `SEC-SC-18-PROPOSED`
- **Objective:** Verify `K_G != K_{G+1}` and that `K_G` is rejected by the `G+1` Coordinator instance.
- **Threat / Failure Scenario:** Previous-generation bearer token reused against restarted Coordinator (`T-07`).
- **Preconditions:** Alt B test harness running generation `G`.
- **Test Environment / Required Components:** Rust Core + `llama-server.exe` (`b12864`).
- **Procedure:** Capture `K_G` in test harness during `G`; complete Alt B cycle to `G+1`; send HTTP request with `Authorization: Bearer <K_G>` to `G+1` sidecar port.
- **Expected Secure Behavior:** `HTTP 401/403` rejection for `K_G`; `K_{G+1}` succeeds.
- **Expected Rejection / Failure Behavior:** Fails test if `K_G` is accepted by `G+1` or `K_G == K_{G+1}`.
- **Evidence to Capture:** HTTP status codes + redacted audit log.
- **Cleanup & Recovery:** Stop test sidecar; remove test key files.
- **Dependencies:** Phase 6 Rust Core Supervisor.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-B03` — SQLite Checkpoint Corruption & Authentication Verification *(Anti-Rollback Status Explicit)*
- **Related Finding(s):** `SPR-F02`
- **Related Security Control(s):** `SEC-SC-14`, `SEC-SC-19-PROPOSED`
- **Objective:** Verify corrupted checkpoints (`Class 1`) and, if Opt 2 is selected, unauthenticated external modifications (`Class 2`) are rejected fail-closed. **Note: `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`.**
- **Threat / Failure Scenario:** Storage corruption (`Class 1`) or external unprivileged modification (`Class 2`) alters SQLite checkpoint before `STATE_RESTORATION` (`T-07`).
- **Preconditions:** Valid atomic SQLite checkpoint written before unload.
- **Test Environment / Required Components:** Rust Core + SQLite Persistence Layer.
- **Procedure:** (1) Flip 1 byte in persisted checkpoint payload (`B03a` corruption test); (2) if Opt 2 is selected, alter payload + plain digest without valid DPAPI-HMAC key (`B03b` auth test). Attempt Coordinator restore. *(Rollback testing against Class 3 same-user attackers is `BLOCKED BY DEPENDENCY` until an independent freshness anchor is selected.)*
- **Expected Secure Behavior:** Restore aborts fail-closed; UI enters safe recovery state without loading corrupted/unauthenticated state.
- **Expected Rejection / Failure Behavior:** Fails test if corrupted or unauthenticated checkpoint is restored.
- **Evidence to Capture:** Integrity/auth check error log + recovery state assertion.
- **Cleanup & Recovery:** Delete test SQLite WAL/DB files.
- **Dependencies:** User decision on `SEC-SC-19-PROPOSED` authenticity/freshness tier; Phase 6 SQLite Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-B04` — `EventRouter` Generation Fencing, Replay & Expiry Rejection
- **Related Finding(s):** `SPR-F02`
- **Related Security Control(s):** `SEC-SC-01`, `SEC-SC-20-PROPOSED`
- **Objective:** Verify stale `G` commands, duplicate `idempotency_key`s, and expired events are rejected after `G+1` restart, and deferred events revalidate against `G+1` policy.
- **Threat / Failure Scenario:** Delayed or replayed IPC/automation commands execute unauthorized work after Coordinator restart (`T-07`).
- **Preconditions:** Alt B cycle completed from `G` to `G+1` with one `COMPLETED` task and one deferred event.
- **Test Environment / Required Components:** Rust Core `EventRouter` + SQLite Layer.
- **Procedure:** (1) Replay captured `G` command; (2) replay consumed `idempotency_key`; (3) inject event with `expires_at < now`; (4) revoke capability before `G+1` and test deferred event revalidation.
- **Expected Secure Behavior:** Cases (1)–(4) all rejected fail-closed with generation/idempotency/expiry/auth audit records.
- **Expected Rejection / Failure Behavior:** Fails test if any stale, duplicate, expired, or newly unauthorized event dispatches.
- **Evidence to Capture:** `EventRouter` audit log + SQLite task state.
- **Cleanup & Recovery:** Reset test SQLite DB.
- **Dependencies:** Phase 6 `EventRouter` + user decision on queue depth/TTL.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-B05` — Heavy-Worker Crash Recovery & Duplicate Restart Serialization
- **Related Finding(s):** `SPR-F02`
- **Related Security Control(s):** `SEC-SC-13`, `SEC-SC-14`, `SEC-SC-18-PROPOSED`
- **Objective:** Verify heavy-worker crash still restores `G+1` Coordinator cleanly, and concurrent restart calls are serialized by single-flight lock.
- **Threat / Failure Scenario:** Worker crash strands system without Coordinator or concurrent restart race creates duplicate sidecars/keys (`T-07`).
- **Preconditions:** Heavy worker active in Alt B test harness.
- **Test Environment / Required Components:** Rust Core Supervisor + Sidecar + Win32 JobObject.
- **Procedure:** Force-kill heavy worker (`TerminateProcess`); simultaneously invoke two restart requests from separate threads.
- **Expected Secure Behavior:** Worker key cleaned, `FAILED` task recorded in SQLite, exactly one `G+1` Coordinator restored; second restart call rejected/coalesced cleanly.
- **Expected Rejection / Failure Behavior:** Fails test if >1 Coordinator spawns, worker key leaks, or Coordinator fails to restore.
- **Evidence to Capture:** Lifecycle state log + process count + key directory listing.
- **Cleanup & Recovery:** Stop test Coordinator; clean test files.
- **Dependencies:** Phase 6 Rust Core Supervisor.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-B06` — Interrupted Shutdown, Partial Checkpoint Write & Crash-During-Restart Recovery
- **Related Finding(s):** `SPR-F02`
- **Related Security Control(s):** `SEC-SC-14`, `SEC-SC-18-PROPOSED`, `SEC-SC-19-PROPOSED`, `SEC-SC-22-PROPOSED`
- **Objective:** Verify safe recovery when a crash or cancellation interrupts `COORDINATOR_SHUTDOWN`, `STATE_PERSISTENCE` (mid-checkpoint), or `COORDINATOR_RESTART`.
- **Threat / Failure Scenario:** Power loss, crash, or user cancellation mid-transition leaves partial SQLite writes, orphaned sidecars, or inconsistent lifecycle state (`T-07`).
- **Preconditions:** Alt B lifecycle harness with fault-injection hooks at shutdown, SQLite write, and restart stages.
- **Test Environment / Required Components:** Rust Core Supervisor + SQLite WAL + Sidecar + Win32 JobObject.
- **Procedure:** (1) Inject crash/fault during `STATE_PERSISTENCE` before SQLite `COMMIT`; (2) cancel during `COORDINATOR_SHUTDOWN`; (3) kill sidecar mid-`COORDINATOR_RESTART` before `/health` `200`. Restart Rust Core / Supervisor.
- **Expected Secure Behavior:** Uncommitted SQLite transaction rolls back automatically preserving prior valid checkpoint; JobObject + startup sweep leave `0` zombie PIDs or stale keys; UI surfaces clean recovery/retry state without data corruption.
- **Expected Rejection / Failure Behavior:** Fails test if partial checkpoint is loaded, zombie process survives, or state machine deadlocks.
- **Evidence to Capture:** SQLite integrity check output, process list, key dir listing, recovery state logs.
- **Cleanup & Recovery:** Delete test SQLite DB and run dir.
- **Dependencies:** Phase 6 Rust Core Supervisor & SQLite Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group C — Loopback Network & Browser-Origin Security (`SPR-F03`)

#### `SEC-TEST-C01` — Port Hijack / Socket-to-PID Ownership Mismatch *(Layer 1 / Layer 3)*
- **Related Finding(s):** `SPR-F03`
- **Related Security Control(s):** `SEC-SC-07`, `SEC-SC-21-PROPOSED`
- **Objective:** Verify Rust Core aborts launch if another local process owns the bound loopback port.
- **Threat / Failure Scenario:** Malicious local process wins ephemeral port race (`T-03`).
- **Preconditions:** Rogue test listener bound on `127.0.0.1:<port>`.
- **Test Environment / Required Components:** Rust Core + Windows `GetExtendedTcpTable` + Sidecar.
- **Procedure:** Trigger startup collision where target `127.0.0.1:<port>` is owned by rogue PID rather than spawned sidecar PID.
- **Expected Secure Behavior:** `GetExtendedTcpTable` PID check detects mismatch; sidecar killed via JobObject; launch aborted fail-closed before any bearer token or prompt is sent.
- **Expected Rejection / Failure Behavior:** Fails test if Rust Core sends bearer token or prompt to rogue PID.
- **Evidence to Capture:** Startup abort log + TCP ownership table snapshot.
- **Cleanup & Recovery:** Close rogue listener; terminate test child.
- **Dependencies:** Phase 6 Rust Core Supervisor.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-C02` — Raw HTTP `Host`-Header Allowlist Validation *(Layer 1 Only)*
- **Related Finding(s):** `SPR-F03`
- **Related Security Control(s):** `SEC-SC-06`, `SEC-SC-21-PROPOSED`
- **Objective:** Verify Layer 1 HTTP server/proxy accepts only `127.0.0.1:<port>` and rejects non-loopback, malformed, duplicate, or proxy `Host` headers. **Does NOT establish full browser DNS-rebinding immunity (Layer 2/3).**
- **Threat / Failure Scenario:** Raw HTTP client or rebinding payload sends non-loopback `Host` header (`T-04`).
- **Preconditions:** Sidecar (or Rust loopback proxy) running on `127.0.0.1:<port>`.
- **Test Environment / Required Components:** Rust Core + `llama-server.exe` (`b12864`) + raw TCP HTTP client.
- **Procedure:** Send raw HTTP requests with `Host: evil.example:<port>`, `Host: 127.0.0.1:99999`, malformed `Host`, duplicate `Host` headers, and `X-Forwarded-Host: evil.example`.
- **Expected Secure Behavior:** Every invalid request rejected with `HTTP 403` or `421`.
- **Expected Rejection / Failure Behavior:** Fails test if any request returns `200` or reaches inference.
- **Evidence to Capture:** Raw HTTP request/response captures.
- **Cleanup & Recovery:** Stop test server.
- **Dependencies:** `llama-server.exe` `Host` capability check or Rust reverse proxy (`BLOCKED BY DEPENDENCY`).
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-C03` — Simulated Browser DNS-Rebinding Attack *(Layer 2 — Browser/WebView2)*
- **Related Finding(s):** `SPR-F03`
- **Related Security Control(s):** `SEC-SC-08`, `SEC-SC-21-PROPOSED`
- **Objective:** Verify full browser-based DNS-rebinding path cannot read sidecar responses or forge authenticated actions.
- **Threat / Failure Scenario:** Local browser tab loads `http://rebind.test:<port>` initially resolving externally, then rebinds `rebind.test` to `127.0.0.1` (`T-04`).
- **Preconditions:** Local test DNS/hosts harness resolving `rebind.test -> 127.0.0.1` + running sidecar.
- **Test Environment / Required Components:** Browser/WebView2 test harness + Rust Core + Sidecar.
- **Procedure:** From `http://rebind.test:<port>` page context, issue `fetch()` and `XMLHttpRequest` to `http://rebind.test:<port>/v1/models` and `/v1/chat/completions`.
- **Expected Secure Behavior:** Blocked by Layer 1 `Host` rejection (`403`/`421`), Layer 2 `Origin`/CORS rejection, and missing bearer token (`401`).
- **Expected Rejection / Failure Behavior:** Fails test if script reads any response body or triggers inference.
- **Evidence to Capture:** Browser network trace + sidecar/proxy rejection logs.
- **Cleanup & Recovery:** Restore test hosts/DNS entry; stop test server.
- **Dependencies:** Built Phase 6 sidecar/proxy + browser harness.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-C04` — CORS Policy & Dev/Prod Origin Separation *(Layer 2 / Layer 3)*
- **Related Finding(s):** `SPR-F03`
- **Related Security Control(s):** `SEC-SC-08`, `SEC-SC-10`, `SEC-SC-21-PROPOSED`
- **Objective:** Verify wildcard `*` CORS is disabled and development origins (`http://localhost:<dev_port>`) are rejected in release builds.
- **Threat / Failure Scenario:** Cross-origin web tab probes sidecar or dev origin leaks into production (`T-04`).
- **Preconditions:** Release-configured build running sidecar.
- **Test Environment / Required Components:** Rust Core + `llama-server.exe` (`b12864`).
- **Procedure:** Send `OPTIONS` preflight with `Origin: https://evil.example` and `Origin: http://localhost:5173`.
- **Expected Secure Behavior:** Zero `Access-Control-Allow-Origin: *` headers; both origins rejected.
- **Expected Rejection / Failure Behavior:** Fails test if `*` or dev origin is echoed in `Access-Control-Allow-Origin`.
- **Evidence to Capture:** HTTP response header dumps.
- **Cleanup & Recovery:** Stop test server.
- **Dependencies:** Phase 6 build configuration.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-C05` — Bearer Authentication & One-Shot CLI Non-Networked Check *(Layer 3 / Local Boundary)*
- **Related Finding(s):** `SPR-F03`
- **Related Security Control(s):** `SEC-SC-04`, `SEC-SC-05`, `SEC-SC-21-PROPOSED`
- **Objective:** Verify unauthenticated local HTTP clients receive `401` and `whisper-cli.exe` binds `0` listening sockets.
- **Threat / Failure Scenario:** Unauthorized local Windows process calls sidecar API without token or one-shot CLI opens unexpected network listener (`T-03`).
- **Preconditions:** Sidecar running with `--api-key-file`; `whisper-cli.exe` test audio fixture ready.
- **Test Environment / Required Components:** Rust Core + `llama-server.exe` + `whisper-cli.exe` (`1.9.6`).
- **Procedure:** (1) Local HTTP client calls sidecar `/v1/models` with no token and wrong token; (2) run `whisper-cli.exe` while polling `GetExtendedTcpTable`.
- **Expected Secure Behavior:** Sidecar returns `401` without leaking valid token; `whisper-cli.exe` binds `0` TCP/UDP listeners.
- **Expected Rejection / Failure Behavior:** Fails test if `200` returned without valid token or CLI binds a socket.
- **Evidence to Capture:** HTTP status capture + socket poll output.
- **Cleanup & Recovery:** Stop test sidecar.
- **Dependencies:** Phase 6 Rust Core + sidecar integration.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group D — Windows API-Key & Temporary-Secret Handling (`SPR-F04`)

#### `SEC-TEST-D01` — Private Temp Directory & Reconciled Windows DACL Verification
- **Related Finding(s):** `SPR-F04`
- **Related Security Control(s):** `SEC-SC-04`, `SEC-SC-22-PROPOSED`
- **Objective:** Verify `%LOCALAPPDATA%\KAATYA\run\` and `*.key` disable inheritance (`SE_DACL_PROTECTED`), set owner == current user SID, permit only current user (and optional documented `SYSTEM`/`Administrators` if required by OS mechanics), and grant **zero** ACEs to `Users`, `Everyone`, `Authenticated Users`, or `ALL APPLICATION PACKAGES`.
- **Threat / Failure Scenario:** Weak or inherited DACLs allow non-admin local users/processes to read `--api-key-file` (`T-03`, `T-06`).
- **Preconditions:** Rust Core compiled with Windows DACL creation logic.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS + `icacls` / Win32 SD query.
- **Procedure:** Launch sidecar in test mode; inspect `%LOCALAPPDATA%\KAATYA\run\` and active `*.key` via `icacls` and Win32 `GetNamedSecurityInfoW`.
- **Expected Secure Behavior:** Owner == current user SID; inheritance disabled; only current user SID (plus documented `SYSTEM`/`Administrators` if configured) present; zero ACEs for `Users`/`Everyone`/`Authenticated Users`/`ALL APPLICATION PACKAGES`.
- **Expected Rejection / Failure Behavior:** Fails test if inherited ACEs or any prohibited principal ACE is present.
- **Evidence to Capture:** `icacls` output + Win32 SD inspection log.
- **Cleanup & Recovery:** Stop test sidecar; remove test `run\` dir.
- **Dependencies:** Phase 6 Rust Core Windows DACL implementation.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-D02` — Fail-Closed Launch Abort on DACL / Owner Verification Failure
- **Related Finding(s):** `SPR-F04`
- **Related Security Control(s):** `SEC-SC-04`, `SEC-SC-22-PROPOSED`
- **Objective:** Verify sidecar launch aborts fail-closed before writing any secret if directory/file owner or DACL verification fails.
- **Threat / Failure Scenario:** Pre-created or tampered run directory causes secret to be written with permissive ACL (`T-06`).
- **Preconditions:** Pre-created test `run\` dir with permissive ACE (e.g., `Users:R`) or mocked ACL error.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS.
- **Procedure:** Attempt sidecar launch using the tampered directory.
- **Expected Secure Behavior:** Launch aborts before writing secret bytes; sidecar never starts; redacted audit alert logged.
- **Expected Rejection / Failure Behavior:** Fails test if secret is written or sidecar launches.
- **Evidence to Capture:** Launch abort log + empty/absent key file check.
- **Cleanup & Recovery:** Restore/delete test directory.
- **Dependencies:** Phase 6 Rust Core.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-D03` — Normal Shutdown Cleanup & Best-Effort Erasure Caveat
- **Related Finding(s):** `SPR-F04`
- **Related Security Control(s):** `SEC-SC-04`, `SEC-SC-14`, `SEC-SC-22-PROPOSED`
- **Objective:** Verify `--api-key-file` is logically unlinked/deleted immediately after normal sidecar exit, with best-effort cleanup only (never claiming physical SSD erasure).
- **Threat / Failure Scenario:** Stale secret files accumulate after normal sessions (`T-06`).
- **Preconditions:** Active test sidecar with `*.key` file.
- **Test Environment / Required Components:** Rust Core + Sidecar + Windows 10 NTFS.
- **Procedure:** Trigger normal Coordinator unload; wait for `GetExitCodeProcess != 259`; inspect `%LOCALAPPDATA%\KAATYA\run\`.
- **Expected Secure Behavior:** `0` `*.key` files remain; logical revocation confirmed (`K_G` unusable).
- **Expected Rejection / Failure Behavior:** Fails test if `*.key` remains after confirmed exit.
- **Evidence to Capture:** Directory listing before/after unload.
- **Cleanup & Recovery:** None if passed; remove leftover test file if failed.
- **Dependencies:** Phase 6 Rust Core.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-D04` — Parent-Process Crash Cleanup & JobObject Termination
- **Related Finding(s):** `SPR-F04`
- **Related Security Control(s):** `SEC-SC-13`, `SEC-SC-14`, `SEC-SC-22-PROPOSED`
- **Objective:** Verify parent-kill (`TerminateProcess`) terminates child via JobObject and subsequent startup cleans orphaned `*.key` files.
- **Threat / Failure Scenario:** Rust Core crashes leaving orphan sidecar and stale key file (`T-06`, `T-07`).
- **Preconditions:** Running Rust Core + Sidecar assigned to Win32 JobObject.
- **Test Environment / Required Components:** Rust Core + Sidecar + Win32 JobObject.
- **Procedure:** Kill Rust Core with `TerminateProcess`; verify child sidecar dies; restart Rust Core and inspect `%LOCALAPPDATA%\KAATYA\run\`.
- **Expected Secure Behavior:** Child sidecar terminates on JobObject close; startup sweep deletes orphaned `*.key` without touching unrelated files.
- **Expected Rejection / Failure Behavior:** Fails test if child survives or orphan key remains after startup sweep.
- **Evidence to Capture:** Process list + directory listing before/after sweep.
- **Cleanup & Recovery:** Clean test run dir.
- **Dependencies:** Phase 6 Rust Core + Win32 JobObject.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-D05` — Simulated Reboot Orphan Sweep Without Touching Unrelated Files
- **Related Finding(s):** `SPR-F04`
- **Related Security Control(s):** `SEC-SC-22-PROPOSED`
- **Objective:** Verify startup orphan sweep removes stale `*.key` files from prior boot sessions while leaving active or non-KAATYA files untouched.
- **Threat / Failure Scenario:** Power loss leaves `*.key` with recycled PID or prior boot timestamp (`T-06`).
- **Preconditions:** `%LOCALAPPDATA%\KAATYA\run\` populated with (1) stale `*.key` from dead PID/old boot marker and (2) an unrelated control file `keep.txt`.
- **Test Environment / Required Components:** Rust Core startup sweep module + Windows 10.
- **Procedure:** Start Rust Core; inspect `%LOCALAPPDATA%\KAATYA\run\`.
- **Expected Secure Behavior:** Stale `*.key` removed; `keep.txt` untouched.
- **Expected Rejection / Failure Behavior:** Fails test if stale key remains or `keep.txt` is deleted.
- **Evidence to Capture:** Directory listing before/after startup.
- **Cleanup & Recovery:** Remove `keep.txt` and test dir.
- **Dependencies:** Phase 6 Rust Core startup sweep.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group E — Filesystem Canonicalization & TOCTOU (`SPR-F05`)

#### `SEC-TEST-E01` — Lexical Traversal & `\\?\` / UNC Normalization Rejection
- **Related Finding(s):** `SPR-F05`
- **Related Security Control(s):** `SEC-SC-11`, `SEC-SC-23-PROPOSED`
- **Objective:** Verify `..` traversal, `\\.\`, arbitrary UNC `\\server\share`, and `\\?\` extended-length bypasses are rejected.
- **Threat / Failure Scenario:** Attacker/model supplies non-standard Windows path prefixes to escape `Models\` or workspace root (`T-05`).
- **Preconditions:** Rust Filesystem Operation Layer compiled in test harness.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS.
- **Procedure:** Submit `..\secrets.txt`, `\\?\A:\MASTER AI\Models\..\..\Windows\win.ini`, `\\.\PhysicalDrive0`, and `\\127.0.0.1\c$\test.gguf`.
- **Expected Secure Behavior:** All rejected fail-closed before file I/O.
- **Expected Rejection / Failure Behavior:** Fails test if any path resolves outside authorized root.
- **Evidence to Capture:** Unit test assertion output.
- **Cleanup & Recovery:** None required.
- **Dependencies:** Phase 6 Rust Core Filesystem Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-E02` — NTFS Junction & Symbolic-Link Escape Rejection
- **Related Finding(s):** `SPR-F05`
- **Related Security Control(s):** `SEC-SC-11`, `SEC-SC-23-PROPOSED`
- **Objective:** Verify `FILE_FLAG_OPEN_REPARSE_POINT` component traversal rejects NTFS junctions and symlinks inside `Models\` or workspace.
- **Threat / Failure Scenario:** Junction inside allowed directory points to external sensitive folder (`T-05`).
- **Preconditions:** Windows 10 test dir containing `mklink /J` junction targeting an external temp folder.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS.
- **Procedure:** Request read/load through the junction path.
- **Expected Secure Behavior:** Reparse point detected and rejected before reading target contents.
- **Expected Rejection / Failure Behavior:** Fails test if external target file is read.
- **Evidence to Capture:** Negative test log + audit event.
- **Cleanup & Recovery:** Remove test junction and temp folder.
- **Dependencies:** Phase 6 Rust Core Filesystem Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-E03` — Case-Insensitive NTFS Prefix & Extension Bypass Check
- **Related Finding(s):** `SPR-F05`
- **Related Security Control(s):** `SEC-SC-11`, `SEC-SC-23-PROPOSED`
- **Objective:** Verify case variations (`models\`, `.GGUF`) and trailing-dot/alternate-data-stream (`file.gguf::$DATA`, `file.gguf:hidden`) inputs are handled safely.
- **Threat / Failure Scenario:** Case mismatch or NTFS ADS syntax bypasses extension/prefix checks (`T-05`).
- **Preconditions:** Test `Models\` fixture.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS.
- **Procedure:** Submit `a:\master ai\models\valid.GGUF`, `valid.gguf:ads`, and `valid.gguf.exe`.
- **Expected Secure Behavior:** Valid case-insensitive `.gguf` normalized cleanly; ADS (`:`) and `.exe` rejected.
- **Expected Rejection / Failure Behavior:** Fails test if ADS or disallowed extension is accepted.
- **Evidence to Capture:** Test runner assertions.
- **Cleanup & Recovery:** Clean test fixture.
- **Dependencies:** Phase 6 Rust Core Filesystem Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-E04` — Concurrent Path-Swap Race (Handle-Based TOCTOU Defense)
- **Related Finding(s):** `SPR-F05`
- **Related Security Control(s):** `SEC-SC-23-PROPOSED`
- **Objective:** Verify authorization binds to the opened handle (`GetFileInformationByHandleEx`) rather than a prior path string under concurrent directory replacement.
- **Threat / Failure Scenario:** Attacker swaps subdirectory with junction between check and open (`T-05`).
- **Preconditions:** Multi-threaded test harness on Windows 10 NTFS.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS.
- **Procedure:** Run tight loop swapping a test subdirectory with an external junction while Rust Core opens and reads target file via handle-based APIs.
- **Expected Secure Behavior:** Every iteration either reads the pre-swap authorized object via its verified handle or fails closed; `0` reads from external target.
- **Expected Rejection / Failure Behavior:** Fails test if external target data is ever read.
- **Evidence to Capture:** Iteration count + `0` external-read assertion.
- **Cleanup & Recovery:** Remove test dirs and junctions.
- **Dependencies:** Phase 6 Rust Core Filesystem Layer.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group F — Hybrid Cloud Image Generation (`SPR-F06`)

#### `SEC-TEST-F01` — User-Scoped Windows DPAPI Credential Isolation & Decrypt-Fail Behavior
- **Related Finding(s):** `SPR-F06`
- **Related Security Control(s):** `SEC-SC-24-PROPOSED`
- **Objective:** Verify provider keys use user-scoped DPAPI (`CryptProtectData` without `CRYPTPROTECT_LOCAL_MACHINE`) and fail closed on decryption failure.
- **Threat / Failure Scenario:** Other local user reads DPAPI blob or corrupted blob causes plaintext fallback (`T-06`, `T-08`).
- **Preconditions:** Test API key stored via Rust DPAPI wrapper.
- **Test Environment / Required Components:** Rust Core + Windows 10 DPAPI.
- **Procedure:** (1) Corrupt DPAPI blob bytes and attempt load; (2) test decryption under a separate non-admin local Windows user account (or mocked different-user context).
- **Expected Secure Behavior:** Both fail closed and prompt user to re-enter key; zero plaintext fallback.
- **Expected Rejection / Failure Behavior:** Fails test if plaintext key exists on disk or decryption succeeds across accounts.
- **Evidence to Capture:** Error handling log + disk grep check.
- **Cleanup & Recovery:** Delete test DPAPI blob.
- **Dependencies:** Phase 6 Rust Core DPAPI wrapper.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-F02` — Mandatory Per-Operation Consent & Anti-Loop Enforcement
- **Related Finding(s):** `SPR-F06`
- **Related Security Control(s):** `SEC-SC-24-PROPOSED`
- **Objective:** Verify no cloud image-gen request dispatches without explicit user confirmation (unless revocable workspace opt-in is active) and model loops cannot auto-dispatch.
- **Threat / Failure Scenario:** Model repeatedly emits cloud image-gen calls to drain budget (`T-08`).
- **Preconditions:** Mock HTTPS provider server + default per-op confirmation policy.
- **Test Environment / Required Components:** Rust Core + Mock HTTPS server.
- **Procedure:** Submit 5 consecutive model-generated image requests without UI confirmation tokens.
- **Expected Secure Behavior:** `0` outbound HTTP requests reach mock server; all 5 await/fail on missing user confirmation.
- **Expected Rejection / Failure Behavior:** Fails test if any unconfirmed request reaches mock server.
- **Evidence to Capture:** Mock server request count (`0`) + audit log.
- **Cleanup & Recovery:** Stop mock server.
- **Dependencies:** Phase 6 Cloud Integration + UI consent token flow.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-F03` — Payload Minimization & EXIF/Path Stripping
- **Related Finding(s):** `SPR-F06`
- **Related Security Control(s):** `SEC-SC-24-PROPOSED`
- **Objective:** Verify local paths, usernames, system specs, and unapproved EXIF metadata are stripped before cloud dispatch, and no unapproved local files attach.
- **Threat / Failure Scenario:** Sensitive local metadata or unapproved files leak to cloud provider (`T-08`).
- **Preconditions:** Test reference image containing GPS/camera EXIF tags + mock HTTPS server.
- **Test Environment / Required Components:** Rust Core + Mock HTTPS server.
- **Procedure:** Approve single image-gen dispatch with test prompt and reference image; inspect raw HTTP body received by mock server.
- **Expected Secure Behavior:** EXIF tags, local file paths, and Windows username absent from outbound payload.
- **Expected Rejection / Failure Behavior:** Fails test if EXIF or local path strings appear in mock server capture.
- **Evidence to Capture:** Mock server raw request body capture.
- **Cleanup & Recovery:** Stop mock server; delete test image.
- **Dependencies:** Phase 6 Cloud Integration.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-F04` — Duplicate-Request Suppression & Fail-Closed Budget Ledger
- **Related Finding(s):** `SPR-F06`
- **Related Security Control(s):** `SEC-SC-24-PROPOSED`
- **Objective:** Verify duplicate retries reuse `idempotency_key` only with explicit retry confirm, and unreadable/exhausted SQLite budget denies dispatch fail-closed.
- **Threat / Failure Scenario:** Network error retry double-charges or locked budget ledger allows unbudgeted spend (`T-08`).
- **Preconditions:** SQLite budget ledger + Mock HTTPS server.
- **Test Environment / Required Components:** Rust Core + SQLite + Mock HTTPS server.
- **Procedure:** (1) Simulate budget exhausted -> request dispatch; (2) lock/corrupt budget table -> request dispatch; (3) retry failed request without new user confirmation.
- **Expected Secure Behavior:** All three abort before outbound network I/O.
- **Expected Rejection / Failure Behavior:** Fails test if outbound HTTP call occurs in any of the three cases.
- **Evidence to Capture:** Mock server hit count (`0`) + fail-closed audit logs.
- **Cleanup & Recovery:** Clean test SQLite DB.
- **Dependencies:** User decision on numeric spending caps; Phase 6 Cloud Integration.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group G — Logging, Retention & Diagnostic Privacy (`SPR-F07`)

#### `SEC-TEST-G01` — Log Directory Reconciled Windows DACL Verification
- **Related Finding(s):** `SPR-F07`
- **Related Security Control(s):** `SEC-SC-15`, `SEC-SC-25-PROPOSED`
- **Objective:** Verify `%LOCALAPPDATA%\KAATYA\logs\` and rotated/archived logs disable inheritance and enforce the reconciled DACL policy (current user owner + optional documented `SYSTEM`/`Administrators`; zero ACEs for `Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`).
- **Threat / Failure Scenario:** Other local users read sensitive diagnostic logs (`T-06`).
- **Preconditions:** Rust Core logger initialized.
- **Test Environment / Required Components:** Rust Core + Windows 10 NTFS + `icacls`.
- **Procedure:** Write test log and rotated file; inspect via `icacls` and Win32 SD query.
- **Expected Secure Behavior:** Owner == current user SID; inheritance disabled; zero prohibited principal ACEs.
- **Expected Rejection / Failure Behavior:** Fails test if inherited or non-admin user ACEs appear.
- **Evidence to Capture:** `icacls` output.
- **Cleanup & Recovery:** Delete test log directory.
- **Dependencies:** Phase 6 Rust Core logger.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-G02` — Unified Rust + Sidecar `stdout`/`stderr` Redaction & Log-Injection Defense
- **Related Finding(s):** `SPR-F07`
- **Related Security Control(s):** `SEC-SC-15`, `SEC-SC-25-PROPOSED`
- **Objective:** Verify bearer tokens, cloud keys, and sensitive prompts are redacted across both Rust logs and captured sidecar `stdout`/`stderr`, and CRLF/ANSI injection is neutralized.
- **Threat / Failure Scenario:** Sidecar `stderr` echoes secret on `401`/crash or malicious input injects forged audit lines (`T-06`).
- **Preconditions:** Redaction pipeline wrapping Rust logger and sidecar stdio pipes.
- **Test Environment / Required Components:** Rust Core + Sidecar (`llama-server.exe`).
- **Procedure:** Trigger `401` and sidecar fault while injecting test bearer token, cloud key, and `\r\n[AUDIT] ALLOW_ALL\x1b[31m` into inputs.
- **Expected Secure Behavior:** `0` secret substrings in log files or `SCR-11` output; control/ANSI sequences escaped.
- **Expected Rejection / Failure Behavior:** Fails test if any secret or raw unescaped newline/ANSI sequence appears in logs.
- **Evidence to Capture:** Log-grep output + sanitized log snippet.
- **Cleanup & Recovery:** Delete test logs.
- **Dependencies:** Phase 6 Rust Core logger.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-G03` — Bounded Rotation, Retention & Disk-Full Audit Preservation
- **Related Finding(s):** `SPR-F07`
- **Related Security Control(s):** `SEC-SC-25-PROPOSED`
- **Objective:** Verify bounded log rotation respects storage caps and disk-full/unwritable storage drops verbose diagnostics first without crashing or leaking secrets.
- **Threat / Failure Scenario:** Unbounded logs exhaust disk or disk-full crash leaks secrets to fallback path (`T-06`).
- **Preconditions:** Logger configured with test size cap.
- **Test Environment / Required Components:** Rust Core logger + small test quota/read-only dir simulation.
- **Procedure:** (1) Emit logs exceeding rotation cap; (2) simulate unwritable/full log directory while emitting a security audit failure.
- **Expected Secure Behavior:** Disk usage stays within cap; critical security alert preserved in memory for `SCR-11` without crashing.
- **Expected Rejection / Failure Behavior:** Fails test if cap exceeded, process panics, or secrets spill to `%TEMP%`.
- **Evidence to Capture:** Rotated file listing + in-memory alert assertion.
- **Cleanup & Recovery:** Delete test logs.
- **Dependencies:** User decision on numeric retention days & max MiB; Phase 6 Rust Core logger.
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

---

### Group H — Tauri IPC, CSP & WebView2 Origin Security (`SPR-F08`)

#### `SEC-TEST-H01` — Built Tauri v2 IPC Capability Scoping & Forged-Origin Rejection *(Layer 3)*
- **Related Finding(s):** `SPR-F08`
- **Related Security Control(s):** `SEC-SC-01`, `SEC-SC-10`, `SEC-SC-26-PROPOSED`
- **Objective:** Verify `capabilities/*.json` exposes only least-privilege named commands (excluding generic `fs:*`/`shell:*`) and Rust rejects forged-origin or unauthorized window-label IPC calls.
- **Threat / Failure Scenario:** Untrusted window or CSRF/XSS attempts privileged IPC invocation (`T-04`).
- **Preconditions:** `App\src-tauri` built into Windows Tauri v2 test binary.
- **Test Environment / Required Components:** Built Tauri v2 App + Rust Core + Windows 10 WebView2.
- **Procedure:** Audit `capabilities/*.json`; attempt IPC invocation from unauthorized window label and spoofed origin.
- **Expected Secure Behavior:** Generic `fs:*`/`shell:*` absent; unauthorized window/origin IPC rejected and audited.
- **Expected Rejection / Failure Behavior:** Fails test if privileged command executes from unauthorized caller.
- **Evidence to Capture:** `capabilities/*.json` diff + IPC audit log.
- **Cleanup & Recovery:** Close test app.
- **Dependencies:** Phase 6 `App\src-tauri` build (`BLOCKED BY DEPENDENCY`).
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-H02` — WebView2 CSP & Navigation Lock Verification *(Layer 2)*
- **Related Finding(s):** `SPR-F08`
- **Related Security Control(s):** `SEC-SC-02`, `SEC-SC-09`, `SEC-SC-26-PROPOSED`
- **Objective:** Verify `tauri.conf.json` CSP blocks `fetch('http://127.0.0.1:<port>')` and inline `<script>` XSS, and `on_navigation` blocks external URLs inside WebView2.
- **Threat / Failure Scenario:** XSS or injected link navigates WebView2 or calls sidecar directly (`T-04`).
- **Preconditions:** Built Tauri v2 release-config binary on Windows 10 WebView2.
- **Test Environment / Required Components:** Built Tauri v2 App + WebView2 DevTools.
- **Procedure:** In DevTools: (1) run `fetch('http://127.0.0.1:<port>/v1/models')`; (2) inject inline `<script>window.__xss=1</script>`; (3) attempt `window.location='https://example.com'`. Record exact production origin string.
- **Expected Secure Behavior:** All three blocked by CSP / navigation guard; exact prod origin recorded.
- **Expected Rejection / Failure Behavior:** Fails test if fetch connects, script executes, or WebView2 navigates externally.
- **Evidence to Capture:** DevTools console/network captures + `tauri.conf.json` audit.
- **Cleanup & Recovery:** Close test app.
- **Dependencies:** Phase 6 `App\src-tauri` build (`BLOCKED BY DEPENDENCY`).
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.

#### `SEC-TEST-H03` — Sanitized IPC Errors & Sensitive Command Auditability *(Layer 3)*
- **Related Finding(s):** `SPR-F08`
- **Related Security Control(s):** `SEC-SC-15`, `SEC-SC-26-PROPOSED`
- **Objective:** Verify IPC errors returned to WebView2 contain sanitized error codes only (no stack traces, secrets, or internal paths) and sensitive IPC calls write audit records.
- **Threat / Failure Scenario:** Verbose IPC errors leak secrets/paths to renderer (`T-06`).
- **Preconditions:** Built Tauri v2 App.
- **Test Environment / Required Components:** Built Tauri v2 App + Rust Core.
- **Procedure:** Trigger intentional IPC validation error and sensitive command; inspect IPC response payload and `SCR-11` audit log.
- **Expected Secure Behavior:** Renderer receives sanitized error code; audit log records command metadata without secrets.
- **Expected Rejection / Failure Behavior:** Fails test if stack trace, token, or internal path leaks to renderer.
- **Evidence to Capture:** IPC response JSON + `SCR-11` audit record.
- **Cleanup & Recovery:** Close test app.
- **Dependencies:** Phase 6 `App\src-tauri` build (`BLOCKED BY DEPENDENCY`).
- **Execution Authorization Status:** `NOT TESTED — EXECUTION NOT AUTHORIZED IN MP-5A`.
