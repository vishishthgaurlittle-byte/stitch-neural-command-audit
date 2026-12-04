"""Gate 1 Validation Probe (DEP-5B-02 and DEP-5B-03).

Strictly scoped to:
- Read-only invocation of A:\\MASTER AI\\Runtime_And_Tools\\llama.cpp\\llama-server.exe
- Disposable test data strictly inside %LOCALAPPDATA%\\KAATYA_GATE1_PROBE\\
- Sequential, bounded execution with GlobalMemoryStatusEx telemetry and cleanup verification.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import datetime as dt
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request


LLAMA_SERVER_EXE = r"A:\MASTER AI\Runtime_And_Tools\llama.cpp\llama-server.exe"
PROBE_ROOT = os.path.join(os.environ["LOCALAPPDATA"], "KAATYA_GATE1_PROBE")
RUN_DIR = os.path.join(PROBE_ROOT, "run")
LOGS_DIR = os.path.join(PROBE_ROOT, "logs")
EMPTY_MODELS_DIR = os.path.join(PROBE_ROOT, "empty_models")

STILL_ACTIVE = 259
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
SE_FILE_OBJECT = 1
OWNER_SECURITY_INFORMATION = 0x00000001
DACL_SECURITY_INFORMATION = 0x00000004
PROTECTED_DACL_SECURITY_INFORMATION = 0x80000000
SE_DACL_PROTECTED = 0x1000

SET_ACCESS = 2
NO_INHERITANCE = 0
SUB_CONTAINERS_AND_OBJECTS_INHERIT = 0x3
TRUSTEE_IS_SID = 0
TRUSTEE_IS_UNKNOWN = 0
GENERIC_ALL = 0x10000000

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_DELETE = 0x00000004
CREATE_ALWAYS = 2
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x80
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
MOVEFILE_REPLACE_EXISTING = 0x1


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64),
        ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64),
        ("ullAvailVirtual", ctypes.c_uint64),
        ("ullAvailExtendedVirtual", ctypes.c_uint64),
    ]


class TRUSTEE_W(ctypes.Structure):
    _fields_ = [
        ("pMultipleTrustee", ctypes.c_void_p),
        ("MultipleTrusteeOperation", ctypes.c_int),
        ("TrusteeForm", ctypes.c_int),
        ("TrusteeType", ctypes.c_int),
        ("ptstrName", ctypes.c_void_p),
    ]


class EXPLICIT_ACCESS_W(ctypes.Structure):
    _fields_ = [
        ("grfAccessPermissions", wintypes.DWORD),
        ("grfAccessMode", ctypes.c_int),
        ("grfInheritance", wintypes.DWORD),
        ("Trustee", TRUSTEE_W),
    ]


class SECURITY_DESCRIPTOR(ctypes.Structure):
    _fields_ = [
        ("Revision", ctypes.c_ubyte),
        ("Sbz1", ctypes.c_ubyte),
        ("Control", wintypes.WORD),
        ("Owner", ctypes.c_void_p),
        ("Group", ctypes.c_void_p),
        ("Sacl", ctypes.c_void_p),
        ("Dacl", ctypes.c_void_p),
    ]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)

kernel32.CreateFileW.restype = wintypes.HANDLE
kernel32.CreateFileW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.HANDLE,
]
kernel32.FlushFileBuffers.restype = wintypes.BOOL
kernel32.FlushFileBuffers.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.MoveFileExW.restype = wintypes.BOOL
kernel32.MoveFileExW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.GetExitCodeProcess.restype = wintypes.BOOL
kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
kernel32.LocalFree.restype = ctypes.c_void_p
kernel32.LocalFree.argtypes = [ctypes.c_void_p]

advapi32.ConvertStringSidToSidW.restype = wintypes.BOOL
advapi32.ConvertStringSidToSidW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)]
advapi32.SetEntriesInAclW.restype = wintypes.DWORD
advapi32.SetEntriesInAclW.argtypes = [
    wintypes.ULONG,
    ctypes.POINTER(EXPLICIT_ACCESS_W),
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_void_p),
]
advapi32.SetNamedSecurityInfoW.restype = wintypes.DWORD
advapi32.SetNamedSecurityInfoW.argtypes = [
    wintypes.LPWSTR,
    ctypes.c_int,
    wintypes.DWORD,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
]
advapi32.GetNamedSecurityInfoW.restype = wintypes.DWORD
advapi32.GetNamedSecurityInfoW.argtypes = [
    wintypes.LPWSTR,
    ctypes.c_int,
    wintypes.DWORD,
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
]
advapi32.ConvertSidToStringSidW.restype = wintypes.BOOL
advapi32.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat()


def get_memory_snapshot() -> dict:
    ms = MEMORYSTATUSEX()
    ms.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ok = kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
    if not ok:
        return {"error": ctypes.get_last_error()}
    mib = 1024 * 1024
    return {
        "timestamp": now_iso(),
        "memory_load_pct": int(ms.dwMemoryLoad),
        "total_phys_mib": round(ms.ullTotalPhys / mib, 2),
        "avail_phys_mib": round(ms.ullAvailPhys / mib, 2),
        "commit_limit_mib": round(ms.ullTotalPageFile / mib, 2),
        "avail_commit_mib": round(ms.ullAvailPageFile / mib, 2),
    }


def get_free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def http_get(url: str, bearer: str | None = None, timeout: float = 3.0) -> tuple[int, str]:
    req = urllib.request.Request(url, method="GET")
    if bearer is not None:
        req.add_header("Authorization", f"Bearer {bearer}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(512).decode("utf-8", errors="replace")
            return int(resp.status), body
    except urllib.error.HTTPError as exc:
        body = exc.read(512).decode("utf-8", errors="replace")
        return int(exc.code), body
    except Exception as exc:  # noqa: BLE001
        return -1, repr(exc)


def verify_process_exited(pid: int) -> dict:
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not h:
        err = ctypes.get_last_error()
        return {"pid": pid, "open_process_handle": False, "win_error": err, "exited": err == 87}
    try:
        code = wintypes.DWORD(0)
        ok = kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        return {
            "pid": pid,
            "open_process_handle": True,
            "get_exit_code_ok": bool(ok),
            "exit_code": int(code.value),
            "exited": bool(ok and code.value != STILL_ACTIVE),
        }
    finally:
        kernel32.CloseHandle(h)


def run_dep_5b_02() -> dict:
    result = {
        "dependency": "DEP-5B-02",
        "started_at": now_iso(),
        "mem_before": get_memory_snapshot(),
    }
    if result["mem_before"].get("avail_phys_mib", 0) < 2048:
        result["status"] = "ABORTED_LOW_MEMORY"
        return result

    key_a = secrets.token_hex(32)
    key_b = secrets.token_hex(32)
    key_file = os.path.join(RUN_DIR, f"probe_{secrets.token_hex(8)}.key")
    with open(key_file, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(key_a + "\n")

    port = get_free_loopback_port()
    cmd = [
        LLAMA_SERVER_EXE,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "--api-key-file",
        key_file,
        "--models-dir",
        EMPTY_MODELS_DIR,
    ]
    result["command"] = cmd
    result["port"] = port
    result["key_file"] = key_file

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    result["pid"] = proc.pid
    try:
        # Poll /health up to 15 seconds
        ready = False
        health_history = []
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                break
            st, body = http_get(f"http://127.0.0.1:{port}/health", timeout=1.5)
            health_history.append({"t": now_iso(), "status": st, "body": body[:120]})
            if st in (200, 401, 403):
                ready = True
                break
            time.sleep(0.3)

        result["ready"] = ready
        result["health_poll_count"] = len(health_history)
        result["health_last"] = health_history[-1] if health_history else None
        result["mem_during"] = get_memory_snapshot()

        if not ready:
            result["status"] = "FAIL_SERVER_NOT_READY"
            return result

        # Phase 1: initial KEY_A active
        p1_no_key = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=None)
        p1_key_a = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_a)
        p1_key_b = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_b)

        # Phase 2: overwrite key_file with KEY_B while server is running
        with open(key_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(key_b + "\n")
        time.sleep(0.5)
        p2_key_a = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_a)
        p2_key_b = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_b)

        # Phase 3: unlink/delete key_file while server is running
        os.remove(key_file)
        time.sleep(0.5)
        p3_key_a = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_a)
        p3_key_b = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_b)

        result["observations"] = {
            "phase1_initial": {"no_key": p1_no_key, "key_a": p1_key_a, "key_b": p1_key_b},
            "phase2_after_overwrite_to_key_b": {"key_a": p2_key_a, "key_b": p2_key_b},
            "phase3_after_delete": {"key_a": p3_key_a, "key_b": p3_key_b},
        }
        if (
            p1_no_key[0] in (401, 403)
            and p1_key_a[0] == 200
            and p2_key_a[0] == 200
            and p2_key_b[0] in (401, 403)
            and p3_key_a[0] == 200
        ):
            result["conclusion"] = "READ_ONCE_AT_STARTUP"
            result["status"] = "PASS"
        elif p2_key_b[0] == 200:
            result["conclusion"] = "REREADS_DURING_OPERATION"
            result["status"] = "PASS"
        else:
            result["conclusion"] = "INCONCLUSIVE"
            result["status"] = "INCONCLUSIVE"
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        stdout_txt, stderr_txt = proc.communicate(timeout=2)
        result["proc_returncode"] = proc.returncode
        result["exit_verification"] = verify_process_exited(proc.pid)
        result["stderr_tail"] = (stderr_txt or "")[-800:]
        result["mem_after"] = get_memory_snapshot()
        result["finished_at"] = now_iso()
    return result


def get_current_user_sid_str() -> str:
    res = subprocess.run(
        ["whoami", "/user", "/fo", "csv", "/nh"],
        capture_output=True,
        text=True,
        check=True,
    )
    line = res.stdout.strip().splitlines()[0]
    return line.split(",")[-1].strip().strip('"')


def run_dep_5b_03() -> dict:
    result = {
        "dependency": "DEP-5B-03",
        "started_at": now_iso(),
        "mem_before": get_memory_snapshot(),
        "tests": {},
    }

    # 1. Option C DACL via SetNamedSecurityInfoW + GetNamedSecurityInfoW
    user_sid_str = get_current_user_sid_str()
    sid_strs = [user_sid_str, "S-1-5-18", "S-1-5-32-544"]  # User, SYSTEM, Administrators
    sids = []
    for s in sid_strs:
        psid = ctypes.c_void_p()
        if not advapi32.ConvertStringSidToSidW(s, ctypes.byref(psid)):
            raise OSError(ctypes.get_last_error(), f"ConvertStringSidToSidW failed for {s}")
        sids.append(psid)

    ea_arr = (EXPLICIT_ACCESS_W * 3)()
    for i, psid in enumerate(sids):
        ea_arr[i].grfAccessPermissions = GENERIC_ALL
        ea_arr[i].grfAccessMode = SET_ACCESS
        ea_arr[i].grfInheritance = SUB_CONTAINERS_AND_OBJECTS_INHERIT
        ea_arr[i].Trustee.pMultipleTrustee = None
        ea_arr[i].Trustee.MultipleTrusteeOperation = 0
        ea_arr[i].Trustee.TrusteeForm = TRUSTEE_IS_SID
        ea_arr[i].Trustee.TrusteeType = TRUSTEE_IS_UNKNOWN
        ea_arr[i].Trustee.ptstrName = psid

    new_dacl = ctypes.c_void_p()
    rc_acl = advapi32.SetEntriesInAclW(3, ea_arr, None, ctypes.byref(new_dacl))
    rc_set = None
    if rc_acl == 0:
        rc_set = advapi32.SetNamedSecurityInfoW(
            RUN_DIR,
            SE_FILE_OBJECT,
            DACL_SECURITY_INFORMATION | PROTECTED_DACL_SECURITY_INFORMATION,
            None,
            None,
            new_dacl,
            None,
        )

    # Read back with GetNamedSecurityInfoW
    out_owner = ctypes.c_void_p()
    out_dacl = ctypes.c_void_p()
    out_sd = ctypes.c_void_p()
    rc_get = advapi32.GetNamedSecurityInfoW(
        RUN_DIR,
        SE_FILE_OBJECT,
        OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
        ctypes.byref(out_owner),
        None,
        ctypes.byref(out_dacl),
        None,
        ctypes.byref(out_sd),
    )
    owner_str = None
    sd_control = None
    dacl_protected = False
    if rc_get == 0 and out_sd.value:
        sd_struct = ctypes.cast(out_sd, ctypes.POINTER(SECURITY_DESCRIPTOR)).contents
        sd_control = int(sd_struct.Control)
        dacl_protected = bool(sd_control & SE_DACL_PROTECTED)
        if out_owner.value:
            lp_sid = wintypes.LPWSTR()
            if advapi32.ConvertSidToStringSidW(out_owner, ctypes.byref(lp_sid)):
                owner_str = lp_sid.value
                kernel32.LocalFree(lp_sid)
        kernel32.LocalFree(out_sd)
    if new_dacl.value:
        kernel32.LocalFree(new_dacl)
    for psid in sids:
        kernel32.LocalFree(psid)

    icacls_dir = subprocess.run(["icacls", RUN_DIR], capture_output=True, text=True)
    child_key = os.path.join(RUN_DIR, "dacl_child_test.key")
    with open(child_key, "w", encoding="utf-8") as fh:
        fh.write("disposable\n")
    icacls_child = subprocess.run(["icacls", child_key], capture_output=True, text=True)

    # Negative DACL test: non-existent path
    rc_missing = advapi32.GetNamedSecurityInfoW(
        os.path.join(RUN_DIR, "does_not_exist.key"),
        SE_FILE_OBJECT,
        DACL_SECURITY_INFORMATION,
        None,
        None,
        ctypes.byref(out_dacl),
        None,
        ctypes.byref(out_sd),
    )

    result["tests"]["dacl_option_c"] = {
        "status": "PASS" if (rc_acl == 0 and rc_set == 0 and rc_get == 0 and dacl_protected and owner_str == user_sid_str) else "FAIL",
        "SetEntriesInAclW_rc": rc_acl,
        "SetNamedSecurityInfoW_rc": rc_set,
        "GetNamedSecurityInfoW_rc": rc_get,
        "expected_owner_sid": user_sid_str,
        "observed_owner_sid": owner_str,
        "sd_control_hex": hex(sd_control) if sd_control is not None else None,
        "se_dacl_protected": dacl_protected,
        "icacls_run_dir": icacls_dir.stdout.strip(),
        "icacls_child_file": icacls_child.stdout.strip(),
        "missing_path_rc": rc_missing,
    }

    # 2. Atomic rename (MoveFileExW) under closed vs open-handle conditions
    active_log = os.path.join(LOGS_DIR, "probe_active.log")
    rotated_log = os.path.join(LOGS_DIR, "probe_active.1.log")
    with open(active_log, "w", encoding="utf-8") as fh:
        fh.write("line1\n")

    # 2a. Closed handle rename
    ok_closed = bool(kernel32.MoveFileExW(active_log, rotated_log, MOVEFILE_REPLACE_EXISTING))
    err_closed = 0 if ok_closed else ctypes.get_last_error()

    # Recreate active_log and open WITHOUT FILE_SHARE_DELETE (typical Win32 reader/AV lock)
    with open(active_log, "w", encoding="utf-8") as fh:
        fh.write("line2\n")
    h_no_del_share = kernel32.CreateFileW(
        active_log,
        GENERIC_READ,
        FILE_SHARE_READ,
        None,
        OPEN_EXISTING,
        FILE_ATTRIBUTE_NORMAL,
        None,
    )
    ok_locked = False
    err_locked = None
    try:
        ok_locked = bool(kernel32.MoveFileExW(active_log, rotated_log, MOVEFILE_REPLACE_EXISTING))
        err_locked = 0 if ok_locked else ctypes.get_last_error()
    finally:
        if h_no_del_share != INVALID_HANDLE_VALUE:
            kernel32.CloseHandle(h_no_del_share)

    # 2b. Open WITH FILE_SHARE_READ | FILE_SHARE_DELETE
    h_with_del_share = kernel32.CreateFileW(
        active_log,
        GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_ATTRIBUTE_NORMAL,
        None,
    )
    ok_shared_del = False
    err_shared_del = None
    try:
        ok_shared_del = bool(kernel32.MoveFileExW(active_log, rotated_log, MOVEFILE_REPLACE_EXISTING))
        err_shared_del = 0 if ok_shared_del else ctypes.get_last_error()
    finally:
        if h_with_del_share != INVALID_HANDLE_VALUE:
            kernel32.CloseHandle(h_with_del_share)

    result["tests"]["atomic_rename"] = {
        "status": "PASS" if (ok_closed and not ok_locked and ok_shared_del) else "PARTIAL_OR_FAIL",
        "closed_handle_rename": {"ok": ok_closed, "win_error": err_closed},
        "open_handle_without_share_delete": {"ok": ok_locked, "win_error": err_locked},
        "open_handle_with_share_delete": {"ok": ok_shared_del, "win_error": err_shared_del},
    }

    # 3. FlushFileBuffers on writable handle vs read-only handle
    flush_target = os.path.join(LOGS_DIR, "flush_test.log")
    h_write = kernel32.CreateFileW(
        flush_target,
        GENERIC_WRITE | GENERIC_READ,
        FILE_SHARE_READ,
        None,
        CREATE_ALWAYS,
        FILE_ATTRIBUTE_NORMAL,
        None,
    )
    ok_flush_write = False
    err_flush_write = None
    try:
        written = wintypes.DWORD(0)
        data = b"flush-probe-line\n"
        kernel32.WriteFile(h_write, data, len(data), ctypes.byref(written), None)
        ok_flush_write = bool(kernel32.FlushFileBuffers(h_write))
        err_flush_write = 0 if ok_flush_write else ctypes.get_last_error()
    finally:
        if h_write != INVALID_HANDLE_VALUE:
            kernel32.CloseHandle(h_write)

    h_ro = kernel32.CreateFileW(
        flush_target,
        GENERIC_READ,
        FILE_SHARE_READ,
        None,
        OPEN_EXISTING,
        FILE_ATTRIBUTE_NORMAL,
        None,
    )
    ok_flush_ro = False
    err_flush_ro = None
    try:
        ok_flush_ro = bool(kernel32.FlushFileBuffers(h_ro))
        err_flush_ro = 0 if ok_flush_ro else ctypes.get_last_error()
    finally:
        if h_ro != INVALID_HANDLE_VALUE:
            kernel32.CloseHandle(h_ro)

    result["tests"]["flush_file_buffers"] = {
        "status": "PASS" if (ok_flush_write and not ok_flush_ro) else "FAIL",
        "writable_handle": {"ok": ok_flush_write, "win_error": err_flush_write},
        "readonly_handle_expected_error": {"ok": ok_flush_ro, "win_error": err_flush_ro},
    }
    result["mem_after"] = get_memory_snapshot()
    result["finished_at"] = now_iso()
    return result


def main() -> int:
    os.makedirs(RUN_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)
    os.makedirs(EMPTY_MODELS_DIR, exist_ok=True)

    report = {
        "python_version": sys.version,
        "os_version": f"{sys.getwindowsversion().major}.{sys.getwindowsversion().minor}.{sys.getwindowsversion().build}",
        "probe_root": PROBE_ROOT,
        "started_at": now_iso(),
        "dep_5b_02": None,
        "dep_5b_03": None,
        "cleanup": {},
    }
    try:
        report["dep_5b_02"] = run_dep_5b_02()
        report["dep_5b_03"] = run_dep_5b_03()
    finally:
        cleanup_ok = True
        cleanup_err = None
        try:
            if os.path.exists(PROBE_ROOT):
                shutil.rmtree(PROBE_ROOT)
        except Exception as exc:  # noqa: BLE001
            cleanup_ok = False
            cleanup_err = repr(exc)
        report["cleanup"] = {
            "probe_root_removed": not os.path.exists(PROBE_ROOT),
            "cleanup_ok": cleanup_ok,
            "cleanup_error": cleanup_err,
        }
        report["finished_at"] = now_iso()

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
