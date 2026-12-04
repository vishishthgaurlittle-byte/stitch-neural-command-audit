# GATE 1 VALIDATION REPORT — `DEP-5B-02` & `DEP-5B-03` (EXACT ACE & CLEANUP HARDENED)

- **Document ID:** `P5-GATE1-VAL-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Authorizing Baseline:** `a2ffa28a9c6ae8a7da0b5ec4085ea77ed43e301f` (User-authorized Gate 1 validation-only + `DEC-5B-06` documentation)
- **Implementation Status:** **`WP-5B-01` THROUGH `WP-5B-07` IMPLEMENTATION: NOT STARTED / NOT AUTHORIZED.**

---

## 1. Distinction of Evidence Categories

1. **Verified Publication Facts:** Exact file paths, byte counts, and SHA-256 hashes verified against local and GitHub bytes.
2. **Probe Observations:** Raw telemetry emitted by `gate1_probe.py` (`stdout`, `stderr` logs, `icacls` output, Win32 return codes, `GlobalMemoryStatusEx` snapshots).
3. **Script Assertions:** Programmatic checks inside `gate1_probe.py` (HTTP response assertions, `IsValidSid`/`GetAclInformation`/`GetAce` exact ACE-tuple multiset assertions, `CreateFileW` handle-validity assertions, `WriteFile` byte-count assertions).
4. **Manually Inspected Evidence:** Reviewed JSON telemetry, 6 directory ACEs / 3 child ACEs, and `icacls` principal output in this report.
5. **Unverified Behavior & Limitations:** Capabilities outside the tested probe scope (Section 5).

---

## 2. Environment, Commands, Cleanup & Telemetry (Probe Observations)

- **OS:** Microsoft Windows NT `10.0.19045.0` (Windows 10 Build 19045)
- **Python:** `3.14.7 (tags/v3.14.7:823f032, Aug 5 2026, 10:51:32) [MSC v.1944 64 bit (AMD64)]`
- **Sidecar Binary (Read-Only):** `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe` — `version: 1.1.0-dev (build 12864, commit 2924a0e26)`
- **Disposable Probe Root:** `C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE` (`created_by_this_run: true`; pre-existing-root abort guard checked first; root and subdirectories created inside cleanup-protected `try/finally`)
- **Command Executed:** `python "A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe.py"`
- **`DEP-5B-02` Command:** `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe --host 127.0.0.1 --port 58715 --api-key-file C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\run\probe_ffee79f8db440622.key --models-dir C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\empty_models` *(stdout/stderr redirected to disposable files inside `PROBE_ROOT\logs\`)*
- **Execution Window:** `2026-12-04T20:51:16.843659+05:30` to `2026-12-04T20:51:18.586373+05:30` (`probe_exception: null`)
- **Memory (`GlobalMemoryStatusEx`, `total_phys_mib: 16260.05`, `commit_limit_mib: 27485.58`):**
  - `DEP-5B-02`: Before `8057.42 MiB` -> During `8041.67 MiB` -> After `8051.68 MiB` (`50%` load)
  - `DEP-5B-03`: Before `8051.68 MiB` -> After `8047.04 MiB` (`50%` load)
- **Process Exit Verification (`DEP-5B-02`):** PID `14992` terminated (`proc_returncode: 1`), `GetExitCodeProcess` (`open_process_handle: true`, `get_exit_code_ok: true`, `exit_code: 1 != 259`, `exited: true`).
- **Cleanup Verification:** `created_by_this_run: true`, `probe_root_removed: true`, `cleanup_ok: true`, `cleanup_error: null`, `best_effort_only: true`.

---

## 3. Separate Subtest Results & Exact Script Assertions

### 3.1 `DEP-5B-02` — `llama-server.exe` (`build 12864`, `--models-dir` Router Mode) `--api-key-file`
- **Result:** **`PASS` (`READ_ONCE_AT_STARTUP`)** *(scoped strictly to `1.1.0-dev build 12864` in `--models-dir` router mode over `127.0.0.1:58715`)*
- **Observations & Assertions:** `health_poll_count: 1`, `/health` -> `200 {"status":"ok"}`. Phase 1: `no_key -> 401`, `KEY_A -> 200`, `KEY_B -> 401`. Phase 2 (overwrite to `KEY_B`): `KEY_A -> 200`, `KEY_B -> 401`. Phase 3 (delete key file): `KEY_A -> 200`, `KEY_B -> 401`.

### 3.2 `DEP-5B-03` (a) — Exact Option C DACL Verification (`SetNamedSecurityInfoW`, `GetAce`, `icacls`)
- **Result:** **`PASS`**
- **Reconciliation of the 6 Directory ACEs & 3 Child ACEs:**
  Windows `SetEntriesInAclW` + `SetNamedSecurityInfoW` with `GENERIC_ALL` (`0x10000000`) and `SUB_CONTAINERS_AND_OBJECTS_INHERIT` (`0x03`) expands each Option C principal on a directory into **2 ACEs** (`3 × 2 = 6` ACEs total):
  1. Direct directory ACE: `ace_type=0` (`ACCESS_ALLOWED_ACE_TYPE`), `mask=0x1f01ff` (`FILE_ALL_ACCESS`), `ace_flags=0x00` (`inherited=false`)
  2. Inherit-only ACE for child containers/objects: `ace_type=0`, `mask=0x10000000` (`GENERIC_ALL`), `ace_flags=0x0b` (`OBJECT_INHERIT_ACE | CONTAINER_INHERIT_ACE | INHERIT_ONLY_ACE`, `inherited=false`)
  When `dacl_child_test.key` is created inside `RUN_DIR`, it inherits **1 ACE per principal** (`3 × 1 = 3` ACEs total): `ace_type=0`, `mask=0x1f01ff` (`FILE_ALL_ACCESS`), `ace_flags=0x10` (`INHERITED_ACE`, `inherited=true`).
- **Complete Observed ACE Table (`RUN_DIR`, `se_dacl_protected=true`, `sd_control=0x9404`, `dacl_present=true`, `owner_valid_sid=true`, `owner_sid=S-1-5-21-3815868221-3232157522-4134544586-1000`):**

| Index | SID | `IsValidSid` | `ace_type` | `mask_hex` | `ace_flags_hex` | `inherited` |
|---:|---|---|---:|---|---|---|
| `0` | `S-1-5-21-3815868221-3232157522-4134544586-1000` (Current User) | `true` | `0` (`ACCESS_ALLOWED`) | `0x1f01ff` (`FILE_ALL_ACCESS`) | `0x00` | `false` |
| `1` | `S-1-5-21-3815868221-3232157522-4134544586-1000` (Current User) | `true` | `0` (`ACCESS_ALLOWED`) | `0x10000000` (`GENERIC_ALL`) | `0x0b` (`OI\|CI\|IO`) | `false` |
| `2` | `S-1-5-18` (`NT AUTHORITY\SYSTEM`) | `true` | `0` (`ACCESS_ALLOWED`) | `0x1f01ff` (`FILE_ALL_ACCESS`) | `0x00` | `false` |
| `3` | `S-1-5-18` (`NT AUTHORITY\SYSTEM`) | `true` | `0` (`ACCESS_ALLOWED`) | `0x10000000` (`GENERIC_ALL`) | `0x0b` (`OI\|CI\|IO`) | `false` |
| `4` | `S-1-5-32-544` (`BUILTIN\Administrators`) | `true` | `0` (`ACCESS_ALLOWED`) | `0x1f01ff` (`FILE_ALL_ACCESS`) | `0x00` | `false` |
| `5` | `S-1-5-32-544` (`BUILTIN\Administrators`) | `true` | `0` (`ACCESS_ALLOWED`) | `0x10000000` (`GENERIC_ALL`) | `0x0b` (`OI\|CI\|IO`) | `false` |

- **Complete Observed Child-File ACE Table (`dacl_child_test.key`, `dacl_present=true`, `owner_sid=S-1-5-21-...-1000`):**
  - Indices `0`, `1`, `2`: Exact 3 Option C SIDs, each with `IsValidSid=true`, `ace_type=0`, `mask_hex=0x1f01ff`, `ace_flags_hex=0x10` (`INHERITED_ACE`), `inherited=true`.
- **Script Assertions & `icacls`:** `verify_exact_ace_multiset` returned `exact_match=true`, `unexpected_or_extra=[]`, `missing=[]` for both `RUN_DIR` (`6/6`) and `dacl_child_test.key` (`3/3`). `icacls_dir_rc=0`, `icacls_child_rc=0`, `missing_path_rc=2` (`ERROR_FILE_NOT_FOUND`).

### 3.3 `DEP-5B-03` (b) — Atomic Rename (`MoveFileExW` with `MOVEFILE_REPLACE_EXISTING`)
- **Result:** **`PASS`**
- **Observations & Assertions:** Closed handle (`ok=true, win_error=0`); open handle `FILE_SHARE_READ` (`handle_valid=true, open_win_error=0, rename_ok=false, rename_win_error=32`); open handle `FILE_SHARE_READ | FILE_SHARE_DELETE` (`handle_valid=true, open_win_error=0, rename_ok=true, rename_win_error=0`).

### 3.4 `DEP-5B-03` (c) — `FlushFileBuffers` (API-Level Behavior Only)
- **Result:** **`PASS`** *(API-level only)*
- **Observations & Assertions:** Writable handle (`handle_valid=true, write_ok=true, bytes_expected=17, bytes_written=17, flush_ok=true, flush_win_error=0`); read-only negative handle (`handle_valid=true, flush_ok=false, flush_win_error=5`).

---

## 4. Unverified Behavior & Explicit Limitations

1. **`DEP-5B-02` Scope Limit:** Applies only to `llama-server.exe` `1.1.0-dev build 12864` in `--models-dir` router mode over `127.0.0.1`; does **not** validate `Host`-header rejection, socket inheritance, `/shutdown`, or Alternative B lifecycle behavior (`WP-5B-03`/`05`).
2. **`DEP-5B-03` Scope Limit:** Untested `DEP-5B-03` subcomponents (`Win32 JobObject` `KILL_ON_JOB_CLOSE`, `GetExtendedTcpTable` PID-port check, `FILE_FLAG_OPEN_REPARSE_POINT`) remain **`UNVERIFIED`**.
3. **No Physical Persistence or Erasure Claim:** `FlushFileBuffers` success is API-level only and does not prove power-loss durability or physical persistence; disposable cleanup is best-effort only and does not guarantee physical erasure.
4. **Antivirus / Filter Interference:** Real-time third-party antivirus/filter interference during rotation was not tested (`UNVERIFIED`).

---

## 5. Corrected Probe Artifact Hash (Verified Publication Fact)

- `gate1_probe.py`: `32076` bytes · SHA-256 `1408749aa8c5ae18ae3188f5e74118a12f701d7f8d4269a3d8d9de15f6b2f8b3`
- *(Hashes and byte sizes of `GATE_1_VALIDATION_REPORT.md` and `DEC5B06_ENGINEERING_SPECIFICATION.md` are recorded in the publication verification output.)*
