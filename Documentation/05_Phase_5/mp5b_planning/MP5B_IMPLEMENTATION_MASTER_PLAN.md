# MP-5B IMPLEMENTATION MASTER PLAN — AI COMMAND CENTRE (KAATYA)

- **Document ID:** `P5-MP5B-PLAN-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Notice:** **DOCUMENTATION-ONLY PLANNING — NO IMPLEMENTATION AUTHORIZED.**
- **Authoritative Baseline:**
  - MP-5A closeout commit: `becc5a2b53d03ca4b0bf0808bbd304df1f3a3d32` (`Documentation/05_Phase_5/mp5a_security_closeout/`)
  - MP-5A remediation design commit: `f5ccd5083e59c8deec5aadae15d1459ba986e9e6` (`Documentation/05_Phase_5/security_remediation_design/`)
  - MP-5A security plan review commit: `af4188365978c7a437dd2207057b3bbf468635aa` (`Documentation/05_Phase_5/security_plan_review/`)

---

## 1. Governance Status & Preserved User Decisions

| Area | Authoritative Status |
|---|---|
| MP-5A security documentation | `CLOSED / ACCEPTED WITH LISTED OBSERVATION` |
| Original `SEC-SC-01` through `SEC-SC-15` | `NOT IMPLEMENTED / NOT TESTED` |
| Proposed `SEC-SC-16-PROPOSED` through `SEC-SC-26-PROPOSED` | `PROPOSED / NOT IMPLEMENTED / NOT TESTED` |
| Security implementation | `NOT AUTHORIZED` |
| MP-5B implementation | `NOT STARTED / NOT AUTHORIZED` |
| Coordinator lifecycle validation | `OUTSTANDING` |
| Numeric memory reserve | `NOT APPROVED` |
| Final Coordinator model | `NOT SELECTED` |
| SQLite anti-rollback guarantee | `NOT ESTABLISHED` (`ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`) |
| Future security verification tests (`SEC-TEST-A01`–`H03`) | `PLANNED ONLY / NOT EXECUTED` |

**Preserved User Decisions (`UD-MP4B-001`–`UD-MP4B-005`):**
1. **`UD-MP4B-001` (Coordinator residency):** Alternative B decided (unload/switch off main Coordinator for heavy tasks and restart afterward); lifecycle validation remains outstanding.
2. **`UD-MP4B-002` (Memory reserve):** Test first, then determine a safe limit; no numeric reserve approved.
3. **`UD-MP4B-003` (Coordinator model):** All three candidates tested (`Qwen3-1.7B-Q4_K_M`, `SmolLM2-1.7B-Instruct-Q4_K_M`, `qwen2.5-1.5b-instruct-q4_k_m`); final model selection remains the user's choice.
4. **`UD-MP4B-004` (Security):** Review the security plan, then build; review and remediation design completed, implementation requires separate explicit authorization.
5. **`UD-MP4B-005` (Image generation):** Hybrid direction (online-first, local later); this is not implementation authorization.

---

## 2. Hardware & Performance Constraints (`A:\MASTER AI` Profile)

Any future authorized MP-5B implementation must respect the verified host hardware profile:
- **OS:** Windows 10 x64, Build 19045 | **CPU:** Intel Core i3-6100T (2 cores / 4 threads)
- **RAM:** 16 GB DDR4 @ 2133 MT/s | **GPU:** Intel HD Graphics 530 (0 dedicated VRAM) | **Storage:** HDD-based working environment

**Conservative Engineering Constraints for MP-5B:**
- Avoid parallel heavy workloads (strict sequential `1` Coordinator or `1` heavy worker per `UD-MP4B-001`).
- Avoid unnecessary background polling (prefer event-driven Win32 waits / bounded startup checks).
- Enforce bounded queues and explicit timeouts (`EventRouter`, sidecar startup/shutdown, log rotation).
- Account for HDD cold-load latency and memory pressure during Coordinator unload/reload; do not approve a numeric memory reserve or select a Coordinator model here.
- Avoid heavyweight security infrastructure (e.g., external daemons/brokers) without explicit justification.
- Distinguish design estimates from measured results (`UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED`).

---

## 3. Sequenced Implementation Roadmap (`WP-5B-01` – `WP-5B-07`)

Dependency analysis dictates building from foundational OS/secret/logging primitives upward to filesystem handles, process/network containment, tool authorization, Alternative B lifecycle, Tauri v2 IPC/WebView2, and finally cloud image generation:

```text
WP-5B-01 (Secrets, DACLs & Redacted Logging)
   ├──> WP-5B-02 (Handle-Based FS & Reparse-Point Layer)
   │       ├──> WP-5B-03 (Process Containment, Loopback, Host/CORS & CLI)
   │       └──> WP-5B-04 (Model Isolation, Tool Allowlist & OS/FS Auth Gate)
   │               └──> WP-5B-05 (Alt B Lifecycle, SQLite Checkpoints & EventRouter)
   │                       └──> WP-5B-06 (Tauri v2 IPC, WebView2 CSP & Origins)
   │                               └──> WP-5B-07 (Hybrid Cloud Image Gen & Budget Gate)
```

### `WP-5B-01` — Core Secret Lifecycle, Protected Windows DACLs & Unified Logging Foundation
- **Scope & Controls:** `SEC-SC-03`, `SEC-SC-04`, `SEC-SC-15`, `SEC-SC-22-PROPOSED`, `SEC-SC-25-PROPOSED` (`SPR-F04`, `SPR-F07`).
- **Sequencing Rationale:** Every downstream package requires CSPRNG bearer-key generation (`BCryptGenRandom`), protected non-inherited Windows DACLs (`%LOCALAPPDATA%\KAATYA\run\` and `logs\`), unified Rust + sidecar `stdout`/`stderr` redaction, CRLF/ANSI sanitization, and startup orphan key-file sweeps.
- **Prerequisites:** Gate 0 (Category 1 Global Authorization); `DEC-5B-03` (`APPROVED — USER CONFIRMED — DESIGN ONLY`: `90` days, `25 MiB` max file, `500 MiB` total = `400 MiB` operational + `100 MiB` security audit reserve); `DEC-5B-05` (`APPROVED — USER CONFIRMED — DESIGN ONLY: Option C` — Current user + `SYSTEM` + `Administrators`, protected DACL); `DEC-5B-06` (`APPROVED — USER CONFIRMED — DESIGN ONLY` 6-point safeguards); `G2-DEC-01`–`07` (`USER APPROVED — DESIGN POLICY ONLY`); **`WP-5B-01`-scoped Gate 1 evidence closure (`CLOSED — ACCEPTED WITH OBSERVATION` at `62876853`, no rerun):** `DEP-5B-02` `--api-key-file` (`READ_ONCE_AT_STARTUP` in `b12864` router mode) and `DEP-5B-03` `dacl_option_c`, `MoveFileExW`, API-level `FlushFileBuffers` (with `OBS-G1-01`). Remaining `DEP-5B-02`/`03` subcomponents belong to `WP-5B-02`, `WP-5B-03`, and `WP-5B-05` (`UNVERIFIED`). *(Does NOT require `UD-MP4B-003` final Coordinator model or `UD-MP4B-002` numeric memory reserve.)*
- **Expected Subsystems Affected (Future):** Rust Core `security/csprng`, `security/dacl`, `security/keyfile`, `logging/redactor`.
- **Risks & Interactions:** DACL policy (`DEC-5B-05` Option C) permits Current user + `SYSTEM` + `Administrators` with inheritance disabled and zero broad-access ACEs; do not broaden beyond these approved principals without a new decision. Best-effort unlink/delete + orphan cleanup only (no physical SSD/NTFS erasure claim). **`OBS-G1-01` (Production ACE-Parser Hardening Observation):** Future `WP-5B-01` production code must validate `ACE_HEADER.AceType`, `ACE_HEADER.AceSize`, bounds/SID structure, malformed/unsupported ACE rejection, and exact Option C semantics; documenting `OBS-G1-01` does **not** mean the production parser has been implemented or tested. Proposed engineering mechanics (e.g., synthetic `AuditCapacityRestored` write) and `WP-5B-01` Gate 2 controlled pre-implementation readiness (rollback/recovery review) remain outstanding, and `WP-5B-01` remains **`NOT AUTHORIZED`**.
- **Acceptance Criteria & Tests:** `SEC-TEST-D01`–`D05`, `SEC-TEST-G01`–`G03` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Fail closed (abort launch, delete empty key file) on ACL verification error; startup orphan sweep removes stale `*.key` files safely without touching unrelated files.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `WP-5B-01`-scoped Gate 1 evidence closure (`CLOSED — ACCEPTED WITH OBSERVATION`; not overall Gate 1 passage) + `WP-5B-01` Gate 2 pre-implementation readiness review + separate explicit `WP-5B-01` implementation authorization *(Gate 3 runtime verification and Gate 4 final acceptance remain downstream)*.

### `WP-5B-02` — Handle-Based Filesystem & Reparse-Point Security Layer
- **Scope & Controls:** `SEC-SC-11`, `SEC-SC-23-PROPOSED` (`SPR-F05`).
- **Sequencing Rationale:** Both sidecar model loading (`WP-5B-03`) and model tool execution (`WP-5B-04`) depend on handle-based path validation (`FILE_FLAG_OPEN_REPARSE_POINT`, `GetFileInformationByHandleEx`), `\\?\`/UNC/ADS rejection, and `Models\` read-only ACL enforcement.
- **Prerequisites:** Gate 0 (Global) + `WP-5B-01` audit logging sink + Windows 10 Build 19045 `FILE_FLAG_OPEN_REPARSE_POINT` / handle APIs (`DEP-5B-03`). *(Does NOT require `UD-MP4B-003` or `UD-MP4B-002`.)*
- **Expected Subsystems Affected (Future):** Rust Core `fs/path_guard`, `fs/handle_io`.
- **Risks & Interactions:** Residual TOCTOU window remains on `llama-server.exe -m <path>` string handoff (mitigated by read-only `Models\` ACLs).
- **Acceptance Criteria & Tests:** `SEC-TEST-E01`–`E04` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Close open handle immediately and abort I/O on any reparse-point or object-identity mismatch.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `WP-5B-02` package-specific Gate 1 dependency validation (`DEP-5B-03` `FILE_FLAG_OPEN_REPARSE_POINT`: `UNVERIFIED`) + `WP-5B-02` Gate 2 pre-implementation readiness + separate explicit `WP-5B-02` implementation authorization *(Gate 3/Gate 4 remain downstream)*.

### `WP-5B-03` — Process Containment, Loopback Network, `Host`/Origin & One-Shot CLI Boundary
- **Scope & Controls:** `SEC-SC-05`, `SEC-SC-06`, `SEC-SC-07`, `SEC-SC-08`, `SEC-SC-12`, `SEC-SC-13`, `SEC-SC-21-PROPOSED` (`SPR-F03`, partial `SPR-F01`).
- **Sequencing Rationale:** Establishes Win32 JobObject (`KILL_ON_JOB_CLOSE`), arg-array `Command::new` spawning (never `cmd /c`), `127.0.0.1` loopback bind, `GetExtendedTcpTable` socket-to-PID verification, Layer 1 `Host`-header allowlisting (via sidecar or Rust loopback reverse proxy), restrictive CORS (`--no-cors-credentials`, zero `*`), and non-networked `whisper-cli.exe` stdio/file execution.
- **Prerequisites:** Gate 0 (Global) + `WP-5B-01`, `WP-5B-02`; `llama-server.exe` (`b12864`) socket-inheritance & `Host` validation check (`DEP-5B-02`, `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED`); Windows 10 Build 19045 Win32 JobObject & `GetExtendedTcpTable` APIs (`DEP-5B-03`). *(Does NOT require `UD-MP4B-003` or `UD-MP4B-002`.)*
- **Expected Subsystems Affected (Future):** Rust Core `supervisor/job_object`, `supervisor/spawn`, `network/loopback_guard` (and optional loopback proxy).
- **Risks & Interactions:** Layer 1 raw `Host` checks do not alone prove browser DNS-rebinding immunity (Layers 2/3 verified with `WP-5B-06`).
- **Acceptance Criteria & Tests:** `SEC-TEST-C01`–`C05` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Terminate child immediately via JobObject on bind/PID mismatch, discard key, transition to `Failed`/`Unloaded`.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `WP-5B-03` package-specific Gate 1 dependency validation (`DEP-5B-02` socket/`Host`, `DEP-5B-03` JobObject/`GetExtendedTcpTable`: `UNVERIFIED`) + `WP-5B-03` Gate 2 pre-implementation readiness + separate explicit `WP-5B-03` implementation authorization *(Gate 3/Gate 4 remain downstream)*.

### `WP-5B-04` — Model-Output Isolation, Tool Allowlisting & Destructive OS/FS Authorization Gate
- **Scope & Controls:** `SEC-SC-16-PROPOSED`, `SEC-SC-17-PROPOSED` (clarifying `SEC-SC-11`, `12`) (`SPR-F01`).
- **Sequencing Rationale:** Built directly atop `WP-5B-01` (audit log) and `WP-5B-02` (handle-based paths). Treats all model output as untrusted (`0/18` MP-5A-R refusal baseline), enforces strict JSON schema validation (unknown/duplicate keys, bounds, encodings, nested smuggling), and gates destructive operations outside `Models\` with categorized policies and non-model-forged `(task_id, args_hash)` UI confirmation tokens.
- **Prerequisites:** Gate 0 (Global) + `WP-5B-01`, `WP-5B-02`. *(Does NOT require `UD-MP4B-003` or `UD-MP4B-002`.)*
- **Expected Subsystems Affected (Future):** Rust Core `tools/registry`, `tools/schema_validator`, `tools/auth_gate`.
- **Risks & Interactions:** Must be active before any tool execution or Alternative B drain (`WP-5B-05`) is wired.
- **Acceptance Criteria & Tests:** `SEC-TEST-A01`–`A05` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Fail closed on any schema/policy/token error; zero partial writes/deletes; emit redacted `SCR-11` audit record.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `WP-5B-01`/`02` prerequisites + `WP-5B-04` Gate 2 pre-implementation readiness + separate explicit `WP-5B-04` implementation authorization *(Gate 3/Gate 4 remain downstream)*.

### `WP-5B-05` — Alternative B Coordinator Lifecycle, SQLite Checkpoints & `EventRouter` Security
- **Scope & Controls:** `SEC-SC-14`, `SEC-SC-18-PROPOSED`, `SEC-SC-19-PROPOSED`, `SEC-SC-20-PROPOSED` (reconciling `SEC-SC-01`, `03`, `04`, `13`) (`SPR-F02`).
- **Sequencing Rationale:** Integrates `WP-5B-01` (key rotation per reload), `WP-5B-03` (verified termination `GetExitCodeProcess != 259`), and `WP-5B-04` (safe tool-transaction drain) into the 12-step Alternative B lifecycle (`UD-MP4B-001`), atomic SQLite WAL checkpoints, and `EventRouter` generation fencing/idempotency/expiry.
- **Prerequisites:** Gate 0 (Global) + `WP-5B-01`, `WP-5B-03`, `WP-5B-04`; User decisions `DEC-5B-01` (SQLite trust-anchor tier) & `DEC-5B-04` (`EventRouter` queue depth/TTL); `b12864` `/shutdown` capability check (`DEP-5B-02`). Lifecycle-dependent acceptance requires Alternative B lifecycle validation (`UD-MP4B-001` — `OUTSTANDING`).
- **Expected Subsystems Affected (Future):** Rust Core `lifecycle/alt_b_sm`, `storage/sqlite_checkpoint`, `events/event_router`.
- **Risks & Interactions:** `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`. A counter stored only inside SQLite is rolled back with SQLite, and a DPAPI-protected HMAC key alone does not establish rollback resistance against same-user compromise. HDD reload latency (`~10–35s` estimated) requires single-flight locking and responsive cancellation.
- **Acceptance Criteria & Tests:** `SEC-TEST-B01`–`B06` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Uncommitted SQLite transactions roll back automatically; worker crash still restores `G+1` Coordinator cleanly; failed restart surfaces recovery banner without losing valid checkpoint.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `DEC-5B-01` + `DEC-5B-04` + `WP-5B-05` package-specific Gate 1 dependency validation (`DEP-5B-02` `/shutdown`, `DEP-5B-04` if Opt 3: `UNVERIFIED`) + `WP-5B-05` Gate 2 pre-implementation readiness + separate explicit `WP-5B-05` implementation authorization *(Gate 3/Gate 4 and `UD-MP4B-001` Alt B lifecycle validation remain downstream)*.

### `WP-5B-06` — Tauri v2 IPC, WebView2 CSP, Navigation & Origin Security
- **Scope & Controls:** `SEC-SC-01`, `SEC-SC-02`, `SEC-SC-09`, `SEC-SC-10`, `SEC-SC-26-PROPOSED` (`SPR-F08`, Layer 2/3 of `SPR-F03`).
- **Sequencing Rationale:** Requires creating `App\src-tauri` (currently `APP_SRC_TAURI_EXISTS=False`) and pinning the Vite dev port in `App\vite.config.ts`. Exposes least-privilege `capabilities/*.json` (excluding `fs:*`/`shell:*`), enforces WebView2 CSP (`default-src 'self'`, `connect-src` blocking direct sidecar HTTP), locks navigation, separates dev/prod origins, and wires sanitized IPC errors.
- **Prerequisites:** `WP-5B-01`–`WP-5B-05` Rust Core APIs; Tauri v2 scaffold creation.
- **Expected Subsystems Affected (Future):** `App\src-tauri\tauri.conf.json`, `capabilities/*.json`, Rust IPC handlers, `App\vite.config.ts`.
- **Risks & Interactions:** Exact Windows 10 WebView2 production origin (`tauri.localhost` vs `tauri://localhost`) is `UNVERIFIED — FUTURE AUTHORIZED VALIDATION REQUIRED`.
- **Acceptance Criteria & Tests:** `SEC-TEST-H01`–`H03` + Layer 2/3 `SEC-TEST-C03`, `C04` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Reject unauthorized window/origin IPC fail-closed; restore prior `App\` build if Tauri scaffold fails verification.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `WP-5B-06` package-specific Gate 1 dependency validation (`DEP-5B-01` `App\src-tauri`, `DEP-5B-05` Vite port: `UNVERIFIED`) + `WP-5B-06` Gate 2 pre-implementation readiness + separate explicit `WP-5B-06` implementation authorization *(Gate 3/Gate 4 remain downstream)*.

### `WP-5B-07` — Hybrid Cloud Image-Generation Security & Spending Controls
- **Scope & Controls:** `SEC-SC-24-PROPOSED` (`SPR-F06`, `UD-MP4B-005`, `SEC-002`).
- **Sequencing Rationale:** Sits last because it depends on `WP-5B-01` (DACLs/redaction), `WP-5B-04` (confirmation-token gate), `WP-5B-05` (SQLite budget ledger), and `WP-5B-06` (UI consent/disclosure modal). Implements user-scoped DPAPI credential storage, EXIF/path stripping, duplicate suppression, and fail-closed budget enforcement. Local diffusion (`stable-diffusion.cpp`) remains out-of-scope for MP-5B.
- **Prerequisites:** `WP-5B-01`, `WP-5B-04`, `WP-5B-05`, `WP-5B-06`; User decision `DEC-5B-02` (spending policy & thresholds). *(Unrelated packages `WP-5B-01`–`06` are NOT blocked by `DEC-5B-02`, while `WP-5B-07` itself remains blocked until `DEC-5B-02` is resolved.)*
- **Expected Subsystems Affected (Future):** Rust Core `cloud/dpapi_store`, `cloud/image_client`, `cloud/budget_ledger`, UI `SCR-10` / consent modal.
- **Risks & Interactions:** Per-operation user approval enforces a local consent boundary, and a SQLite local budget ledger provides accounting and best-effort budget enforcement only—**never a guaranteed hard spending cap while SQLite rollback resistance is unresolved** (restoring an older ledger snapshot resets local counters, and provider billing/reporting delays or timeout uncertainty can exceed local estimates). A hard provider-side cap requires a verified provider-side enforcement mechanism. DPAPI does not stop same-user malware.
- **Acceptance Criteria & Tests:** `SEC-TEST-F01`–`F04` (`PLANNED ONLY / NOT EXECUTED`).
- **Rollback / Recovery:** Abort before network I/O on missing confirmation, missing DPAPI key, or ledger corruption/unavailability; never fall back silently to unvalidated local FLUX.2.
- **Authorization Gate:** Requires Gate 0 (Category 1 Global) + `DEC-5B-02` + `WP-5B-01`/`04`/`05`/`06` + `WP-5B-07` Gate 2 pre-implementation readiness + separate explicit `WP-5B-07` implementation authorization *(Gate 3/Gate 4 remain downstream; `DEP-5B-06` local FLUX.2 `OUT OF SCOPE`)*.

---

## 4. Future Documentation Maintenance Item (Non-Code)
- **`DOC-MAINT-01`:** In a future controlled revision, update `Documentation\05_Phase_5\security_remediation_design\MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` line 76 (`T-06`, `Prevention` cell) to replace the shorthand `owner DACL` and `zero/delete + boot sweep` with `protected non-inherited DACL` and `best-effort unlink/delete + orphan boot sweep`, matching Section 5.4. Do **not** alter the accepted MP-5A closeout package during this planning stage.
