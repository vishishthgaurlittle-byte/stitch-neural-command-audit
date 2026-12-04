# PROPOSED GATE 0 GLOBAL AUTHORIZATION — KAATYA PHASE 5B

- **Document ID:** `P5-GATE0-PROP-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Repository / Branch:** `vishishthgaurlittle-byte/stitch-neural-command-audit` (`main`)
- **Authoritative Baseline:** `3493b6d21a480ae2465f8ef82c4de2af72ecf947`
- **Proposal Status:** **`NOT APPROVED — AWAITING EXPLICIT USER REVIEW AND SIGN-OFF`**
- **Gate 0 Status:** **`NOT PASSED — AWAITING EXPLICIT USER AUTHORIZATION`**

---

## 1. Executive Summary

This document presents a **proposed, user-reviewable Gate 0 authorization** for KAATYA Phase 5B. It is a **documentation and planning proposal only**—it does **not** authorize implementation, testing, or runtime probes.

**Key Separation of Authorizations:**
1. **First Proposed Authorization (Gate 1 Validation-Only + `DEC-5B-06` Documentation):**
   - Validation-only Gate 1 probes for `DEP-5B-02` (`llama-server.exe` `b12864` `--api-key-file` read timing) and `DEP-5B-03` (Windows 10 Build 19045 DACL / `SetNamedSecurityInfoW` / atomic file rename / `FlushFileBuffers` APIs).
   - Documentation-only completion of the six unresolved `DEC-5B-06` engineering specifications.
2. **`WP-5B-01` Implementation — Explicitly Excluded from This Authorization:**
   - Although `DEC-5B-03`, `DEC-5B-05` (`Option C`), and `DEC-5B-06` are **`APPROVED — USER CONFIRMED — DESIGN ONLY`**, **`WP-5B-01` implementation is NOT implementation-ready and is EXPLICITLY EXCLUDED** from this proposed authorization.
   - `WP-5B-01` implementation requires: (a) completed Gate 1 validation evidence, (b) a successful Gate 2 readiness review, and (c) a **separate explicit user authorization** specifying its implementation scope.
   - **Approval of Gate 1 validation must never be interpreted as approval to implement `WP-5B-01`.**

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

## 3. Scope Breakdown: Proposed Gate 1 Validation vs. Excluded Implementation

### 3.1 Proposed Scope (`Gate 1 Validation-Only` + `DEC-5B-06` Engineering Spec)
1. **`DEP-5B-02` Validation-Only Probe:** Determine whether `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe` (`b12864`) reads `--api-key-file` once at startup or continuously during operation, using only minimum required loopback HTTP requests (`127.0.0.1:<probe_port>`) to the probe-owned `llama-server.exe` process (a narrow `TB-4` validation exception).
2. **`DEP-5B-03` Validation-Only Probe:** Verify Windows 10 Build 19045 behavior for `SetNamedSecurityInfoW` / `GetNamedSecurityInfoW` (`Option C` DACL with `PROTECTED_DACL_SECURITY_INFORMATION`), atomic file rename under open handles/antivirus, and `FlushFileBuffers` behavior in an isolated disposable probe directory.
3. **`DEC-5B-06` Engineering Specification (Documentation-Only):** Define warning thresholds and escalation behavior, mandatory-audit action classification, logger failure behavior and fallback alert mechanism, recovery procedure after capacity restoration, emergency records and concurrent writes, and `90-day` vs. `100 MiB` interaction.

### 3.2 Explicitly Excluded from This Proposed Authorization
- **`WP-5B-01` Implementation (Secrets, DACLs & Logging):** **Excluded** — requires Gate 1 evidence + Gate 2 readiness review + separate explicit user implementation authorization.
- **`WP-5B-02`, `WP-5B-03`, `WP-5B-04`:** **Excluded** (`NOT STARTED / NOT AUTHORIZED`).
- **`WP-5B-05` (Alt B Lifecycle, SQLite, `EventRouter`):** **Excluded** — blocked by `DEC-5B-01`, `DEC-5B-04`, `DEP-5B-02` (`/shutdown`), and `OUTSTANDING` Alt B lifecycle validation.
- **`WP-5B-06` (Tauri IPC, WebView2 CSP, Origins):** **Excluded** — blocked by `DEP-5B-01` (`App\src-tauri` does not exist: `APP_SRC_TAURI_EXISTS=False`) and `DEP-5B-05` (`App\vite.config.ts` dev port).
- **`WP-5B-07` (Cloud Image Gen & Spending):** **Excluded** — blocked by `DEC-5B-02` and upstream `WP-5B-04`/`05`/`06`.
- **Non-MP-5B Items:** `DEP-5B-06` (`stable-diffusion.cpp` `OUT OF SCOPE`), `UD-MP4B-003` (Coordinator model selection), `UD-MP4B-002` (numeric memory reserve).

---

## 4. Exact Permitted & Prohibited Paths (`A:\MASTER AI` Observed Layout)

### 4.1 Exact Existing Files & Directories Permitted for Gate 1 Validation
- `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe` — **read-only invocation only** for `DEP-5B-02` probe (no binary modification).
- `A:\MASTER AI\Documentation\05_Phase_5\gate_0_readiness\` — read-only reference for Gate 0 baseline.

### 4.2 Exact Proposed New Paths (`NOT YET EXISTING — REQUIRES PATH APPROVAL BEFORE CREATION`)
- `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\` *(NOT YET EXISTING — requires user approval of this exact path before creation)*:
  - `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\DEC5B06_ENGINEERING_SPECIFICATION.md`
  - `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\GATE_1_VALIDATION_REPORT.md`
  - **Probe Implementation Path — User Must Select Exactly One Option in Section 8 (Unselected Alternative Remains Prohibited):**
    - **Python Option:** `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe.py`
    - **Rust Option:**
      - `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\Cargo.toml`
      - `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\Cargo.lock` *(may be generated and modified only if Rust is the user-selected option)*
      - `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\src\main.rs`
      - `A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\target\` *(permitted build-output directory)*
    - **Rust Dependency & Build Restrictions:** No additional Rust source files, build scripts, workspace members, or output directories are permitted. No network dependency downloads are permitted during the authorized probe execution; use only dependencies already available locally (if a required dependency is missing, stop and request separate approval).
  - No additional source files, build outputs, helper scripts, or directories are permitted unless individually listed or separately approved.
- `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\` *(NOT YET EXISTING — requires user approval of this exact disposable path before creation)*:
  - `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\run\` (disposable test key files for `DEP-5B-02` / `DEP-5B-03` DACL checks)
  - `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\logs\` (disposable test log files for `DEP-5B-03` rotation/`FlushFileBuffers` checks)

*Note: If any required probe path above is not approved by the user, the corresponding probe activity is **not yet authorizable**.*

### 4.3 Exact Prohibited Paths, Network Actions & Subsystems
- **Production App Data (Strictly Prohibited):** `%LOCALAPPDATA%\KAATYA\run\`, `%LOCALAPPDATA%\KAATYA\logs\`, `%LOCALAPPDATA%\KAATYA\secrets\`.
- **Network & Loopback Prohibitions:** External network access, LAN binding (`0.0.0.0`), wildcard binding, access to unrelated local services, interaction with production KAATYA processes, and general localhost security testing or production network configuration changes.
- **Frontend & Unbuilt Tauri:** `A:\MASTER AI\App\src\`, `A:\MASTER AI\App\index.html`, `A:\MASTER AI\App\package.json`, `A:\MASTER AI\App\vite.config.ts`, `A:\MASTER AI\App\src-tauri\` (not existing; excluded).
- **Models, Manifests & Runtimes:** `A:\MASTER AI\Models\`, `A:\MASTER AI\Model_Manifests\`, `A:\MASTER AI\AI_COMMAND_CENTRE\`, `A:\MASTER AI\Runtime_And_Tools\Audio_Tools\`, `Image_Tools\`, `LLM_Runtime\`, `Utilities\`, `Voice_Runtime\`, `whisper.cpp\` (and no modification to `llama-server.exe`).
- **Closed Documentation:** `A:\MASTER AI\Documentation\00_Governance\` through `04_QA_and_Operations\`, and closed `mp5a_*`, `security_plan_review\`, `security_remediation_design\`, `mp5b_planning_closeout\`.
- **Windows Host:** `C:\Windows\`, `C:\Program Files\`, Windows Registry, Services, Firewall, Defender, and unrelated user/system processes.

---

## 5. Isolated Validation Side Effects & Rollback Contract

All Gate 1 validation probes (if separately authorized) must obey:
1. **Disposable Data Only:** Use only `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\`; never read, write, or modify production `%LOCALAPPDATA%\KAATYA\run\`, `logs\`, existing secrets, or production log files.
2. **Scoped DACLs Only:** Apply Win32 DACL changes exclusively inside `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\`; never alter system ACLs, registry, services, firewall, or unrelated processes.
3. **Process & File Cleanup:** Track every probe-spawned `llama-server.exe` PID, terminate only probe-owned PIDs (`TerminateProcess` / JobObject close + `GetExitCodeProcess != 259` verification), and delete only probe-created files inside `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\` after capturing evidence.
4. **No Physical Erasure Claim:** Unlink/delete cleanup of disposable probe files is best-effort cleanup only; physical SSD/NTFS erasure is never claimed.
5. **Sequential & Bounded Execution:** Run probes sequentially with bounded timeouts (`i3-6100T` / `16 GB` / HDD profile); **no stress-to-failure testing**.

---

## 6. Authoritative Threat Boundaries (`TB-1` – `TB-6`)

Preserved from `MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` (`P5-SEC-REM-001` Sec 3.1):
1. **`TB-1` (WebView2 UI <-> Tauri IPC / Rust Core):** Untrusted renderer content <-> Rust Core IPC *(excluded)*.
2. **`TB-2` (Model Output <-> Tool Authorization Layer):** Untrusted LLM output <-> Rust Core validation *(excluded)*.
3. **`TB-3` (Process / Probe <-> Local Sidecar):** **Narrow validation exception only** for the standalone Gate 1 probe harness (`gate1_probe.py` or `gate1_probe\`) communicating with its own probe-spawned `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe` (`b12864`) for `DEP-5B-02` `--api-key-file` read-timing validation (paired with the narrow `TB-4` loopback exception to `127.0.0.1:<probe_port>`). **Future Rust Core-to-sidecar production integration, Rust Core implementation, and general sidecar testing remain strictly outside this authorization.**
4. **`TB-4` (Localhost Network <-> Sidecar Port):** **Narrow validation exception only** for `DEP-5B-02` test HTTP requests strictly to `127.0.0.1` on the probe-selected port of the probe-owned `llama-server.exe` process. External network access, LAN/wildcard binding, unrelated local services, production KAATYA processes, general localhost security testing, and production network changes remain **strictly prohibited**.
5. **`TB-5` (Rust Core / Sidecar <-> Windows NTFS & OS):** Filesystem paths, DACLs, temp secrets, logs *(in-scope for `DEP-5B-03` disposable probe under `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\` only)*.
6. **`TB-6` (Rust Core <-> Cloud Provider API):** Outbound HTTPS & DPAPI *(excluded)*.

---

## 7. Proposed Sequence, Stop Conditions & Future Implementation Gate

```text
[Gate 0 User Sign-Off for Gate 1 Validation + DEC-5B-06 Spec ONLY]
   └──> [Gate 1: DEP-5B-02 & DEP-5B-03 Isolated Probes + DEC-5B-06 Eng Spec]
           └──> [Gate 2: WP-5B-01 Readiness Review + Separate User Impl Authorization]
                   └──> [WP-5B-01 Implementation (NOT AUTHORIZED YET)]
```

- **Stop Conditions:** Halt immediately and report if `DEP-5B-02` or `DEP-5B-03` reveals incompatible Windows/sidecar behavior, if `DEC-5B-06` engineering details require a new user risk-tolerance decision, or if any file outside Section 4.1/4.2 would be affected.
- **Decisions Outside Approved Scope:** Any decision outside Sections 3.1/4.1/4.2 (`WP-5B-01`–`07` implementation, `DEC-5B-01`, `02`, `04`, `UD-MP4B-002`, `003`, or broadening DACLs beyond Option C) requires **separate explicit user approval**.

---

## 8. Unsigned User Authorization Form

**`NOT APPROVED — AWAITING EXPLICIT USER REVIEW AND SIGN-OFF`**

```text
KAATYA GATE 0 AUTHORIZATION FORM (UNSIGNED — DO NOT PRE-FILL)

A. Gate 1 validation-only authorization — proposed, not approved:
   [ ] Authorize DEP-5B-02 & DEP-5B-03 isolated probes using ONLY:
       - Read-only binary: A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe (unmodified)
       - Narrow TB-4 exception: HTTP test requests strictly to 127.0.0.1:<probe_port>
         on the probe-owned llama-server.exe process only (no external/LAN/wildcard bind)
       - Approved disposable data directory: %LOCALAPPDATA%\KAATYA_GATE1_PROBE\
       - Approved validation output directory: A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\
       - Select EXACTLY ONE probe implementation path (unselected option remains PROHIBITED):
         [ ] Python: A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe.py
         [ ] Rust:   A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\Cargo.toml,
                     A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\Cargo.lock,
                     A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\src\main.rs,
                     and build output A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe\target\
                     (offline/local dependencies only; no network downloads; no extra files/crates)

B. DEC-5B-06 engineering documentation — proposed, not approved:
   [ ] Authorize documentation-only completion of DEC-5B-06 engineering specifications
       in A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\DEC5B06_ENGINEERING_SPECIFICATION.md

C. WP-5B-01 implementation — EXPLICITLY EXCLUDED from this authorization:
   - Status: NOT AUTHORIZED (requires completed Gate 1 evidence, Gate 2 review,
     and a separate explicit user implementation authorization).

D. All other work packages (WP-5B-02 through WP-5B-07) — EXCLUDED:
   - Status: NOT STARTED / NOT AUTHORIZED.

User Decision / Signature: ____________________________________________________
Date / Timestamp: _____________________________________________________________
```
