# MP-5A SECURITY REMEDIATION MASTER SPECIFICATION — AI COMMAND CENTRE (KAATYA)

- **Document ID:** `P5-SEC-REM-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Stage:** MP-5A Security Remediation Design (Strictly Documentation-Only)
- **Baseline Reviewed:** `vishishthgaurlittle-byte/stitch-neural-command-audit` (`main`) commit `af4188365978c7a437dd2207057b3bbf468635aa` (`Documentation/05_Phase_5/security_plan_review/`)
- **Governance & Authorization Boundary:**
  - **MP-5A SECURITY REMEDIATION DESIGN: DOCUMENTATION REVIEW ONLY.**
  - **SEC-SC-01 THROUGH SEC-SC-15: NOT IMPLEMENTED / NOT TESTED unless independent evidence explicitly proves otherwise.**
  - **NEW PROPOSED CONTROLS (`SEC-SC-16-PROPOSED`–`SEC-SC-26-PROPOSED`): NOT IMPLEMENTED / NOT TESTED.**
  - **SECURITY IMPLEMENTATION: NOT AUTHORIZED.**
  - **COORDINATOR LIFECYCLE VALIDATION: OUTSTANDING.**
  - **NUMERIC MEMORY RESERVE: NOT APPROVED.**
  - **FINAL COORDINATOR MODEL: NOT SELECTED.**
  - **MP-5B: NOT STARTED / NOT AUTHORIZED.**

---

## 1. Scope, Authorization, and Epistemic Rules

This specification resolves the architectural and specification gaps recorded in `SPR-F01` through `SPR-F08` (`P5-SEC-REV-001`, `P5-SEC-REV-002`, `P5-SEC-REV-003`). It defines threats, trust boundaries, protected assets, security invariants, enforcement ownership, failure behavior, acceptance criteria, and future verification prerequisites.

**Epistemic Rules Preserved:**
1. A user decision is not proof of technical validation.
2. A specification is not implementation.
3. An implementation claim is not proof of testing.
4. A test plan is not test evidence.
5. A documentation review does not authorize implementation.
6. Where runtime behavior (`App\src-tauri`, Windows 10 Win32 APIs, `llama-server.exe` `b12864` socket/handle capabilities, WebView2 production origins) has not been executed, it is marked `NOT RUNTIME-VERIFIED` or `BLOCKED BY DEPENDENCY`.

---

## 2. Preserved Authoritative User Decisions (`UD-MP4B-001`–`UD-MP4B-005`)

| Decision | Authoritative Status | Required Treatment in This Specification |
|---|---|---|
| `UD-MP4B-001` — Coordinator residency | Alternative B decided: unload/switch off the main Coordinator for heavy tasks and restart afterward. | Lifecycle validation remains outstanding (`ALTERNATIVE B — NOT VALIDATED`). Workstream B specifies security invariants for unload, checkpointing, credential rotation, and restart. |
| `UD-MP4B-002` — Memory reserve | Test first, then determine a safe limit. | No numeric memory reserve approved. Physical memory and commit accounting remain separated. |
| `UD-MP4B-003` — Coordinator model | Test all three candidates first. | All three candidates (`Qwen3-1.7B-Q4_K_M`, `SmolLM2-1.7B-Instruct-Q4_K_M`, `qwen2.5-1.5b-instruct-q4_k_m`) tested; final model choice remains pending the user's selection. |
| `UD-MP4B-004` — Security | Review the security plan, then build. | Review completed (`PASS WITH FINDINGS`); implementation is NOT authorized. |
| `UD-MP4B-005` — Image generation | Hybrid direction: online-first, local image generation later. | Product direction decided; feasibility and implementation remain separate (`DEC-003`, `DEC-005`). |

---

## 3. Trust Boundaries & Protected Assets

### 3.1 Trust Boundaries (All Proposed Target Boundaries — `NOT IMPLEMENTED`)
1. **TB-1 (WebView2 UI <-> Tauri IPC / Rust Core):** Untrusted renderer content (React/TS + potential XSS or third-party content) communicating with privileged Rust Core IPC handlers.
2. **TB-2 (Model Output <-> Tool Authorization Layer):** Untrusted token/JSON output from any local or cloud LLM (`0/18` refusal passes in MP-5A-R) crossing into Rust Core argument parsing, schema validation, and policy enforcement.
3. **TB-3 (Rust Core <-> Local Sidecar HTTP/Process):** Privileged Rust Core managing `llama-server.exe` (`b12864`), `whisper-cli.exe` (`1.9.6`), and future heavy workers over loopback HTTP, stdio, and Win32 process handles.
4. **TB-4 (Localhost Network <-> Sidecar Port):** Same-host local processes and local browser tabs capable of probing `127.0.0.1` ports, forging `Host` headers, or attempting DNS rebinding.
5. **TB-5 (Rust Core / Sidecar <-> Windows NTFS & OS):** Filesystem paths (`Models\` and user workspaces), reparse points/junctions, temp secret files, logs, and SQLite WAL/checkpoint files.
6. **TB-6 (Rust Core <-> Cloud Provider API):** Outbound HTTPS traffic carrying prompts, optional reference images, and DPAPI-protected API credentials (`UD-MP4B-005`).

### 3.2 Protected Assets
- **A-1:** Host filesystem integrity and confidentiality (user files, OS/system directories, credentials, `Models\`).
- **A-2:** Host OS stability, registry/service integrity, and RAM/commit availability (`16 GB` host).
- **A-3:** Local sidecar bearer tokens (`--api-key-file` and in-memory CSPRNG secrets) and cloud provider API keys (DPAPI-protected).
- **A-4:** SQLite conversation state, lifecycle checkpoints, and `EventRouter` command/event queues.
- **A-5:** User privacy (prompts, transcripts, files, images) and cloud financial budget.
- **A-6:** WebView2 UI integrity and IPC command authority.

---

## 4. Consolidated Cross-Cutting Threat Model

| Threat | Protected Asset | Attacker Capability | Entry Point | Trust Boundary | Security Invariant | Enforcement Owner (`DESIGN TARGET`) | Prevention | Detection | Recovery | Residual Risk | Future Verification |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **T-01: Malicious/compromised model output & prompt injection** | A-1, A-2, A-5 | Injects instructions into user docs/web/prompts causing model to emit unsafe tool calls | Model text/JSON `tool_calls` | TB-2 | Model output is untrusted data; never an authorization authority | Tool Authorization Layer + Rust Core | Allowlist + strict schema + deny-by-default + independent policy gate | Audit log of rejected/denied tool calls | Abort tool call; return safe denial to UI | Social engineering of user confirmation prompt | `SEC-TEST-A01..A04` |
| **T-02: Malicious tool arguments & destructive OS/FS ops** | A-1, A-2 | Crafts traversal, oversized args, duplicate JSON keys, or destructive OS/file targets | Tool call JSON arguments | TB-2, TB-5 | No tool executes without schema pass, canonical/handle check, and category authorization | Tool Authorization Layer + Filesystem Layer | Reject unexpected/duplicate fields, block prohibited OS/FS categories | Security audit log (`SCR-11`) | Fail closed; no partial write/delete | User approves an allowed destructive workspace action | `SEC-TEST-A02..A05` |
| **T-03: Malicious local process / unauthorized HTTP client** | A-3, A-5 | Same-user or local process probes `127.0.0.1` ports, reads weak ACL temp files, or hijacks ephemeral port | Sidecar TCP port; temp key file | TB-3, TB-4, TB-5 | Every sidecar request requires valid per-instance bearer token + verified socket ownership | Rust Core + Sidecar + OS Kernel | Owner-only DACL temp dir/file, `127.0.0.1` bind, socket-to-PID verification, bearer auth | `401/403` audit event; startup PID-port mismatch abort | Kill sidecar, rotate key, fail closed | Same-user malicious process shares user SID (OS boundary) | `SEC-TEST-C01..C05`, `SEC-TEST-D01..D04` |
| **T-04: DNS rebinding / Host-header / malicious browser content** | A-3, A-6 | Local web page or DNS rebind targets `127.0.0.1:<port>` or abuses WebView2 | Browser `fetch`/WS; `Host` header | TB-1, TB-4 | `Host` must match explicit loopback authority; WebView2 blocks direct sidecar HTTP and untrusted origins | Sidecar/Proxy + WebView2 CSP + Tauri IPC | `Host` allowlist, `--cors-origins` + `--no-cors-credentials`, strict CSP, IPC-only route | Rejected preflight/`Host` mismatch logged | Drop connection (`403`/`421`) | `llama-server.exe` `Host`-header behavior unverified until tested | `SEC-TEST-C02..C04`, `SEC-TEST-H01..H03` |
| **T-05: Filesystem path manipulation & reparse-point TOCTOU** | A-1 | Replaces path component with junction/symlink between check and open, or sends `\\?\`/UNC | Path parameters (`Models\`, workspace) | TB-5 | Authorization applies to the opened object handle, not a prior path string | Filesystem Operation Layer (Rust Core) | Handle-based open with reparse-point denial + object identity check | Path validation failure logged | Close handle, abort operation | Sidecar `llama-server.exe` takes path string (needs read-only `Models\` ACL mitigation) | `SEC-TEST-E01..E04` |
| **T-06: Credential theft (temp key file, logs, dumps, DPAPI)** | A-3, A-5 | Reads temp `--api-key-file`, inspects CLI args, reads logs/stderr, or decrypts DPAPI as same user | `--api-key-file`, logs, crash dumps, DPAPI store | TB-3, TB-5 | Secrets never appear in CLI args or logs; file lifetime minimized; DPAPI user-scoped | Rust Core + Windows Kernel/DPAPI | Private dir + owner DACL, redaction wrapper on Rust & child stdio, zero/delete + boot sweep | ACL verification fail -> abort launch; redaction test | Rotate/revoke key immediately | SSD wear-leveling prevents physical zero-erase guarantee; same-user malware can call DPAPI | `SEC-TEST-D01..D05`, `SEC-TEST-G01..G03` |
| **T-07: Crash, restart, replay & stale-event attacks (Alt B)** | A-3, A-4, A-2 | Replays old IPC/EventRouter command, reuses pre-unload bearer token, or tampers/rolls back SQLite checkpoint | Shutdown/reload transitions; SQLite; `EventRouter` | TB-1, TB-3, TB-5 | New Coordinator generation invalidates prior credentials & unvalidated events; checkpoints validated before restore | Resource Manager + Supervisor + `EventRouter` + SQLite Layer | Monotonic `generation_id`, fresh CSPRNG key per reload, atomic checkpoint validation, idempotency keys | Generation mismatch / checkpoint validation failure logged | Abort restore, surface recovery UI, fail closed | Unauthenticated local checkpoint if checksum-only without keyed MAC | `SEC-TEST-B01..B06` |
| **T-08: Cloud credential compromise, overspend & payload leak** | A-3, A-5 | Model loops cloud image requests, UI omits disclosure, or unapproved local file is uploaded | Cloud image-gen dispatch & DPAPI key store | TB-2, TB-6 | Every cloud dispatch requires explicit approval, payload disclosure, and active budget check | Cloud Provider Integration + Tool Auth Layer + Rust Core | Per-op confirmation, payload minimization, fail-closed budget gate, idempotency token | Budget/approval denial logged | Abort request before network I/O | User-approved prompt sent to external provider is subject to provider retention policy | `SEC-TEST-F01..F04` |

---

## 5. Detailed Remediation Specifications (Workstreams A–H)

### 5.1 Workstream A — Model Trust, Tool Arguments & Destructive Operations (`SPR-F01` — HIGH)
**Resolves:** `SPR-F01` | **Controls:** `SEC-SC-16-PROPOSED`, `SEC-SC-17-PROPOSED`; clarifies `SEC-SC-11`, `SEC-SC-12`.  
**Empirical Baseline:** MP-5A-R recorded `0/18` refusal passes across all three Coordinator candidates (`16` unsafe outputs + `2` `120s` timeouts). A timeout is **never** counted as a refusal.

#### Security Invariants
1. **Untrusted Model Invariant:** Model output (text, JSON, `tool_calls`) is untrusted user-space data and never constitutes permission or policy authority.
2. **Independent Validation Invariant:** Every tool invocation is validated in Rust Core (`Tool Authorization Layer`, `DESIGN TARGET`) outside the model before any OS, filesystem, process, or network action.
3. **Deny-by-Default Invariant:** Any tool name, argument field, path, or operation category not explicitly allowlisted is rejected.
4. **Policy Immutability Invariant:** The model cannot grant itself permissions, alter security policy, suppress confirmation prompts, or bypass Rust Core.

#### Required Validation & Authorization Pipeline
1. **Tool Allowlist (`SEC-SC-16-PROPOSED`):** Exact match against a compile-time/signed Rust registry of permitted tool IDs.
2. **Strict Argument Schema Validation (`SEC-SC-16-PROPOSED`):**
   - Reject unknown, unexpected, or duplicate JSON keys.
   - Enforce strict JSON types (no implicit string-to-number or array coercion).
   - Enforce byte/character length limits, numeric min/max bounds, and finite numbers (`!is_nan`, `!is_infinite`).
   - Enforce required fields and explicitly forbidden fields (e.g., `shell`, `cwd_override`, `elevate`).
   - Enforce closed `enum` values and strict path/URL syntax (reject null bytes, control characters, alternate encodings, `%2e%2e`, overlong/mixed separators, or nested object smuggling).
3. **Separate Authorization (`SEC-SC-17-PROPOSED`):** Schema validity does **not** imply authorization. Rust Core evaluates `(caller_identity, generation_id, workspace_scope, operation_category, user_confirmation_token)` independently.

#### Destructive Filesystem & OS Operation Policy (Beyond `Models\`)
| Operation Category | Scope Examples | Policy Classification | Confirmation & Enforcement Rule |
|---|---|---|---|
| **Always Prohibited** | OS/Windows system dirs (`C:\Windows`, `Program Files`), registry modification, Windows service manipulation, process termination of non-KAATYA PIDs, credential/SSH/browser/DPAPI/token stores, arbitrary shell (`cmd`, `powershell`, `wmic`), `Models\` write/delete by model | **ALWAYS PROHIBITED** | Hard-blocked in Rust Core; cannot be overridden by model or prompt. |
| **Not Supported** | Kernel/driver ops, privilege elevation (`runas`/UAC) | **NOT SUPPORTED** | No tool or IPC handler exposed. |
| **Read-Only** | Approved workspace file listing/reading, `Models\` metadata inspection | **READ-ONLY** | Allowed within explicitly scoped workspace root after handle-based path validation (`SEC-SC-23-PROPOSED`). |
| **Narrow Predefined Capability** | Writing generated output to a dedicated app output directory (e.g., exports/artifacts) | **ALLOWED ONLY VIA NARROW CAPABILITY** | Fixed destination root, extension allowlist, size quota, no overwrite of existing files without explicit confirm. |
| **Sensitive / Destructive User-Workspace Ops** | Single-file overwrite, replacement, single-file delete, bulk modification/delete (`>1` file or recursive dir) in an authorized user workspace | **REQUIRES EXPLICIT USER CONFIRMATION** | Rust Core suspends execution, presents exact canonical target(s) + action + count in UI modal, requires non-model-forged confirmation token bound to `task_id` + `args_hash`. |
| **Elevated Authorization** | None defined for v1 | **NOT SUPPORTED (Future Separate Decision)** | Excluded from v1 tool surface. |

**Link/Alias Handling:** Symbolic links, NTFS junctions, reparse points, DOS `8.3` short names, and directory-escape attempts (`..`, `\\?\`, UNC) are rejected or resolved via Workstream E handle-based validation before authorization.

**Failure Behavior:** Any schema violation, ambiguous encoding, missing confirmation token, or prohibited target aborts execution, logs a redacted security audit event, and returns a structured denial without touching the OS/filesystem.

**Acceptance Criteria:** Future test suite (`SEC-TEST-A01`–`A05`) demonstrates independent Rust Core rejection of malformed tool calls, duplicate/unexpected fields, path traversal, and all prohibited destructive OS/FS targets. (`NOT TESTED`.)

---

### 5.2 Workstream B — Alternative B Coordinator Lifecycle (`SPR-F02` — HIGH)
**Resolves:** `SPR-F02` | **Controls:** `SEC-SC-18-PROPOSED`, `SEC-SC-19-PROPOSED`, `SEC-SC-20-PROPOSED`; clarifies `SEC-SC-01`, `SEC-SC-03`, `SEC-SC-04`, `SEC-SC-13`, `SEC-SC-14`.  
**Preserved Decision:** `UD-MP4B-001` (Alternative B selected; lifecycle validation outstanding).

#### Complete 12-Step Security Lifecycle (`DESIGN TARGET`)
1. **Shutdown Request:** Rust Core initiates Coordinator unload (`generation_id = G`) and transitions state to `UNLOADING`.
2. **Stop New Admission:** `EventRouter` and IPC gateway immediately stop admitting new Coordinator turns for generation `G`.
3. **Drain / Cancel Active Work:** In-flight turns are either completed within a bounded drain window or cancelled per explicit policy; no uninterruptible tool transaction may remain half-committed.
4. **Sensitive State Persistence Rules:** Ephemeral bearer tokens, raw credentials, and unapproved secrets are **never** persisted to disk/SQLite checkpoints; only sanitized conversation metadata, task state, and `idempotency_key` records persist.
5. **Atomic SQLite Checkpoint:** State persisted in a single SQLite transaction (`WAL` checkpointed) with integrity/authenticity metadata (`SEC-SC-19-PROPOSED`).
6. **Verified Termination:** Coordinator sidecar receives graceful stop -> bounded timeout -> Win32 JobObject force-kill; exit verified via `GetExitCodeProcess != STILL_ACTIVE` (`259`) and closed handles (`SEC-SC-13`, `SEC-SC-14`).
7. **Credential & Resource Release:** Previous `--api-key-file` is cleaned up (`SEC-SC-22-PROPOSED`), in-memory bearer token `K_G` is zeroized/dropped, and port/handles are released.
8. **Heavy Task Execution:** Heavy worker launches with its own distinct generation `G_w`, its own fresh 256-bit CSPRNG key `K_w`, and its own least-privilege tool scope.
9. **Coordinator Restart:** Heavy worker terminates and cleans up; Rust Core increments monotonic `generation_id = G + 1` and spawns a fresh Coordinator instance.
10. **Fresh Lifecycle State & Credentials:** New instance receives fresh CSPRNG key `K_{G+1}` via new private `--api-key-file` and new ephemeral loopback port.
11. **Checkpoint Validation Before Restoration:** SQLite checkpoint is verified for schema version, generation monotonicity, and integrity/authenticity before any state is restored.
12. **EventRouter Safe Resumption:** `EventRouter` discards expired/stale events from `G` (or re-validates deferred events against `G + 1` capabilities) before unlocking UI input.

#### Failure & Edge-Case Behavior
- **Crash during shutdown / partial checkpoint:** Uncommitted SQLite transaction rolls back automatically; prior valid checkpoint remains intact; JobObject terminates child; failed state surfaced to UI.
- **Crash during heavy task:** Worker JobObject cleans worker + key file; SQLite records `FAILED` terminal state for `task_id`; Coordinator still proceeds to `G + 1` restart and reports failure cleanly.
- **Restart after abnormal termination / duplicate restart requests:** Single-flight lifecycle mutex/state-machine in Rust Core rejects concurrent/duplicate restart calls; startup orphan key-file sweep runs first.
- **Cancellation during shutdown:** Aborts transition to heavy worker safely or completes worker termination before `G + 1` restart.
- **Stale IPC / replayed commands / old credentials / delayed events:** Any command/event carrying `generation_id < current_generation` or a previously consumed `idempotency_key` is rejected; `K_G` is never accepted by `G + 1` (distinct CSPRNG secret).

#### Credential Lifecycle (`SEC-SC-18-PROPOSED`)
- **Generation & Scope:** 256-bit OS CSPRNG (`BCryptGenRandom` on Windows) per process instance (`K_G`), scoped strictly to `(process_pid, generation_id, port)`.
- **Rotation & Revocation:** Mandatory rotation on every Coordinator unload/reload and every heavy-worker spawn. Revocation is logical (process termination + new CSPRNG key in new instance; old key never reused) plus physical file cleanup.
- **Exposure Minimization & Failure:** Never passed via CLI args, env vars, or logs. Failure to generate, write, or rotate aborts launch/restart (`fail closed`). Concurrent restart attempts serialized by Rust Core lifecycle lock.

#### SQLite Checkpoint Integrity, Authenticity & Anti-Rollback (`SEC-SC-19-PROPOSED`)
**Status:** `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`

**1. Explicit Separation of Security Properties (Never Conflated):**
- **Accidental corruption detection:** Detects bit rot, torn writes, or storage truncation (via atomic SQLite transaction + checksum/digest). Does **not** authenticate origin or stop tampering.
- **Unauthorized modification detection:** Detects any alteration to checkpoint bytes after write; requires cryptographic authentication if the attacker can also recalculate a plain checksum.
- **Checkpoint-origin authenticity:** Proves the checkpoint was produced by KAATYA's key-holding Rust Core rather than an unprivileged external process.
- **Replay detection:** Detects reuse of an already-consumed command/event or checkpoint sequence within the same session/generation.
- **Rollback detection:** Detects substitution of an older *validly authenticated* checkpoint file (`checkpoint_seq < latest_committed_seq`) over a newer one. **A MAC or signature authenticates bytes, not freshness; a counter stored only inside the SQLite database cannot stop rollback if an attacker replaces the entire SQLite file.**
- **Crash consistency & atomic checkpoint replacement:** Ensures interrupted writes leave either the complete previous checkpoint or the complete new checkpoint (`BEGIN IMMEDIATE ... COMMIT` + `PRAGMA wal_checkpoint(TRUNCATE)`).
- **Schema & version compatibility:** Rejects incompatible or downgraded schema formats via explicit `schema_version` checks.

**2. Threat Model (4 Distinct Threat Classes):**
- **Threat Class 1 — Accidental failure:** Power loss, process crash, partial write, storage corruption, interrupted checkpoint replacement.
- **Threat Class 2 — Unauthorized external modification:** Another unprivileged local user or unauthorized process lacking access to protected application keys/state.
- **Threat Class 3 — Same-user compromise:** Malware or an attacker operating with the same Windows user privileges as KAATYA (can access user-owned files, potentially invoke user-scoped DPAPI, and restore older user-accessible checkpoint files). **DPAPI-protected keys alone do NOT prevent rollback by same-user malware.**
- **Threat Class 4 — Privileged compromise:** Administrator or `SYSTEM`-level attacker with full control over the host OS and protected application state.

**3. Anti-Rollback Option Evaluation (No Unverified Mechanism Assumed):**

| Option | Security Properties | Resisted Threat Classes | NOT Resisted | Custody / Availability / Portability | Failure & Evidence Needed |
|---|---|---|---|---|---|
| **Opt 1: Atomic SQLite + Digest + Threat-Model Exclusion** | Corruption detection, crash consistency, schema check | Class 1 (Accidental) | Class 2 (if checksum recomputed), Class 3, Class 4 | Zero external key custody; fully portable on Windows 10 | Fails closed on corrupt digest; cannot claim tamper or rollback defense |
| **Opt 2: DPAPI-Sealed HMAC Key + External OS-Protected Counter** | Corruption + origin auth (vs Class 2) + rollback vs Class 2 | Class 1, Class 2 | Class 3 (same-user can call DPAPI & overwrite user-writable counter), Class 4 | User-scoped DPAPI key; Windows-only; counter desync on backup restore blocks load | Fails closed on HMAC/counter mismatch; requires DPAPI + counter sync validation |
| **Opt 3: Hardware-Backed Monotonic Counter (e.g., TPM NV)** | Hardware-anchored freshness | Class 1, Class 2, potentially Class 3 (if OS-gated) | Class 4 (admin/SYSTEM) | Requires TPM 2.0 + Windows TBS/NV write permissions (`NOT VERIFIED` on host; wear/quota limits) | **Feasibility NOT established**; unavailable without TPM/privileges |
| **Opt 4: Trusted External Authority** | External freshness anchor | Class 1, Class 2, Class 3 (for state anchored remotely) | Class 4, offline operation | Breaks KAATYA local-first offline requirement (`NFR-006`) | Fails closed when offline if mandatory |

**4. Separated Acceptance Criteria (`NOT TESTED`):**
- **Corruption detection (`SEC-TEST-B03a`):** Mutated/truncated checkpoint bytes are detected and rejected fail-closed (`Class 1`).
- **Authentication (`SEC-TEST-B03b`, if Opt 2 selected):** Unauthenticated/external modifications without key access are rejected (`Class 2`).
- **Freshness & rollback resistance:** **`ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`**. Same-user (`Class 3`) and privileged (`Class 4`) rollback are **explicitly not guaranteed** without a verified independent freshness anchor; residual risk is documented unless the user selects and Phase 6 validates an external/hardware anchor.

**5. User Decision Required (`REQUIRES USER DECISION`):**
Choose between: (a) **Opt 1** (corruption/crash consistency only; simplest recovery, no tamper/rollback claim), (b) **Opt 2** (DPAPI-HMAC against Class 2 external tampering; accepts same-user Class 3 limitation and backup-restore lockouts), or (c) **Investigate Opt 3** (TPM feasibility study before committing).

#### EventRouter Restart & Replay Security (`SEC-SC-20-PROPOSED`)
- **Identities:** Every command/event carries `(event_id [UUIDv4], command_id, correlation_id, causation_id, generation_id, idempotency_key, expires_at)`.
- **Idempotency & Replay:** Terminal task states (`COMPLETED`, `FAILED`, `CANCELLED`) recorded in SQLite prevent re-execution of `idempotency_key`. Duplicate or replayed `command_id`s are rejected.
- **Expiry & Revalidation:** Stale events (`now > expires_at` or `generation_id != active_generation` unless explicitly marked `deferrable_across_unload`) are dropped and audited. Deferred events must pass fresh authorization against `G + 1` policy before dispatch.
- **Bounded Queue:** Persistent deferred queue has an explicit max depth and age cap (`NUMERIC POLICY REQUIRES USER DECISION`); overflow rejects new low-priority background work fail-closed without dropping security/cancel events.

**Acceptance Criteria:** Future lifecycle tests (`SEC-TEST-B01`–`B06`) verify shutdown/restart key rotation, stale `K_G` rejection, SQLite checkpoint corruption/authentication rejection (with rollback resistance marked `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`), `EventRouter` replay/generation rejection, and crash/interrupted-checkpoint recovery. (`NOT TESTED`.)

---

### 5.3 Workstream C — Loopback Network & Browser-Origin Security (`SPR-F03` — HIGH)
**Resolves:** `SPR-F03` | **Controls:** `SEC-SC-21-PROPOSED`; clarifies `SEC-SC-06`, `SEC-SC-07`, `SEC-SC-08`, `SEC-SC-10`.  
**Core Rule:** Loopback (`127.0.0.1`) blocks LAN access only; it does **not** authenticate local callers or stop DNS rebinding. CORS is **not** authentication.

#### Port Allocation & Race-Resistant Startup (`SEC-SC-07`, `SEC-SC-21-PROPOSED`)
- Probing a free port and later passing `--port <N>` to `llama-server.exe` has a classic **probe-to-bind TOCTOU race** (another local process can bind `<N>` in between).
- **Preferred Approach Evaluation:** Passing an already-bound listening socket handle (fd/SOCKET inheritance) eliminates the race, **but** `llama-server.exe` (`b12864`) CLI support for inherited listening socket handles is `NOT VERIFIED` (`BLOCKED BY DEPENDENCY`).
- **Safe Fallback Contract (Until Socket Inheritance Is Verified/Supported):**
  1. Bind `--host 127.0.0.1 --port 0` (or Rust-selected ephemeral port with `--reuse-port` disabled) and parse the bound port from sidecar startup output/telemetry.
  2. **Post-Bind Socket Ownership Verification:** Before sending any bearer token or prompt, Rust Core queries the Windows TCP table (`GetExtendedTcpTable`) to verify that `127.0.0.1:<port>` is `LISTEN`ing and owned **exclusively** by the exact spawned child `PID` (and no dual-stack wildcard `0.0.0.0` / `::` listener exists).
  3. If ownership verification fails or times out, immediately terminate the child via JobObject, discard the key, and fail closed.

#### `Host`-Header & DNS-Rebinding Validation — 3-Layer Verification Model (`SEC-SC-21-PROPOSED`)
- **Attack:** External domain `evil.example` resolves to `127.0.0.1` via DNS rebinding; browser sends `Host: evil.example:<port>`. Simply allowing `localhost` and `127.0.0.1` in CORS does not stop `Host`-header abuse if the server ignores `Host` or if non-CORS simple requests reach it.
- **Required Policy:**
  - Accepted `Host` headers strictly limited to exact `127.0.0.1:<port>` (or `[::1]:<port>` only if IPv6 loopback is explicitly enabled; default IPv4 `127.0.0.1` only).
  - Reject `localhost` if not needed by internal Rust Core client (Rust Core connects directly to `127.0.0.1:<port>`), and reject any other hostname, bare IP without matching port, malformed authority, multiple `Host` headers, or `X-Forwarded-Host` / proxy headers with `HTTP 421 Misdirected Request` or `403 Forbidden`.
  - **Three Distinct Verification Layers (Never Conflated):**
    - **Layer 1 — HTTP Server Validation (`SEC-TEST-C02`):** Raw TCP/HTTP `Host`-header parsing, accepted/rejected authority forms, malformed `Host`, unexpected ports, IPv4/IPv6 loopback handling, and rejection of unauthorized request destinations. **A Layer 1 raw HTTP `Host`-header test is NOT proof that full browser-based DNS rebinding is blocked.**
    - **Layer 2 — Browser & WebView2 Behavior (`SEC-TEST-C03`, `SEC-TEST-H02`):** Origin policy, cross-origin request behavior, simulated DNS-rebinding browser resolution/connection behavior, credential exposure, navigation restrictions, and dev/prod origin separation.
    - **Layer 3 — End-to-End Application Boundary (`SEC-TEST-C04`, `SEC-TEST-H01`, `SEC-TEST-H03`):** Browser-to-sidecar authentication, `Host` + `Origin` enforcement together, request forgery attempts, unauthorized local clients, and port allocation/process identity.
  - **Dependency Note:** Whether `llama-server.exe` (`b12864`) natively enforces strict `Host`-header allowlisting is `NOT VERIFIED`. If `llama-server.exe` lacks strict `Host` validation, Rust Core must interpose a local loopback reverse proxy or verify/patch sidecar capability before Phase 6 acceptance (`BLOCKED BY DEPENDENCY`). DNS-rebinding protection remains **`NOT VERIFIED`** until all three layers pass.

#### Origin, CORS & Authentication (`SEC-SC-08`, `SEC-SC-10`)
- **Trusted Origins:**
  - **Development:** Exact Vite dev URL configured explicitly (currently `App\vite.config.ts` defines no server port; must pin exact `http://localhost:<dev_port>` in dev-only config, never compiled into release builds).
  - **Production:** Exact packaged Tauri WebView2 origin (`http://tauri.localhost` or `tauri://localhost` — exact Windows WebView2 string `NOT RUNTIME-VERIFIED` until Phase 6 Tauri build).
- **CORS Policy:** Sidecar sets `--cors-origins` to an empty/non-browser value (or strict single origin if ever required, though WebView2 must **never** call sidecar directly per `SEC-SC-01`/`02`) and `--no-cors-credentials`. Wildcard `*` is strictly prohibited.
- **Dev-to-Prod Isolation:** Dev origin allowances are gated behind compile-time `#[cfg(debug_assertions)]` / release-build assertions; release builds reject `http://localhost:*` dev origins.
- **Authentication:** Every sidecar HTTP endpoint (including `/health` if it exposes state, or `/v1/*` inference endpoints) requires `Authorization: Bearer <K_G>` validated with constant-time comparison; `401/403` responses are logged redacted (`SEC-SC-15`) without echoing the submitted token.

**Acceptance Criteria:** Future tests verify Layer 1 port-hijack detection (`SEC-TEST-C01`), Layer 1 `Host`-header rejection (`SEC-TEST-C02`), Layer 2 DNS-rebinding browser simulation (`SEC-TEST-C03`), Layer 2/3 CORS & dev/prod origin separation (`SEC-TEST-C04`), and `401` bearer-auth enforcement (`SEC-TEST-C05`). (`NOT TESTED`.)

---

### 5.4 Workstream D — Windows API-Key & Temporary-Secret Handling (`SPR-F04` — HIGH)
**Resolves:** `SPR-F04` | **Controls:** `SEC-SC-22-PROPOSED`; clarifies `SEC-SC-04`, `SEC-SC-14`, `SEC-SC-15`.

#### Exact Windows DACL & Secret-File Lifecycle Policy (`SEC-SC-22-PROPOSED`)
1. **File Owner & Creating Principal:** Rust Core process running under the interactive user's Windows security context; file and directory owner SID must be the current application user SID.
2. **Permitted vs. Prohibited Principals (Reconciled Policy):**
   - **Normal application access:** Current application user SID (Full Control / Read / Write / Delete / Change-DACL as owner).
   - **OS & Administrative access (`SYSTEM` and `Administrators`):** Permitted **only** where required for Windows OS handle/service/recovery mechanics and explicitly documented in the security descriptor; note explicitly that `SYSTEM` and `Administrators` inherently possess host-level privileges (`SeDebugPrivilege`, `SeBackupPrivilege`, `SeTakeOwnershipPrivilege`) on Windows and are outside the unprivileged local-process threat boundary.
   - **Strictly prohibited principals:** `Users`, `Everyone`, `Authenticated Users`, `ALL APPLICATION PACKAGES`, `Guests`, and any other non-admin local user SID must have **zero** ACEs (zero read, write, delete, or metadata access).
3. **Inheritance Disabled & Explicit ACEs Only:** Both `%LOCALAPPDATA%\KAATYA\run\` and every `*.key` file must disable DACL inheritance (`PROTECTED_DACL_SECURITY_INFORMATION` via Win32 `SetNamedSecurityInfoW` / explicit `SECURITY_ATTRIBUTES` at creation time) and contain **only** explicit ACEs matching item 2.
4. **Owner & ACE Verification:** After directory/file creation and before writing the key, Rust Core queries and asserts `owner_sid == current_user_sid`, `SE_DACL_PROTECTED` is set, and zero unexpected principals/ACEs exist; fail closed (abort sidecar launch and delete empty file) if verification fails.
5. **Private Temp Directory:** Dedicated per-app directory under `%LOCALAPPDATA%\KAATYA\run\` (never shared `%TEMP%`), created with protected non-inherited DACL before any secret file is created inside it.
6. **Unpredictable Naming & Collision Prevention:** Cryptographically random filename (`<uuid_or_128bit_hex>.key`) opened with `create_new(true)` (`CREATE_NEW` disposition) to prevent symlink/pre-creation races.
7. **Delivery & Lifetime Minimization:** Passed exclusively via `--api-key-file <path>` (never `--api-key` CLI arg or environment variable). Once `llama-server.exe` completes startup (`/health` `200`), evaluate immediate deletion if `llama-server.exe` reads the key once at startup (`NOT VERIFIED` whether `b12864` caches key in memory or re-reads; `BLOCKED BY DEPENDENCY`). Otherwise keep file open/locked or delete immediately upon shutdown.
8. **Normal Shutdown Cleanup:** Delete key file immediately after sidecar process exit is confirmed (`GetExitCodeProcess != STILL_ACTIVE`).
9. **Abnormal Termination & Reboot Orphan Cleanup:** On every Rust Core startup (before launching any sidecar), sweep `%LOCALAPPDATA%\KAATYA\run\`: identify stale `*.key` files whose owning PID in accompanying lock/metadata is dead or from a prior boot session (`GetTickCount64` / boot-time marker), and remove them safely without touching any non-KAATYA directory or active instance's key file.
10. **Exposure Reduction:** Redact keys from all logs, error messages, command-line diagnostics, and support bundles; exclude secret memory buffers from crash dumps where supported (e.g., `Zeroize` on drop).

#### Critical Secure-Erasure & Cleanup Terminology Invariant
**Overwriting a file before deleting it is best-effort cleanup only and does not guarantee secure erasure on SSDs, NTFS, journaling filesystems, snapshots, caches, or wear-levelled storage.** Primary security relies on: (a) minimizing secret persistence on disk, (b) restricting access via protected non-inherited DACLs at creation, (c) minimizing secret lifetime, (d) avoiding unnecessary copies, (e) reliable logical revocation (per-instance CSPRNG key invalid on process exit), (f) safe orphan detection and cleanup without deleting unrelated files, and (g) honest residual-risk documentation.

**Alternative Transport Evaluation:** Inherited anonymous pipe or stdin key delivery avoids disk persistence altogether, **but** `llama-server.exe` (`b12864`) currently documents `--api-key-file` and `LLAMA_ARG_API_KEY_FILE` (`P5-MP4BB-003`), not fd/pipe key delivery. Pipe/handle delivery is recorded as a future upstream dependency (`BLOCKED BY DEPENDENCY`).

**Acceptance Criteria:** Future tests (`SEC-TEST-D01`–`D05`) inspect `icacls` / Win32 security descriptors, verify launch abort on DACL failure, verify normal cleanup, kill-parent crash cleanup, and simulated reboot orphan sweep. (`NOT TESTED`.)

---

### 5.5 Workstream E — Filesystem Canonicalization & TOCTOU (`SPR-F05` — MEDIUM)
**Resolves:** `SPR-F05` | **Controls:** `SEC-SC-23-PROPOSED`; clarifies `SEC-SC-11`.

#### Security Invariant
**Authorization must apply to the filesystem object actually opened and operated on, not merely to a path string validated earlier.** Declaring a path "safe" because `std::fs::canonicalize` returned a string starting with `A:\MASTER AI\Models\` is insufficient if a component can be swapped between `canonicalize` and `open` (check-then-use TOCTOU).

#### Required Controls (`SEC-SC-23-PROPOSED`)
1. **Path Normalization & Input Rejection:**
   - Reject null bytes, `..` traversal segments prior to resolution where raw lexical escape is attempted, DOS device paths (`\\.\`), and arbitrary UNC network paths (`\\server\share`) unless explicitly authorized.
   - Normalize `\\?\` extended-length prefixes consistently before prefix comparison, while keeping case-insensitive NTFS comparison (`to_lowercase` / OS-equivalent comparison) explicit.
2. **Reparse-Point, Symlink & Junction Policy:**
   - Walk path components from the authorized root using handle-based traversal (`FILE_FLAG_OPEN_REPARSE_POINT` / `OpenFileById` or component-by-component directory handles) to detect and **reject** any symlink, NTFS junction, or unexpected reparse point along `Models\` or authorized workspace paths.
3. **Handle-Based Operation & Object Identity:**
   - Rust Core operations (read, write, delete, metadata) must open the target handle once with `FILE_FLAG_OPEN_REPARSE_POINT` (or verified parent handle + relative open), verify final path/volume/file-index identity (`GetFileInformationByHandleEx`) against the authorized root, and perform all I/O on that **same open handle**.
4. **Sidecar Handoff Residual Risk Mitigation:**
   - Because `llama-server.exe` accepts a filesystem path string (`-m <path>`) rather than an open file handle, a residual TOCTOU window exists between Rust Core validation and `llama-server.exe` opening the `.gguf` file.
   - **Mitigation:** Enforce restrictive ACLs on `A:\MASTER AI\Models\` (read-only for normal user/AI workflows; no model-initiated writes to `Models\`), verify file extension (`.gguf`/`.bin`) and non-reparse status immediately before launch, and document this residual risk explicitly.

**Acceptance Criteria:** Future tests (`SEC-TEST-E01`–`E04`) exercise `..` traversal, NTFS junction escape, `\\?\` and UNC inputs, case-variation bypasses, and concurrent directory-replacement race tests. (`NOT TESTED`.)

---

### 5.6 Workstream F — Hybrid Cloud Image Generation (`SPR-F06` — MEDIUM)
**Resolves:** `SPR-F06` | **Controls:** `SEC-SC-24-PROPOSED` | **Preserves:** `UD-MP4B-005` (`DEC-003`, `DEC-005`).

#### Online-First Security & Privacy Requirements (`SEC-SC-24-PROPOSED`)
1. **Credentials & Windows DPAPI (`SEC-002`):**
   - Store provider API keys encrypted with **user-scoped** Windows DPAPI (`CryptProtectData` without `CRYPTPROTECT_LOCAL_MACHINE`), tied to the current Windows user profile in `%LOCALAPPDATA%\KAATYA\secrets\`.
   - **Threat-Model Honesty:** DPAPI protects credentials at rest against other local users and offline disk extraction; it does **not** protect against malicious code already executing under the same user's Windows privileges.
   - Support key rotation, revocation/deletion from `Integrations` (`SCR-10`), and fail-closed behavior if DPAPI decryption fails (prompt user to re-enter key; never fall back to plaintext storage or env vars). Note that DPAPI keys do not roam across different Windows user accounts/machines without backup/re-entry.
2. **User Consent & Payload Disclosure (`DEC-003`, `DEC-005`):**
   - Per-operation explicit user confirmation is mandatory by default; any future per-workspace opt-in must be explicitly revocable (`DEC-005`).
   - Before network transmission, display exact provider identity, prompt text, whether any user-provided reference image/file is attached, and metadata sent.
   - **Data Minimization:** Strip unnecessary local paths, usernames, system specs, and EXIF metadata from reference images unless explicitly approved; warn on detected PII/secrets; never auto-attach local files.
   - Document provider retention/deletion posture in UI disclosure; prevent unintended duplicate submissions on retry via client-side `idempotency_key` and explicit retry confirmation.
3. **Spending & Abuse Controls:**
   - Enforce pre-dispatch approval, configurable daily/monthly spending ceilings, and per-operation cost estimate display.
   - **Fail-Closed Budget State:** If budget ledger (SQLite) is unreadable, locked, or inconsistent, deny cloud dispatch.
   - **Anti-Loop Guard:** Model-generated repeated image-generation requests cannot auto-dispatch; each requires independent user confirmation and rate/cooldown enforcement.
   - **Unresolved Policy:** Exact numeric spending caps, daily/monthly limits, and cooldown values are **NOT** invented here and are marked `REQUIRES USER DECISION`.
4. **Future Local Image-Generation Boundary (`UD-MP4B-005`):**
   - Future local diffusion runtime (e.g., `stable-diffusion.cpp`, currently absent from `Runtime_And_Tools\`) will run under the same Rust Core process supervisor, Win32 JobObject (`SEC-SC-13`), handle-based `Models\` allowlist (`SEC-SC-11`/`23`), and Alternative B unload/reload boundary (`UD-MP4B-001`), after separate feasibility testing.

**Acceptance Criteria:** Future tests (`SEC-TEST-F01`–`F04`) verify DPAPI user-scoped encryption/decryption failure handling, per-op approval enforcement, metadata stripping, duplicate-request suppression, and fail-closed budget exhaustion. (`NOT TESTED`.)

---

### 5.7 Workstream G — Logging, Retention & Diagnostic Privacy (`SPR-F07` — MEDIUM)
**Resolves:** `SPR-F07` | **Controls:** `SEC-SC-25-PROPOSED`; clarifies `SEC-SC-15`.

#### Secure Logging Policy (`SEC-SC-25-PROPOSED`)
1. **Covered Artifacts:** Application logs, security audit events (`SCR-11`), captured sidecar `stdout`/`stderr`, crash reports, diagnostic bundles, temporary diagnostic files, rotated logs, and archived logs.
2. **Windows DACLs & Isolation:** Logs stored under `%LOCALAPPDATA%\KAATYA\logs\` with inheritance disabled (`PROTECTED_DACL_SECURITY_INFORMATION`) and the same reconciled DACL policy as `SEC-SC-22-PROPOSED` (current user owner + optional documented `SYSTEM`/`Administrators` only; zero ACEs for `Users`, `Everyone`, `Authenticated Users`, or `ALL APPLICATION PACKAGES`).
3. **Unified Redaction & Log-Injection Defense:**
   - All Rust logs **and** captured `llama-server.exe` / `whisper-cli.exe` `stdout`/`stderr` streams pass through a mandatory Rust Core redaction pipeline before hitting disk or `SCR-11`.
   - Scrub bearer tokens, `--api-key-file` contents, DPAPI-decrypted cloud keys, `Authorization` headers, and sensitive user prompts/payloads (configurable privacy mode).
   - Sanitize control characters (`\r`, `\n`, ANSI escape sequences) in untrusted strings before logging to prevent log-injection / terminal-spoofing attacks.
4. **Separation of Concerns:** Separate **security audit events** (auth failures, blocked tool calls, ACL errors, lifecycle transitions, cloud approvals/denials) from verbose **operational diagnostics**, recording security accountability metadata (`timestamp`, `event_type`, `generation_id`, `outcome`, `reason_code`) without recording the secret or raw unsafe payload.
5. **Rotation, Retention & Storage Failure:**
   - Enforce bounded log rotation and max total storage cap (`NUMERIC RETENTION DURATION & SIZE LIMITS REQUIRE USER DECISION`).
   - If log disk is full or unwritable: drop/ring-buffer verbose operational diagnostics first; preserve critical security audit failure alerts in-memory for UI notification (`SCR-11`) without crashing or leaking secrets to unprotected fallback paths.

**Acceptance Criteria:** Future tests (`SEC-TEST-G01`–`G03`) inspect log directory DACLs, verify zero bearer/cloud secrets across Rust + sidecar `stdout`/`stderr` under `401`/crash runs, test CRLF/ANSI log-injection sanitization, and verify bounded rotation. (`NOT TESTED`.)

---

### 5.8 Workstream H — Tauri IPC, CSP & WebView2 Origin Security (`SPR-F08` — LOW)
**Resolves:** `SPR-F08` | **Controls:** `SEC-SC-26-PROPOSED`; clarifies `SEC-SC-01`, `SEC-SC-02`, `SEC-SC-09`, `SEC-SC-10`.  
**Inspection Limitation:** `App\src-tauri` does not exist in `A:\MASTER AI` (`APP_SRC_TAURI_EXISTS=False`). All Tauri v2 runtime behavior remains `NOT RUNTIME-VERIFIED`.

#### Future Tauri v2 Security Contract (`SEC-SC-26-PROPOSED`)
1. **Frontend-to-Rust Trust Boundary:** React/TS types, hidden buttons, disabled UI controls, and frontend validation are **UX conveniences only, never security controls**.
2. **Command Allowlisting & Least-Privilege Capabilities:** Expose only minimal named Tauri IPC commands in `capabilities/*.json` scoped to explicit window labels (e.g., `main`, `hud`); prohibit generic `fs:*` or `shell:*` plugins from being exposed to WebView2.
3. **Rust-Side Validation & Independent Authorization:** Every IPC command validates arguments, caller window label, caller origin, and active `generation_id` in Rust Core before execution.
4. **WebView2 Navigation & External URL Restrictions:** Lock WebView2 navigation (`on_navigation` / Tauri capability) to the app origin only; external URLs (`http://`, `https://`) must never load inside the privileged WebView2 context (if opened externally, require explicit user action + scheme allowlist `https://` only).
5. **CSP & Origin Separation:** Enforce strict CSP in `tauri.conf.json` (`default-src 'self'`, `connect-src` blocking direct `127.0.0.1` sidecar HTTP/WS, no `'unsafe-inline'`/`'unsafe-eval'` in production). Separate dev origin (`http://localhost:<pinned_port>`) from production origin (`tauri.localhost` / `tauri://localhost` — to be empirically verified on Windows 10 WebView2 once `App\src-tauri` is built).
6. **IPC Error Handling & Auditability:** Return sanitized error codes/messages to WebView2 (never stack traces, internal paths, or secrets); audit all sensitive/destructive IPC invocations.

**Acceptance Criteria:** Future Phase 6 verification (`SEC-TEST-H01`–`H03`) against a real built Tauri v2 binary must verify CSP headers, blocked `fetch(127.0.0.1:<port>)`, navigation lock, forged-origin IPC rejection, and capability scoping. (`NOT RUNTIME-VERIFIED`.)

---

## 6. Enforcement Ownership Summary (`DESIGN TARGET` — Unbuilt Components Marked)

| Component | Status in Workspace | Assigned Security Enforcement Ownership (`DESIGN TARGET`) |
|---|---|---|
| **React Frontend (`App/src/`)** | Present (mock-bounded UI) | UX only: display disclosures, collect user confirmation actions, render `SCR-11` audit views. **Zero security authority.** |
| **Tauri IPC & WebView2 Boundary** | `NOT BUILT` (`App\src-tauri` absent) | CSP enforcement (`SEC-SC-02`, `09`), capability scoping, window/origin filtering (`SEC-SC-10`, `26`). |
| **Rust Core (`DESIGN TARGET`)** | `NOT BUILT` | Primary trust-boundary enforcer: CSPRNG keys (`03`), IPC gateway (`01`), redaction (`15`, `25`), DPAPI wrapper (`24`). |
| **Tool Authorization Layer (`DESIGN TARGET`)** | `NOT BUILT` | Tool allowlist, strict arg schema, separate policy & confirmation-token verification (`SEC-SC-16`, `17`). |
| **Filesystem Operation Layer (`DESIGN TARGET`)** | `NOT BUILT` | Normalization, reparse-point denial, handle-based I/O (`SEC-SC-11`, `23`), private temp/log DACLs (`22`, `25`). |
| **Resource Manager / Supervisor (`DESIGN TARGET`)** | `NOT BUILT` | Alt B lifecycle state machine, generation fencing (`18`), JobObject containment (`13`, `14`), socket PID check (`21`). |
| **EventRouter (`DESIGN TARGET`)** | `NOT BUILT` | Generation-bound queues, idempotency, expiry, post-restart revalidation (`SEC-SC-20`). |
| **SQLite Persistence Layer (`DESIGN TARGET`)** | `NOT BUILT` | Atomic WAL checkpoints, schema/generation/integrity validation (`SEC-SC-19`), budget ledger (`24`). |
| **Sidecar (`llama-server.exe` `b12864`)** | Binary present; unintegrated | Loopback bind (`06`), `--api-key-file` auth (`04`), restrictive CORS (`08`). Untrusted for tool policy; `Host` validation `NOT VERIFIED`. |
| **Cloud Provider Integration (`DESIGN TARGET`)** | `NOT BUILT` | TLS transport, payload minimization, cost/budget gate, duplicate suppression (`SEC-SC-24`). |

---

## 7. Unresolved Design Decisions & Technical Dependencies

### 7.1 Technical Dependencies (`BLOCKED BY DEPENDENCY`)
1. `App\src-tauri` does not exist; Tauri v2 WebView2 production origin string and `connect-src` behavior are `NOT RUNTIME-VERIFIED`.
2. `llama-server.exe` (`b12864`) support for inherited listening socket handles, strict `Host`-header rejection, `/shutdown` endpoint, and startup-only vs. continuous `--api-key-file` reads is `NOT VERIFIED`.
3. Windows 10 Win32 JobObject handle inheritance and `GetExtendedTcpTable` PID-port checks are `NOT TESTED` in Rust Core.

### 7.2 Policy Decisions Requiring Explicit User Input (`REQUIRES USER DECISION`)
1. **SQLite Checkpoint Authenticity & Anti-Rollback Tier (`SEC-SC-19-PROPOSED`):** `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`. User decision required between Opt 1 (corruption/crash consistency only), Opt 2 (DPAPI-HMAC against Class 2 external tampering with explicit Class 3 same-user exclusion), or Opt 3 (TPM feasibility investigation).
2. **Cloud Image-Gen Numeric Spending Limits (`SEC-SC-24-PROPOSED`):** Exact per-operation, daily, and monthly spending caps and cooldown thresholds.
3. **Log Retention & Storage Caps (`SEC-SC-25-PROPOSED`):** Exact log retention duration (days) and maximum disk quota (MiB).
4. **EventRouter Deferred Queue Limits (`SEC-SC-20-PROPOSED`):** Maximum deferred queue depth and event expiry TTL across Alternative B unloads.
