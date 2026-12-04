# MP-5A SECURITY PLAN INDEPENDENT REVIEW REPORT — AI COMMAND CENTRE (KAATYA)

- **Document ID:** `P5-SEC-REV-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Review Verdict:** **`PASS WITH FINDINGS`** *(The 15-control sidecar security plan provides a solid foundational baseline, **but** 8 findings [`4` High, `3` Medium, `1` Low] must be addressed in detailed design before a future implementation proposal is complete.)*
- **Governance Status:**
  - **`SEC-SC-01 THROUGH SEC-SC-15: NOT IMPLEMENTED / NOT TESTED`**
  - **`SECURITY PLAN REVIEW DOES NOT AUTHORIZE SECURITY IMPLEMENTATION.`**
  - **`MP-5B: NOT STARTED / NOT AUTHORIZED.`**

---

## 1. Authoritative Documents & Workspace Paths Inspected (Read-Only)
1. `Documentation\05_Phase_5\mp4b_final_correction_audit\MP4BB_SECURITY_CONTROL_SPECIFICATION.md` (`P5-MP4BB-003`)
2. `Documentation\05_Phase_5\mp4b_final_acceptance_corrections\MP4BC_SECURITY_CONTROL_TRACEABILITY_MATRIX.csv` (`P5-MP4BC-003`, `15` controls)
3. `Documentation\05_Phase_5\mp5a_decision_integration\MP5A_SECURITY_REVIEW_AND_IMPLEMENTATION_ROADMAP.md` (`P5-MP5A-005`)
4. `Documentation\05_Phase_5\mp5a_decision_integration\MP5A_COORDINATOR_LIFECYCLE_ARCHITECTURE_PROPOSAL.md` (`P5-MP5A-002`)
5. `Documentation\05_Phase_5\mp5a_decision_integration\MP5A_HYBRID_IMAGE_GENERATION_ARCHITECTURE.md` (`P5-MP5A-006`)
6. `Documentation\05_Phase_5\architecture_evaluation\DEC007_DESKTOP_ARCHITECTURE_PROPOSAL.md` (`P5-DEC-007`)
7. `Documentation\01_Product_and_UX\PHASE_1_COORDINATOR_AND_RESOURCE_MANAGER_SPEC.md` (`AGENT-001`, `MODEL-001`, `v2.0.0`)
8. `Documentation\01_Product_and_UX\PHASE_1_DECISION_AND_OPEN_QUESTIONS_REGISTER.md` (`P1-D07`, `DEC-003`, `DEC-005`, `v2.2.0`)
9. `Documentation\05_Phase_5\mp5a_revalidation\final_corrections\MP5AR_FINAL_CORRECTION_AND_RECONCILIATION_REPORT.md` (`P5-MP5AR-FIN-001`)
10. `App\` directory (`App\vite.config.ts`, `App\src-tauri` confirmed absent: `APP_SRC_TAURI_EXISTS=False`).

---

## 2. Review Methodology & Limitations
- **Methodology:** Read-only cross-document audit of all `15` controls (`SEC-SC-01`–`SEC-SC-15`), all `7` required security domains (`A`–`G`), and architectural consistency against `UD-MP4B-001` through `UD-MP4B-005` and MP-5A-R findings.
- **Limitations:** No application runtime, Tauri/Rust backend (`App\src-tauri` does not exist), Windows DACLs, Win32 Job Objects, or `llama-server.exe` runtime network/CORS controls could be tested. All runtime-dependent claims remain `NOT VERIFIED`.

---

## 3. Seven-Domain Readiness Assessment (`A`–`G`)

| Domain | Assessment | Observed Basis & Material Gaps |
|---|---|---|
| **A. Model & Tool Trust Boundary** | `PARTIALLY SPECIFIED` | `P1-D07` & `AGENT-001` L16–22 require independent permission enforcement, and MP-5A-R proved `0/18` refusal passes across all 3 candidates. However, `SEC-SC-01`–`15` cover the *sidecar process* only and lack concrete control IDs for tool-argument schema validation, non-`Models\` filesystem write/delete/bulk-op gating, and model-output-to-tool authorization (`SPR-F01`). |
| **B. Filesystem & Path Security** | `PARTIALLY SPECIFIED` | `SEC-SC-11` specifies `std::fs::canonicalize` + `Models\` prefix + `.gguf`/`.bin` checks, but leaves canonicalize-to-open TOCTOU, `\\?\` UNC normalization, and NTFS reparse-point/hardlink edge cases unresolved (`SPR-F05`), and lacks controls for non-`Models\` user workspace paths (`SPR-F01`). |
| **C. Process & Runtime Containment** | `PARTIALLY SPECIFIED` | `SEC-SC-12` (arg-array `Command::new`), `SEC-SC-13` (Win32 JobObject `KILL_ON_JOB_CLOSE`), and `SEC-SC-14` (shutdown/crash recovery) are documented, but Win32 JobObject behavior is `NOT VERIFIED` (`MP4BC`), `llama-server.exe` has no verified `/shutdown` endpoint, and Alternative B unload/reload key rotation is unspecified (`SPR-F02`). |
| **D. Network & API Security** | `PARTIALLY SPECIFIED` | `SEC-SC-03`, `04`, `06`, `07`, `08`, `10` specify CSPRNG bearer key via `--api-key-file`, `127.0.0.1`, ephemeral port, and CORS override. Gaps: `llama-server.exe` self-binds port -> probe-to-bind TOCTOU (`SPR-F03`), `Host`-header/DNS-rebinding validation missing (`SPR-F03`), dev/prod WebView2 origins `UNVERIFIED` (`SPR-F03`, `SPR-F08`), `--api-key-file` Windows DACL APIs & boot-time cleanup unspecified (`SPR-F04`), and DPAPI cloud credentials (`UD-MP4B-005`) uncovered (`SPR-F06`). |
| **E. Privacy & Sensitive Data** | `PARTIALLY SPECIFIED` | `SEC-SC-15` requires redacting keys/prompts before `SCR-11`/file logging, but omits log file DACL/retention rules and child `llama-server.exe` stdout/stderr scrubbing (`SPR-F07`), and cloud image-gen data minimization lacks control IDs (`SPR-F06`). |
| **F. IPC, Concurrency & Event Integrity** | `PARTIALLY SPECIFIED` | `SEC-SC-01`, `02`, `10` specify exclusive Tauri IPC and window/capability checks (`NOT IMPLEMENTED`), but `MP5A_COORDINATOR_LIFECYCLE_ARCHITECTURE_PROPOSAL.md` (`EventRouter` buffering, SQLite idempotency keys, cancellation during unload/reload) is not yet tied to security-control verification (`SPR-F02`). |
| **G. Recovery & Auditability** | `PARTIALLY SPECIFIED` | `SEC-SC-04`, `13`, `14`, `15` specify fail-closed launch and `SCR-11` logging, but abnormal OS kill/power-loss key-file cleanup (`SPR-F04`) and Alternative B SQLite checkpoint integrity/corruption recovery (`SPR-F02`) remain `UNVERIFIED`. |

---

## 4. Findings Summary by Severity (`8` Findings: `4` High, `3` Medium, `1` Low)
*(Full remediation details in `MP5_SECURITY_REVIEW_REMEDIATION_REGISTER.md`.)*
- **High (`4`):** `SPR-F01` (Model-to-tool authorization & non-`Models\` destructive action gap), `SPR-F02` (Alternative B unload/reload key rotation, SQLite checkpoint integrity, and `EventRouter` replay security gap), `SPR-F03` (Ephemeral port TOCTOU, `Host`-header/DNS-rebinding, and unverified dev/prod WebView2 origins), `SPR-F04` (`--api-key-file` Windows DACL APIs & abnormal-termination/boot-time cleanup unspecified).
- **Medium (`3`):** `SPR-F05` (`SEC-SC-11` canonicalize-to-open TOCTOU & NTFS reparse-point/UNC details), `SPR-F06` (`UD-MP4B-005` hybrid cloud DPAPI & spending-control gap), `SPR-F07` (`SEC-SC-15` log DACLs, retention & child stdout/stderr redaction).
- **Low (`1`):** `SPR-F08` (`App\src-tauri` absent; Tauri v2 IPC/CSP/origin behavior unbuilt and `NOT VERIFIED`).

---

## 5. Architecture Consistency Findings
1. **Alternative B (`UD-MP4B-001`) vs. Sidecar Controls:** `SEC-SC-01`–`15` were authored under the Phase 1 persistent-Coordinator model and do not yet cover Coordinator unload/reload key rotation, SQLite checkpoint integrity, or `EventRouter` replay authorization (`SPR-F02`).
2. **MP-5A-R Safety Result (`0/18` Refusals) vs. Control Scope:** Empirical MP-5A-R evidence confirms no tested Coordinator model can enforce safety; `P1-D07` independent authorization must be promoted into explicit, testable `SEC-*` controls before implementation (`SPR-F01`).
3. **Hybrid Image Gen (`UD-MP4B-005`) vs. `SEC-SC-01`–`15`:** Cloud-first image generation requires DPAPI credential isolation and per-operation spending/privacy gates not yet included in `SEC-SC-01`–`15` (`SPR-F06`).
4. **Preserved Constraints:** Coordinator model remains unselected (`TESTED — USER SELECTION PENDING`), numeric memory reserve remains unapproved, Alternative B remains `NOT VALIDATED`, and all `15` controls remain `NOT IMPLEMENTED / NOT TESTED`.
