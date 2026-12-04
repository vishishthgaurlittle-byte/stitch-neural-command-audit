# GATE 1 VALIDATION REPORT — `DEP-5B-02` & `DEP-5B-03` (HARDENED EVIDENCE)

- **Document ID:** `P5-GATE1-VAL-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Authorizing Baseline:** `a2ffa28a9c6ae8a7da0b5ec4085ea77ed43e301f` (User-authorized Gate 1 validation-only + `DEC-5B-06` documentation)
- **Implementation Status:** **`WP-5B-01` THROUGH `WP-5B-07` IMPLEMENTATION: NOT STARTED / NOT AUTHORIZED.**

---

## 1. Distinction of Evidence Categories

This report separates:
1. **Verified Publication Facts:** Exact file paths, byte counts, and SHA-256 hashes verified against local and GitHub bytes.
2. **Probe Observations:** Raw telemetry emitted by `gate1_probe.py` (`stdout`, `stderr` logs, `icacls` output, Win32 return codes, `GlobalMemoryStatusEx` snapshots).
3. **Script Assertions:** Programmatic checks inside `gate1_probe.py` (HTTP response assertions, `GetAclInformation`/`GetAce` SID/flag assertions, `CreateFileW` handle-validity assertions, `WriteFile` byte-count assertions).
4. **Manually Inspected Evidence:** Reviewed JSON telemetry and `icacls` principal output in this report.
5. **Unverified Behavior & Limitations:** Capabilities outside the tested probe scope (listed explicitly in Section 5).

---

## 2. Environment, Commands & Telemetry (Probe Observations)

- **OS:** Microsoft Windows NT `10.0.19045.0` (Windows 10 Build 19045)
- **Python:** `3.14.7 (tags/v3.14.7:823f032, Aug 5 2026, 10:51:32) [MSC v.1944 64 bit (AMD64)]`
- **Sidecar Binary (Read-Only):** `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe` — `version: 1.1.0-dev (build 12864, commit 2924a0e26)`
- **Disposable Probe Root:** `C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE` (`created_by_this_run: true`; pre-existing-root abort guard active)
- **Command Executed:** `python "A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe.py"`
- **`DEP-5B-02` Command:** `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe --host 127.0.0.1 --port 58625 --api-key-file C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\run\probe_8768874c59a51e12.key --models-dir C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\empty_models` *(stdout/stderr redirected to disposable files inside `PROBE_ROOT\logs\`)*
- **Execution Window:** `2026-12-04T20:46:40.293452+05:30` to `2026-12-04T20:46:42.051794+05:30`
- **Memory (`GlobalMemoryStatusEx`, `total_phys_mib: 16260.05`, `commit_limit_mib: 27485.58`):**
  - `DEP-5B-02`: Before `8100.46 MiB` -> During `8087.34 MiB` -> After `8100.36 MiB` (`50%` load)
  - `DEP-5B-03`: Before `8100.36 MiB` -> After `8098.61 MiB` (`50%` load)
- **Process Exit Verification (`DEP-5B-02`):** PID `4208` terminated (`proc_returncode: 1`), `GetExitCodeProcess` (`open_process_handle: true`, `get_exit_code_ok: true`, `exit_code: 1 != 259`, `exited: true`).
- **Cleanup Verification:** `created_by_this_run: true`, `probe_root_removed: true`, `cleanup_ok: true`, `cleanup_error: null`, `best_effort_only: true`.

---

## 3. Separate Subtest Results & Script Assertions

### 3.1 `DEP-5B-02` — `llama-server.exe` (`build 12864`, `--models-dir` Router Mode) `--api-key-file`
- **Result:** **`PASS` (`READ_ONCE_AT_STARTUP`)** *(scoped strictly to `1.1.0-dev build 12864` in `--models-dir` router mode over `127.0.0.1:58625`)*
- **Raw Observations & Script Assertions:**
  - `health_poll_count: 1`, `/health` -> `200 {"status":"ok"}`.
  - **Phase 1 (Initial `KEY_A`):** `no_key -> 401`, `KEY_A -> 200 {"data":[],"object":"list"}`, `KEY_B -> 401`.
  - **Phase 2 (After overwrite to `KEY_B`):** `KEY_A -> 200`, `KEY_B -> 401`.
  - **Phase 3 (After delete):** `KEY_A -> 200`, `KEY_B -> 401`.
  - Script asserted no `<= 0` or `>= 500` HTTP errors and expected Phase 1 baseline before classifying `READ_ONCE_AT_STARTUP`.

### 3.2 `DEP-5B-03` (a) — Option C DACL (`SetNamedSecurityInfoW`, `GetAclInformation`/`GetAce`, `icacls`)
- **Result:** **`PASS`**
- **Raw Observations & Script Assertions:**
  - `SetEntriesInAclW_rc=0`, `SetNamedSecurityInfoW_rc=0`.
  - Programmatic `GetNamedSecurityInfoW` + `GetAclInformation` + `GetAce` on `RUN_DIR`: `rc_get=0`, `acl_info_ok: true`, `sd_control_hex=0x9404`, `se_dacl_protected: true`, `owner_sid == expected_owner_sid` (`S-1-5-21-3815868221-3232157522-4134544586-1000`), `ace_count: 6` (explicit + `OI|CI|IO` ACEs strictly for `S-1-5-21-...-1000`, `S-1-5-18`, `S-1-5-32-544`; `inherited: false`; `dir_assertions_ok: true`; zero broad-access SIDs).
  - Programmatic `GetAce` on `dacl_child_test.key`: `ace_count: 3`, all `inherited: true` (`0x10`), exact 3 Option C SIDs, `child_assertions_ok: true`.
  - `icacls_dir_rc=0`, `icacls_child_rc=0` (manually inspected: `Devil's Will:(F)`, `NT AUTHORITY\SYSTEM:(F)`, `BUILTIN\Administrators:(F)`).
  - Negative missing-path check: `missing_path_rc=2` (`ERROR_FILE_NOT_FOUND`).

### 3.3 `DEP-5B-03` (b) — Atomic Rename (`MoveFileExW` with `MOVEFILE_REPLACE_EXISTING`)
- **Result:** **`PASS`**
- **Raw Observations & Script Assertions:**
  - Closed handle: `ok=true, win_error=0`.
  - Open handle (`FILE_SHARE_READ` without `FILE_SHARE_DELETE`): `handle_valid: true`, `open_win_error=0`, `rename_ok: false`, `rename_win_error=32` (`ERROR_SHARING_VIOLATION`).
  - Open handle (`FILE_SHARE_READ | FILE_SHARE_DELETE`): `handle_valid: true`, `open_win_error=0`, `rename_ok: true`, `rename_win_error=0`.

### 3.4 `DEP-5B-03` (c) — `FlushFileBuffers` (API-Level Behavior Only)
- **Result:** **`PASS`** *(API-level only)*
- **Raw Observations & Script Assertions:**
  - Writable handle: `handle_valid: true`, `write_ok: true`, `write_win_error=0`, `bytes_expected=17`, `bytes_written=17`, `flush_ok: true`, `flush_win_error=0`.
  - Read-only negative handle: `handle_valid: true`, `flush_ok: false`, `flush_win_error=5` (`ERROR_ACCESS_DENIED`).

---

## 4. Unverified Behavior & Explicit Limitations

1. **`DEP-5B-02` Scope Limit:** Applies only to `llama-server.exe` `1.1.0-dev build 12864` in `--models-dir` router mode over `127.0.0.1`; does **not** generalize to all production modes and does **not** validate `Host`-header rejection, socket inheritance, `/shutdown`, or Alternative B lifecycle behavior (`WP-5B-03`/`05`).
2. **`DEP-5B-03` Scope Limit:** Untested `DEP-5B-03` subcomponents (`Win32 JobObject` `KILL_ON_JOB_CLOSE`, `GetExtendedTcpTable` PID-port check, `FILE_FLAG_OPEN_REPARSE_POINT`) remain **`UNVERIFIED`**.
3. **No Physical Persistence or Erasure Claim:** `FlushFileBuffers` success is API-level only and does not prove power-loss durability or physical persistence; disposable cleanup is best-effort only and does not guarantee physical erasure.
4. **Antivirus / Filter Interference:** Real-time third-party antivirus/filter interference during rotation was not tested (`UNVERIFIED`).

---

## 5. Corrected Probe Artifact Hash (Verified Publication Fact)

- `gate1_probe.py`: `29244` bytes · SHA-256 `190fb2a5d0036646024b34d76d73fc8c5aa7d6f05e0f0d07da5dec3f24087578`
- *(Hashes and byte sizes of `GATE_1_VALIDATION_REPORT.md` and `DEC5B06_ENGINEERING_SPECIFICATION.md` are recorded in the publication verification output.)*
