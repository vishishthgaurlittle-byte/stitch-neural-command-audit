# PROPOSED GATE 0 GLOBAL IMPLEMENTATION AUTHORIZATION — KAATYA PHASE 5B

- **Document ID:** `P5-GATE0-PROP-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Repository / Branch:** `vishishthgaurlittle-byte/stitch-neural-command-audit` (`main`)
- **Authoritative Baseline:** `b75c0c48c9d29cbe37ea6ef7a355975ed8ac87ac`
- **Proposal Status:** **`NOT APPROVED — AWAITING EXPLICIT USER REVIEW AND SIGN-OFF`**
- **Gate 0 Status:** **`NOT PASSED — AWAITING EXPLICIT USER IMPLEMENTATION AUTHORIZATION`**

---

## 1. Executive Summary

This document presents a **proposed, user-reviewable Gate 0 Global Implementation Authorization** for KAATYA Phase 5B. It is a **documentation and planning proposal only**—it does **not** authorize implementation, testing, or runtime probes.

**Key Recommendation — Conservative Initial Scope (`WP-5B-01` + Validation-Only Gate 1 Prerequisites):**
- All three user design decisions required for `WP-5B-01` (`DEC-5B-03`, `DEC-5B-05` Option C, and `DEC-5B-06`) are now **`APPROVED — USER CONFIRMED — DESIGN ONLY`**.
- However, **`WP-5B-01` is NOT implementation-ready today**. Before any `WP-5B-01` code is written, Gate 1 must first: (1) run **validation-only** probes for `DEP-5B-02` (`llama-server.exe` `b12864` `--api-key-file` read timing) and `DEP-5B-03` (Windows 10 Build 19045 DACL / `SetNamedSecurityInfoW` / atomic rotation / crash durability APIs), and (2) finalize the six unresolved `DEC-5B-06` engineering specifications.
- `WP-5B-05`, `WP-5B-06`, and `WP-5B-07` are **explicitly excluded** from this initial scope due to unresolved user decisions and missing architectural prerequisites.

---

## 2. Preserved Governance Baseline (`DESIGN ONLY` vs. `UNRESOLVED`)

- **Approved Design Decisions Only (Do Not Authorize Implementation):**
  - `DEC-5B-03`: `90 days` retention, `25 MiB` max file, `500 MiB` total (`400 MiB` operational + `100 MiB` security audit reserve).
  - `DEC-5B-05`: DACL `Option C` (Current KAATYA user, `SYSTEM`, `Administrators` permitted; protected DACL, inheritance disabled, explicit ACEs only, zero broad-access ACEs).
  - `DEC-5B-06`: Approved 6-point security-audit-reserve exhaustion policy (`100 MiB` reserve full).
- **Unresolved Decisions & Dependencies Preserved:**
  - Open Decisions: `DEC-5B-01` (SQLite anti-rollback), `DEC-5B-02` (cloud spending policy), `DEC-5B-04` (`EventRouter` queue depth/TTL), `DEC-5B-06` engineering details, `UD-MP4B-002` (numeric memory reserve `NOT APPROVED`), `UD-MP4B-003` (final Coordinator model `NOT SELECTED`), `UD-MP4B-001` (Alt B lifecycle validation `OUTSTANDING`).
  - Technical Dependencies: `DEP-5B-01` (`BLOCKED`/`UNVERIFIED`), `DEP-5B-02`–`05` (`UNVERIFIED`), `DEP-5B-06` (`OUT OF SCOPE`).

---

## 3. Proposed Initial Scope: Included vs. Excluded Work Packages

### 3.1 Proposed Included Scope (Sequential, Gated)
1. **Validation-Only Gate 1 Pre-Checks (No Production Security Control Deployment Yet):**
   - `DEP-5B-02` probe: Verify `llama-server.exe` (`b12864`) `--api-key-file` read timing (startup-only vs. continuous).
   - `DEP-5B-03` probe: Verify Windows 10 Build 19045 Rust Win32 APIs (`SetNamedSecurityInfoW` / `GetNamedSecurityInfoW` Option C DACL, `PROTECTED_DACL_SECURITY_INFORMATION`, atomic file rename under open handles/antivirus, and `FlushFileBuffers` behavior).
   - `DEC-5B-06` engineering specification (documentation): Define warning thresholds/escalation, mandatory-audit action classification, logger failure/fallback alert, recovery procedure, emergency records & concurrent writes, and `90-day` vs. `100 MiB` interaction.
2. **Initial Implementation Target (`WP-5B-01` — Secrets, DACLs & Unified Redacted Logging):**
   - *Why suitable first:* All `WP-5B-01` user design decisions (`DEC-5B-03`, `05`, `06`) are approved; `WP-5B-01` is independent of `UD-MP4B-003` (model) and `UD-MP4B-002` (memory reserve); and every downstream package (`WP-5B-02`–`07`) depends on its CSPRNG, DACLs, and redacted audit logging.
   - *Condition:* `WP-5B-01` implementation may start **only after** Gate 1 probes + `DEC-5B-06` engineering spec pass Gate 1 and Gate 2.

### 3.2 Explicitly Excluded from Initial Scope
- **`WP-5B-02`, `WP-5B-03`, `WP-5B-04`:** Deferred to subsequent per-package authorization after `WP-5B-01` completes Gate 3/Gate 4 (each remains `NOT STARTED / NOT AUTHORIZED`).
- **`WP-5B-05` (Alt B Lifecycle, SQLite, `EventRouter`):** **Excluded** — blocked by unresolved `DEC-5B-01` (SQLite trust anchor), `DEC-5B-04` (queue depth/TTL), `DEP-5B-02` (`/shutdown`), and `OUTSTANDING` Alt B lifecycle validation.
- **`WP-5B-06` (Tauri IPC, WebView2 CSP, Origins):** **Excluded** — blocked by `DEP-5B-01` (`App\src-tauri` does not exist yet: `APP_SRC_TAURI_EXISTS=False`) and `DEP-5B-05` (`App\vite.config.ts` dev port).
- **`WP-5B-07` (Cloud Image Gen & Spending):** **Excluded** — blocked by unresolved `DEC-5B-02` (cloud spending policy) and upstream `WP-5B-04`/`05`/`06`.
- **Non-MP-5B Items:** `DEP-5B-06` (local FLUX.2 / `stable-diffusion.cpp` `OUT OF SCOPE`), `UD-MP4B-003` (Coordinator model selection), `UD-MP4B-002` (numeric memory reserve).

---

## 4. Permitted & Prohibited File, Directory & Subsystem Boundaries

*(Exact paths reflect currently observed workspace layout; `App\src-tauri` does not exist yet.)*

| Boundary | Exact Permitted Scope (If Gate 0 Is Signed) | Exact Prohibited Scope |
|---|---|---|
| **Source / Code** | Isolated Rust Core security/logging modules for `WP-5B-01` (e.g., under a newly authorized `App\src-tauri\src\security\` or standalone Rust crate `Cargo.toml` approved at Gate 1) + unit/integration test harness for `SEC-TEST-D01`–`D05`, `G01`–`G03`. | `App\src\` (React UI) unless separately authorized; `Models\`; `Runtime_And_Tools\`; closed Phase 0–4 and MP-5A documentation; any Tauri IPC/CSP/cloud/Alt-B code (`WP-5B-02`–`07`). |
| **Runtime Data (Test-Only)** | Isolated test directories under `%LOCALAPPDATA%\KAATYA\run\` and `%LOCALAPPDATA%\KAATYA\logs\` during authorized Gate 1/Gate 3 tests, cleaned up after runs. | Host `C:\Windows\`, `Program Files\`, Windows Registry, Windows Defender/Firewall, Windows Services, system `%TEMP%`, unrelated user directories. |
| **Models & Processes** | Read-only `--help` / `--api-key-file` startup probe of `llama-server.exe` (`b12864`) during authorized Gate 1 `DEP-5B-02` validation only. | Downloading/modifying GGUF models, installing `stable-diffusion.cpp`, running model benchmarks, or changing port/process firewall rules. |

---

## 5. Authoritative Threat Boundaries (`TB-1` – `TB-6`)

Preserved verbatim from `MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` (`P5-SEC-REM-001` Sec 3.1):
1. **`TB-1` (WebView2 UI <-> Tauri IPC / Rust Core):** Untrusted renderer content communicating with privileged Rust Core IPC handlers *(excluded from initial `WP-5B-01` scope)*.
2. **`TB-2` (Model Output <-> Tool Authorization Layer):** Untrusted token/JSON output from any LLM (`0/18` refusal passes in MP-5A-R) crossing into Rust Core validation *(excluded from initial `WP-5B-01` scope)*.
3. **`TB-3` (Rust Core <-> Local Sidecar HTTP/Process):** Privileged Rust Core managing `llama-server.exe` (`b12864`), `whisper-cli.exe` (`1.9.6`), and future heavy workers *(in-scope for `WP-5B-01` key-file & stdio redaction only)*.
4. **`TB-4` (Localhost Network <-> Sidecar Port):** Same-host local processes and browser tabs probing `127.0.0.1` *(excluded from initial `WP-5B-01` scope)*.
5. **`TB-5` (Rust Core / Sidecar <-> Windows NTFS & OS):** Filesystem paths, reparse points, temp secret files (`run\`), logs (`logs\`), and SQLite checkpoints *(in-scope for `WP-5B-01` `run\`/`logs\` DACLs, redaction, and orphan sweep only)*.
6. **`TB-6` (Rust Core <-> Cloud Provider API):** Outbound HTTPS traffic carrying prompts, images, and DPAPI keys *(excluded from initial `WP-5B-01` scope)*.

---

## 6. Proposed Sequence, Validation Gates & Stop Conditions

```text
[Gate 0 User Sign-Off]
   └──> [Gate 1: Validation-Only Probes (DEP-5B-02, DEP-5B-03) + DEC-5B-06 Eng Spec]
           └──> [Gate 2: WP-5B-01 Impl Readiness Review]
                   └──> [WP-5B-01 Implementation (Secrets, Option C DACLs, Redacted Logging)]
                           └──> [Gate 3: Controlled Execution of SEC-TEST-D01..D05 & G01..G03]
                                   └──> [Gate 4: Independent Evidence Review & User Acceptance]
```

- **Package-by-Package Stop Conditions:** Halt immediately and report to the user if:
  1. `DEP-5B-02` shows `llama-server.exe` (`b12864`) re-reads `--api-key-file` continuously in a way incompatible with key-lifetime assumptions, or fails under Option C DACLs.
  2. `DEP-5B-03` reveals unexpected Win10 Build 19045 behavior on `PROTECTED_DACL_SECURITY_INFORMATION`, atomic log rotation under open handles/antivirus, or `FlushFileBuffers` durability.
  3. Any `DEC-5B-06` engineering detail requires a new user risk-tolerance choice (e.g., mandatory-audit action scope or emergency buffer trade-off).
  4. Any change is needed outside the permitted `WP-5B-01` file boundary.
- **Separate Control of Future Validation (`Gate 3`):** Future tests (`SEC-TEST-D01`–`D05`, `G01`–`G03`) are executed **only** after `WP-5B-01` implementation passes Gate 2, following `i3-6100T` / `16 GB` / HDD sequential constraints (no stress-to-failure testing).
- **Decisions Outside Approved Scope:** Any decision outside this scope (`WP-5B-02`–`07`, `DEC-5B-01`, `02`, `04`, `UD-MP4B-002`, `003`, or broadening DACLs beyond Option C) requires **separate explicit user approval**.

---

## 7. Rollback, Backup, Recovery & Failure-Handling Expectations

- **Code/Repo Rollback:** All future `WP-5B-01` code must be isolated in clean commits so it can be reverted without touching `App\src\` or existing documentation.
- **Runtime Failure Handling (`WP-5B-01`):**
  - Fail closed on RNG or DACL verification failure (abort launch, unlink empty key file).
  - Startup orphan sweep removes stale `*.key` files from dead PIDs/prior boots without touching unrelated files; unlink/delete is **best-effort cleanup only** (no physical SSD/NTFS erasure claim).
  - Under `DEC-5B-06`, when the `100 MiB` security audit reserve approaches/reaches capacity, warn visibly, never silently delete audit records, block security-sensitive actions requiring audit records, continue safe ordinary functionality, and surface fallback alerts.

---

## 8. Remaining Blockers Summary

- **For `WP-5B-01`:** Gate 0 sign-off + `DEP-5B-02` probe + `DEP-5B-03` probe + `DEC-5B-06` engineering specification.
- **For `WP-5B-05`–`07`:** `DEC-5B-01`, `DEC-5B-02`, `DEC-5B-04`, `DEP-5B-01`, `DEP-5B-04`, `DEP-5B-05`, and Alt B lifecycle validation.

---

## 9. User Approval Section (Unsigned)

**`NOT APPROVED — AWAITING EXPLICIT USER REVIEW AND SIGN-OFF`**

```text
KAATYA GATE 0 GLOBAL IMPLEMENTATION AUTHORIZATION (UNSIGNED)
- Proposal Reviewed: P5-GATE0-PROP-001 (Baseline: b75c0c48c9d29cbe37ea6ef7a355975ed8ac87ac)
- Scope Authorized:
  [ ] Gate 1 Validation-Only Probes (DEP-5B-02, DEP-5B-03) + DEC-5B-06 Engineering Spec
  [ ] WP-5B-01 Implementation (Subject to Gate 1 & Gate 2 pass)
- Excluded Packages Confirmed Deferred: WP-5B-02, WP-5B-03, WP-5B-04, WP-5B-05, WP-5B-06, WP-5B-07
- User Decision / Signature: ____________________________________________________
- Date / Timestamp: _____________________________________________________________
```
