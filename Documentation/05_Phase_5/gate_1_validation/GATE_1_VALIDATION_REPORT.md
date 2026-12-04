# GATE 1 VALIDATION REPORT — `DEP-5B-02` & `DEP-5B-03` (KAATYA)

- **Document ID:** `P5-GATE1-VAL-001`
- **Project:** KAATYA / AI Command Centre
- **Workspace:** `A:\MASTER AI`
- **Date:** `2026-12-04`
- **Authorizing Baseline:** `a2ffa28a9c6ae8a7da0b5ec4085ea77ed43e301f` (User-authorized Gate 1 validation-only + `DEC-5B-06` documentation)
- **Implementation Status:** **`WP-5B-01` THROUGH `WP-5B-07` IMPLEMENTATION: NOT STARTED / NOT AUTHORIZED.**

---

## 1. Environment & Tool Versions (Observed)

- **OS:** Microsoft Windows NT `10.0.19045.0` (Windows 10 Build 19045)
- **Python:** `3.14.7 (tags/v3.14.7:823f032, Aug 5 2026, 10:51:32) [MSC v.1944 64 bit (AMD64)]`
- **Sidecar Binary (Read-Only):** `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe` — `version: 1.1.0-dev (build 12864, commit 2924a0e26)`, built with Clang 22.1.8 for Windows x86_64
- **Disposable Probe Root:** `C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE` (`%LOCALAPPDATA%\KAATYA_GATE1_PROBE\`)
- **Production App Data Touched:** **None** (`%LOCALAPPDATA%\KAATYA\` untouched; `App\src-tauri` absent: `APP_SRC_TAURI_EXISTS=False`)

---

## 2. Exact Commands & Parameters Executed

1. **Probe Runner:**
   `python "A:\MASTER AI\Documentation\05_Phase_5\gate_1_validation\gate1_probe.py"`
2. **`DEP-5B-02` Spawned Sidecar Command (Probe-Owned):**
   `A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe --host 127.0.0.1 --port 58404 --api-key-file C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\run\probe_8a01267c6204a8ed.key --models-dir C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\empty_models`
3. **`DEP-5B-03` DACL Verification Command:**
   `icacls` against `C:\Users\Devil's Will\AppData\Local\KAATYA_GATE1_PROBE\run` and `dacl_child_test.key`.

---

## 3. Probe Sequence, Timestamps & Memory/Process Telemetry

- **Overall Probe Window:** `2026-12-04T20:39:06.156323+05:30` to `2026-12-04T20:39:08.493444+05:30` (sequential execution).
- **`DEP-5B-02` (`2026-12-04T20:39:06.156623` – `20:39:08.320011`):**
  - Spawned PID: `10628` on `127.0.0.1:58404` (`ready: true`, `health_poll_count: 1`, `/health` -> `200 {"status":"ok"}`).
  - Memory (`GlobalMemoryStatusEx`, `total_phys_mib: 16260.05`, `commit_limit_mib: 27485.58`):
    - Before: `47%` load · `avail_phys_mib: 8517.49` · `avail_commit_mib: 18465.54`
    - During: `47%` load · `avail_phys_mib: 8508.38` · `avail_commit_mib: 18457.13`
    - After: `47%` load · `avail_phys_mib: 8517.82` · `avail_commit_mib: 18465.39`
  - Process Termination: `proc.terminate()` -> `proc_returncode: 1`, `GetExitCodeProcess` (`OpenProcess` handle=true, `get_exit_code_ok: true`, `exit_code: 1 != 259`, `exited: true`).
- **`DEP-5B-03` (`2026-12-04T20:39:08.320183` – `20:39:08.491473`):**
  - Memory: Before `avail_phys_mib: 8517.89` -> After `avail_phys_mib: 8515.76` (`47%` load).
- **Cleanup Verification:**
  - `probe_root_removed: true`, `cleanup_ok: true`, `cleanup_error: null`.

---

## 4. Measured Results & Status (`PASS` / `FAIL` / `INCONCLUSIVE`)

| Probe ID | Test Component | Status | Raw Observed Results |
|---|---|---|---|
| `DEP-5B-02` | `llama-server.exe` `b12864` `--api-key-file` read timing | **`PASS` (`READ_ONCE_AT_STARTUP`)** | **Phase 1 (Initial `KEY_A`):** `no_key -> 401`, `KEY_A -> 200 {"data":[],"object":"list"}`, `KEY_B -> 401`.<br>**Phase 2 (After overwriting key file to `KEY_B`):** `KEY_A -> 200`, `KEY_B -> 401`.<br>**Phase 3 (After deleting key file):** `KEY_A -> 200`, `KEY_B -> 401`. |
| `DEP-5B-03` (a) | `SetNamedSecurityInfoW` / `GetNamedSecurityInfoW` + `PROTECTED_DACL_SECURITY_INFORMATION` (Option C) | **`PASS`** | `SetEntriesInAclW_rc=0`, `SetNamedSecurityInfoW_rc=0`, `GetNamedSecurityInfoW_rc=0`, `sd_control_hex=0x9404`, `se_dacl_protected=true`, `observed_owner_sid == expected_owner_sid` (`S-1-5-21-3815868221-3232157522-4134544586-1000`). `icacls` confirmed explicit ACEs **only** for `Devil's Will:(F)`, `NT AUTHORITY\SYSTEM:(F)`, `BUILTIN\Administrators:(F)` (zero broad-access ACEs). Child file inherited Option C `(I)(F)`. Missing-path negative check returned `rc=2` (`ERROR_FILE_NOT_FOUND`). |
| `DEP-5B-03` (b) | `MoveFileExW(..., MOVEFILE_REPLACE_EXISTING)` atomic rename | **`PASS`** | Closed handle: `ok=true, win_error=0`.<br>Open handle *without* `FILE_SHARE_DELETE`: `ok=false, win_error=32` (`ERROR_SHARING_VIOLATION`).<br>Open handle *with* `FILE_SHARE_READ \| FILE_SHARE_DELETE`: `ok=true, win_error=0`. |
| `DEP-5B-03` (c) | `FlushFileBuffers` | **`PASS`** | Writable handle: `ok=true, win_error=0`.<br>Read-only handle (negative test): `ok=false, win_error=5` (`ERROR_ACCESS_DENIED`). |

---

## 5. Explicit Limitations & Remaining Unverified Claims

1. **`DEP-5B-02` Scope Limit:** Tested in router mode (`--models-dir <empty>`) on `127.0.0.1:58404`; proves `--api-key-file` is read once at startup and cached in memory, allowing `WP-5B-01` to unlink the key file immediately after startup health succeeds. It does **not** validate `llama-server.exe` `Host`-header rejection, socket-handle inheritance, or `/shutdown` behavior (those `DEP-5B-02` sub-items for `WP-5B-03`/`05` remain `UNVERIFIED`).
2. **`DEP-5B-03` Scope Limit:** Proves Win32 API calls (`SetNamedSecurityInfoW`, `GetNamedSecurityInfoW`, `MoveFileExW`, `FlushFileBuffers`) succeed and return expected sharing/access errors under controlled probe handles. It does **not** test third-party antivirus filter interference, actual power-loss hardware persistence, `Win32 JobObject` containment (`WP-5B-03`), `GetExtendedTcpTable` (`WP-5B-03`), or `FILE_FLAG_OPEN_REPARSE_POINT` (`WP-5B-02`)—those remain `UNVERIFIED` until their respective Gate 1 / Wave validations.
3. **No Physical Erasure Claim:** Deleting disposable key files is best-effort cleanup only; physical SSD/NTFS erasure is never claimed.

---

## 6. Evidence Artifact Hashes (Local SHA-256)

- `gate1_probe.py`: `20806` bytes · SHA-256 `588362e70817b7614fe306b57de7642290342d2e40c6e1bf669f3c3aa1c57562`
- `DEC5B06_ENGINEERING_SPECIFICATION.md`: `6905` bytes · SHA-256 `c49cbbad1cd81e1e087b619d938e7e4d36c56e620b15af52dcc4b15004211a0e`
- *(Hash of `GATE_1_VALIDATION_REPORT.md` itself is recorded in the publication output.)*
