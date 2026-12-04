# WP-5B-01: USER DECISION EVIDENCE REGISTER — `DEC-5B-03` & `DEC-5B-05`

- **Document ID:** `P5-GATE0-BRIEF-002`
- **Project:** KAATYA / AI Command Centre
- **Date:** `2026-12-04`
- **Baseline Commit:** `597c42364bf1f0e1ee5d7bd687773594a6882c40` (`main`)

---

## 1. Epistemic Classification: Verified Facts vs. Documented Assumptions vs. Unknowns

| Category | Item | Basis / Source |
|---|---|---|
| **Verified Fact (`OBSERVED`)** | Host environment is Windows 10 x64 Build 19045, Intel Core i3-6100T (2C/4T), `16 GB` DDR4-2133, Intel HD 530 (`0` VRAM), `150.00 GiB` HDD (`A:`). | `PHASE_1_COORDINATOR_AND_RESOURCE_MANAGER_SPEC.md` Sec 3.1 |
| **Verified Fact (`OBSERVED`)** | `App\src-tauri` does not exist (`APP_SRC_TAURI_EXISTS=False`), `RUNNING_AI_PROCS=0`, and all `26` security controls remain `NOT IMPLEMENTED / NOT TESTED`. | `GATE_0_READINESS_AUDIT_REPORT.md` & live workspace check |
| **Verified Fact (`OBSERVED`)** | `llama-server.exe` (`b12864` `--help`) supports `--api-key-file FNAME` (`LLAMA_ARG_API_KEY_FILE`). | `P5-MP4BB-003` Sec 1 |
| **Documented Assumption / Design Target** | `%LOCALAPPDATA%\KAATYA\run\` and `%LOCALAPPDATA%\KAATYA\logs\` will host temporary key files and rotated logs under `PROTECTED_DACL_SECURITY_INFORMATION`. | `P5-SEC-REM-001` Sec 5.4, 5.7 |
| **Documented Assumption / Design Target** | Unified Rust Core redaction pipeline wraps both Rust logs and captured sidecar `stdout`/`stderr`, separating security audit events (`SCR-11`) from operational diagnostics. | `P5-SEC-REM-001` Sec 5.7 (`SEC-SC-25-PROPOSED`) |
| **Unknown (`UNVERIFIED`)** | Exact Win10 Build 19045 behavior of `SetNamedSecurityInfoW` / `GetNamedSecurityInfoW` in Rust Core and whether any Windows backup/antivirus hook interacts with Option A vs B vs C (`DEP-5B-03`). | `GATE_0_USER_DECISIONS_AND_BLOCKERS.md` (`DEP-5B-03`) |
| **Unknown (`UNVERIFIED`)** | Whether `llama-server.exe` (`b12864`) reads `--api-key-file` once at startup or continuously (`DEP-5B-02`), affecting minimum key-file lifetime on disk. | `GATE_0_USER_DECISIONS_AND_BLOCKERS.md` (`DEP-5B-02`) |
| **Unknown (`UNVERIFIED`)** | Windows 10 log-rotation atomicity under open handles, concurrent writers, sidecar `stdout`/`stderr` streams, antivirus/filter interference, and interrupted-rotation recovery, plus actual crash/power-loss durability of flushed log data. | `WP5B01_USER_DECISION_BRIEF.md` Sec 2.1 |
| **User-Approved Design Decision** | `DEC-5B-03` approved: `90 days` retention, `25 MiB` max file, `500 MiB` total (`400 MiB` operational + `100 MiB` security audit reserve). Does NOT authorize implementation. | `MP5B_USER_DECISIONS_AND_DEPENDENCY_REGISTER.md` |
| **User-Approved Design Decision** | `DEC-5B-05` approved: `Option C` (Current user + `SYSTEM` + `Administrators`, protected DACL, zero broad-access ACEs). Does NOT authorize implementation. | `MP5B_USER_DECISIONS_AND_DEPENDENCY_REGISTER.md` |
| **User-Approved Design Decision** | `DEC-5B-06 — APPROVED — USER CONFIRMED — DESIGN ONLY`: 6-point policy when the `100 MiB` security audit reserve becomes full (not implemented, tested, or technically proven). | `MP5B_USER_DECISIONS_AND_DEPENDENCY_REGISTER.md` |
| **Unresolved Engineering Details** | Warning thresholds & escalation, mandatory-audit action classification, logger failure & fallback alert, recovery procedure, emergency records & concurrent writes, `90-day` vs `100 MiB` interaction. | `WP5B01_USER_DECISION_BRIEF.md` Sec 2.4 |

---

## 2. Control & Future Verification Traceability

| Decision | Affected Work Package | Original Control(s) | Proposed Control(s) | Future Test IDs (`PLANNED ONLY / NOT EXECUTED`) |
|---|---|---|---|---|
| `DEC-5B-03` (Log retention, rotation & quota — `APPROVED`) | `WP-5B-01` | `SEC-SC-15` | `SEC-SC-25-PROPOSED` | `SEC-TEST-G02`, `SEC-TEST-G03` |
| `DEC-5B-05` (DACL Option C — `APPROVED`) | `WP-5B-01` | `SEC-SC-04`, `SEC-SC-15` | `SEC-SC-22-PROPOSED`, `SEC-SC-25-PROPOSED` | `SEC-TEST-D01`, `SEC-TEST-D02`, `SEC-TEST-G01` |
| `DEC-5B-06` (`100 MiB` audit-reserve exhaustion — `APPROVED — DESIGN ONLY`) | `WP-5B-01` | `SEC-SC-15` | `SEC-SC-25-PROPOSED` | `SEC-TEST-G03` |

*Note:* `SEC-TEST-D03`, `SEC-TEST-D04`, and `SEC-TEST-D05` also reside in `WP-5B-01` for normal exit cleanup, parent-crash JobObject cleanup, and simulated-reboot orphan sweep, preserving the invariant that overwrite-before-delete is **best-effort cleanup only** and does not guarantee physical erasure on SSDs/NTFS/snapshots.

---

## 3. Cross-Check Summary (Section 6 Compliance)

1. **Independence from Model & Memory Decisions:** Confirmed — `DEC-5B-03` and `DEC-5B-05` do not depend on `UD-MP4B-003` (Coordinator model) or `UD-MP4B-002` (numeric memory reserve).
2. **No Implementation Authorization:** Confirmed — `DEC-5B-03`, `DEC-5B-05` (`Option C`), and `DEC-5B-06` are recorded as `APPROVED — USER CONFIRMED — DESIGN ONLY`; Gate 0 remains `NOT PASSED — AWAITING EXPLICIT USER IMPLEMENTATION AUTHORIZATION`; and `WP-5B-01` remains `NOT STARTED / NOT AUTHORIZED`.
3. **Strict Principal Boundary (`Option C`):** Confirmed — `SYSTEM` and `Administrators` are included per user-approved `Option C`, with zero ACEs for broad principals and no broadening beyond approved principals without a new decision.
4. **No Hard Disk-Exhaustion Guarantee:** Confirmed — `DEC-5B-03` caps KAATYA's own log directory only and cannot prevent disk exhaustion from external OS/application activity.
5. **Conflicts / Missing Evidence:** No contradictions found across `gate_0_readiness/`, `mp5b_planning/`, `security_remediation_design/`, or `mp5a_security_closeout/`. Missing runtime evidence (`DEP-5B-02`, `DEP-5B-03`) is explicitly marked `UNVERIFIED` above.
