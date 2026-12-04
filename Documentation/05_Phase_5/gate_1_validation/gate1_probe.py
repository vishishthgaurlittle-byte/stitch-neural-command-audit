"""Gate 1 Validation Probe (DEP-5B-02 and DEP-5B-03) — Exact ACE & Cleanup Hardened.

Strictly scoped to:
- Read-only invocation of A:\\MASTER AI\\Runtime_And_Tools\\llama.cpp\\llama-server.exe
- Disposable test data strictly inside %LOCALAPPDATA%\\KAATYA_GATE1_PROBE\\
- Aborts safely if %LOCALAPPDATA%\\KAATYA_GATE1_PROBE\\ already exists
- Creates root & subdirectories inside cleanup-protected try/finally
- Verifies exact ACE tuples (SID, type, mask, flags, multiplicity) via GetAclInformation / GetAce / IsValidSid
- Redirects server stdout/stderr to disposable files (no undrained pipes)
- Explicit handle-validity and WriteFile byte-count assertions.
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
SUB_CONTAINERS_AND_OBJECTS_INHERIT = 0x3
TRUSTEE_IS_SID = 0
TRUSTEE_IS_UNKNOWN = 0
GENERIC_ALL = 0x10000000
FILE_ALL_ACCESS = 0x001F01FF

ACL_SIZE_INFORMATION_CLASS = 2
ACCESS_ALLOWED_ACE_TYPE = 0
OBJECT_INHERIT_ACE = 0x01
CONTAINER_INHERIT_ACE = 0x02
INHERIT_ONLY_ACE = 0x08
INHERITED_ACE = 0x10
DIR_INHERIT_ONLY_FLAGS = OBJECT_INHERIT_ACE | CONTAINER_INHERIT_ACE | INHERIT_ONLY_ACE  # 0x0b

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


class ACL_SIZE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("AceCount", wintypes.DWORD),
        ("AclBytesInUse", wintypes.DWORD),
        ("AclBytesFree", wintypes.DWORD),
    ]


class ACE_HEADER(ctypes.Structure):
    _fields_ = [
        ("AceType", ctypes.c_ubyte),
        ("AceFlags", ctypes.c_ubyte),
        ("AceSize", wintypes.WORD),
    ]


class ACCESS_ALLOWED_ACE(ctypes.Structure):
    _fields_ = [
        ("Header", ACE_HEADER),
        ("Mask", wintypes.DWORD),
        ("SidStart", wintypes.DWORD),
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
kernel32.WriteFile.restype = wintypes.BOOL
kernel32.WriteFile.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.c_void_p,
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
advapi32.IsValidSid.restype = wintypes.BOOL
advapi32.IsValidSid.argtypes = [ctypes.c_void_p]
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
advapi32.GetAclInformation.restype = wintypes.BOOL
advapi32.GetAclInformation.argtypes = [
    ctypes.c_void_p,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.c_int,
]
advapi32.GetAce.restype = wintypes.BOOL
advapi32.GetAce.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)]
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


def inspect_dacl_aces(path: str) -> dict:
    out_owner = ctypes.c_void_p()
    out_dacl = ctypes.c_void_p()
    out_sd = ctypes.c_void_p()
    rc_get = advapi32.GetNamedSecurityInfoW(
        path,
        SE_FILE_OBJECT,
        OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
        ctypes.byref(out_owner),
        None,
        ctypes.byref(out_dacl),
        None,
        ctypes.byref(out_sd),
    )
    if rc_get != 0 or not out_sd.value:
        return {"rc_get": rc_get, "dacl_present": False, "error": "GetNamedSecurityInfoW_failed"}

    try:
        sd_struct = ctypes.cast(out_sd, ctypes.POINTER(SECURITY_DESCRIPTOR)).contents
        sd_control = int(sd_struct.Control)
        dacl_protected = bool(sd_control & SE_DACL_PROTECTED)
        dacl_present = bool(out_dacl.value)

        owner_valid = bool(out_owner.value and advapi32.IsValidSid(out_owner))
        owner_sid = None
        if owner_valid:
            lp_sid = wintypes.LPWSTR()
            if advapi32.ConvertSidToStringSidW(out_owner, ctypes.byref(lp_sid)):
                owner_sid = lp_sid.value
                kernel32.LocalFree(lp_sid)

        if not dacl_present:
            return {
                "rc_get": rc_get,
                "dacl_present": False,
                "owner_valid_sid": owner_valid,
                "owner_sid": owner_sid,
                "sd_control_hex": hex(sd_control),
                "se_dacl_protected": dacl_protected,
                "acl_info_ok": False,
            }

        acl_info = ACL_SIZE_INFORMATION()
        ok_acl = bool(
            advapi32.GetAclInformation(
                out_dacl,
                ctypes.byref(acl_info),
                ctypes.sizeof(ACL_SIZE_INFORMATION),
                ACL_SIZE_INFORMATION_CLASS,
            )
        )
        if not ok_acl:
            return {
                "rc_get": rc_get,
                "dacl_present": True,
                "owner_valid_sid": owner_valid,
                "owner_sid": owner_sid,
                "sd_control_hex": hex(sd_control),
                "se_dacl_protected": dacl_protected,
                "acl_info_ok": False,
            }

        aces = []
        for idx in range(acl_info.AceCount):
            p_ace = ctypes.c_void_p()
            if not advapi32.GetAce(out_dacl, idx, ctypes.byref(p_ace)):
                aces.append({"index": idx, "get_ace_ok": False})
                continue
            ace = ctypes.cast(p_ace, ctypes.POINTER(ACCESS_ALLOWED_ACE)).contents
            sid_ptr = ctypes.c_void_p(p_ace.value + ACCESS_ALLOWED_ACE.SidStart.offset)
            sid_valid = bool(advapi32.IsValidSid(sid_ptr))
            ace_sid = None
            if sid_valid:
                lp_ace_sid = wintypes.LPWSTR()
                if advapi32.ConvertSidToStringSidW(sid_ptr, ctypes.byref(lp_ace_sid)):
                    ace_sid = lp_ace_sid.value
                    kernel32.LocalFree(lp_ace_sid)
            aces.append(
                {
                    "index": idx,
                    "get_ace_ok": True,
                    "ace_type": int(ace.Header.AceType),
                    "ace_flags": int(ace.Header.AceFlags),
                    "ace_flags_hex": hex(int(ace.Header.AceFlags)),
                    "inherited": bool(ace.Header.AceFlags & INHERITED_ACE),
                    "mask": int(ace.Mask),
                    "mask_hex": hex(int(ace.Mask)),
                    "sid_valid": sid_valid,
                    "sid": ace_sid,
                }
            )

        return {
            "rc_get": rc_get,
            "dacl_present": True,
            "owner_valid_sid": owner_valid,
            "owner_sid": owner_sid,
            "sd_control_hex": hex(sd_control),
            "se_dacl_protected": dacl_protected,
            "acl_info_ok": True,
            "ace_count": int(acl_info.AceCount),
            "aces": aces,
        }
    finally:
        kernel32.LocalFree(out_sd)


def verify_exact_ace_multiset(aces: list[dict], expected_tuples: list[tuple[str, int, int, int]]) -> dict:
    """Verify exact 1-to-1 multiset match of (sid, ace_type, mask, ace_flags) with zero extras/duplicates."""
    malformed = [a for a in aces if not a.get("get_ace_ok") or not a.get("sid_valid") or a.get("sid") is None]
    if malformed:
        return {"exact_match": False, "reason": "malformed_or_invalid_sid_ace", "malformed_count": len(malformed)}

    observed = [(a["sid"], a["ace_type"], a["mask"], a["ace_flags"]) for a in aces]
    exact = sorted(observed) == sorted(expected_tuples)
    return {
        "exact_match": exact,
        "observed_count": len(observed),
        "expected_count": len(expected_tuples),
        "unexpected_or_extra": sorted(set(observed) - set(expected_tuples)),
        "missing": sorted(set(expected_tuples) - set(observed)),
    }


def run_dep_5b_02() -> dict:
    result = {
        "dependency": "DEP-5B-02",
        "scope_note": "Tested strictly against llama-server.exe 1.1.0-dev build 12864 in --models-dir router mode over 127.0.0.1.",
        "started_at": now_iso(),
        "mem_before": get_memory_snapshot(),
    }
    if result["mem_before"].get("avail_phys_mib", 0) < 2048:
        result["status"] = "ABORTED_LOW_MEMORY"
        return result

    key_a = secrets.token_hex(32)
    key_b = secrets.token_hex(32)
    key_file = os.path.join(RUN_DIR, f"probe_{secrets.token_hex(8)}.key")
    stdout_log = os.path.join(LOGS_DIR, "server_stdout.log")
    stderr_log = os.path.join(LOGS_DIR, "server_stderr.log")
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

    f_out = open(stdout_log, "w", encoding="utf-8", errors="replace")
    f_err = open(stderr_log, "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(cmd, stdout=f_out, stderr=f_err)
    result["pid"] = proc.pid
    try:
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
            result["conclusion"] = "INCONCLUSIVE"
            return result

        p1_no_key = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=None)
        p1_key_a = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_a)
        p1_key_b = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_b)

        with open(key_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(key_b + "\n")
        time.sleep(0.5)
        p2_key_a = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_a)
        p2_key_b = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_b)

        os.remove(key_file)
        time.sleep(0.5)
        p3_key_a = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_a)
        p3_key_b = http_get(f"http://127.0.0.1:{port}/v1/models", bearer=key_b)

        result["observations"] = {
            "phase1_initial": {"no_key": p1_no_key, "key_a": p1_key_a, "key_b": p1_key_b},
            "phase2_after_overwrite_to_key_b": {"key_a": p2_key_a, "key_b": p2_key_b},
            "phase3_after_delete": {"key_a": p3_key_a, "key_b": p3_key_b},
        }

        expected_p1 = (p1_no_key[0] in (401, 403)) and (p1_key_a[0] == 200) and (p1_key_b[0] in (401, 403))
        all_codes = [p1_no_key[0], p1_key_a[0], p1_key_b[0], p2_key_a[0], p2_key_b[0], p3_key_a[0], p3_key_b[0]]
        any_http_err = any(c <= 0 or c >= 500 for c in all_codes)

        if any_http_err or not expected_p1:
            result["conclusion"] = "INCONCLUSIVE"
            result["status"] = "INCONCLUSIVE"
        elif p2_key_a[0] == 200 and p2_key_b[0] in (401, 403) and p3_key_a[0] == 200 and p3_key_b[0] in (401, 403):
            result["conclusion"] = "READ_ONCE_AT_STARTUP"
            result["status"] = "PASS"
        elif p2_key_b[0] == 200 and p2_key_a[0] in (401, 403):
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
        f_out.close()
        f_err.close()
        with open(stderr_log, "r", encoding="utf-8", errors="replace") as ferr_read:
            stderr_txt = ferr_read.read()
        result["proc_returncode"] = proc.returncode
        result["exit_verification"] = verify_process_exited(proc.pid)
        result["stderr_tail"] = stderr_txt[-800:]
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

    # 1. Option C DACL via SetNamedSecurityInfoW + exact ACE tuple verification + icacls
    user_sid_str = get_current_user_sid_str()
    option_c_sids = [user_sid_str, "S-1-5-18", "S-1-5-32-544"]  # Current user, SYSTEM, BUILTIN\Administrators
    sids = []
    for s in option_c_sids:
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
    if new_dacl.value:
        kernel32.LocalFree(new_dacl)
    for psid in sids:
        kernel32.LocalFree(psid)

    dir_acl = inspect_dacl_aces(RUN_DIR)
    child_key = os.path.join(RUN_DIR, "dacl_child_test.key")
    with open(child_key, "w", encoding="utf-8") as fh:
        fh.write("disposable\n")
    child_acl = inspect_dacl_aces(child_key)

    icacls_dir = subprocess.run(["icacls", RUN_DIR], capture_output=True, text=True)
    icacls_child = subprocess.run(["icacls", child_key], capture_output=True, text=True)

    # Expected exact directory ACE layout (6 ACEs):
    # For each Option C SID, Windows expands GENERIC_ALL + SUB_CONTAINERS_AND_OBJECTS_INHERIT into:
    #   (1) Direct directory ACE: (sid, ACCESS_ALLOWED_ACE_TYPE=0, FILE_ALL_ACCESS=0x1f01ff, flags=0x00)
    #   (2) Inherit-only ACE:     (sid, ACCESS_ALLOWED_ACE_TYPE=0, GENERIC_ALL=0x10000000, flags=0x0b)
    expected_dir_tuples = []
    expected_child_tuples = []
    for sid in option_c_sids:
        expected_dir_tuples.append((sid, ACCESS_ALLOWED_ACE_TYPE, FILE_ALL_ACCESS, 0x00))
        expected_dir_tuples.append((sid, ACCESS_ALLOWED_ACE_TYPE, GENERIC_ALL, DIR_INHERIT_ONLY_FLAGS))
        expected_child_tuples.append((sid, ACCESS_ALLOWED_ACE_TYPE, FILE_ALL_ACCESS, INHERITED_ACE))

    dir_ace_check = (
        verify_exact_ace_multiset(dir_acl.get("aces", []), expected_dir_tuples)
        if dir_acl.get("acl_info_ok")
        else {"exact_match": False, "reason": "acl_info_unavailable"}
    )
    child_ace_check = (
        verify_exact_ace_multiset(child_acl.get("aces", []), expected_child_tuples)
        if child_acl.get("acl_info_ok")
        else {"exact_match": False, "reason": "acl_info_unavailable"}
    )

    out_dacl_neg = ctypes.c_void_p()
    out_sd_neg = ctypes.c_void_p()
    rc_missing = advapi32.GetNamedSecurityInfoW(
        os.path.join(RUN_DIR, "does_not_exist.key"),
        SE_FILE_OBJECT,
        DACL_SECURITY_INFORMATION,
        None,
        None,
        ctypes.byref(out_dacl_neg),
        None,
        ctypes.byref(out_sd_neg),
    )

    dir_ok = (
        dir_acl.get("rc_get") == 0
        and dir_acl.get("dacl_present") is True
        and dir_acl.get("se_dacl_protected") is True
        and dir_acl.get("owner_valid_sid") is True
        and dir_acl.get("owner_sid") == user_sid_str
        and dir_ace_check.get("exact_match") is True
    )
    child_ok = (
        child_acl.get("rc_get") == 0
        and child_acl.get("dacl_present") is True
        and child_acl.get("owner_valid_sid") is True
        and child_acl.get("owner_sid") == user_sid_str
        and child_ace_check.get("exact_match") is True
    )
    icacls_ok = (icacls_dir.returncode == 0) and (icacls_child.returncode == 0)

    if rc_acl == 0 and rc_set == 0 and dir_ok and child_ok and icacls_ok and rc_missing == 2:
        dacl_status = "PASS"
    elif not dir_acl.get("acl_info_ok") or not child_acl.get("acl_info_ok") or not icacls_ok:
        dacl_status = "INCONCLUSIVE"
    else:
        dacl_status = "FAIL"

    result["tests"]["dacl_option_c"] = {
        "status": dacl_status,
        "SetEntriesInAclW_rc": rc_acl,
        "SetNamedSecurityInfoW_rc": rc_set,
        "expected_owner_sid": user_sid_str,
        "expected_option_c_sids": option_c_sids,
        "dir_acl": dir_acl,
        "dir_exact_ace_check": dir_ace_check,
        "child_acl": child_acl,
        "child_exact_ace_check": child_ace_check,
        "dir_assertions_ok": dir_ok,
        "child_assertions_ok": child_ok,
        "icacls_dir_rc": icacls_dir.returncode,
        "icacls_dir_stdout": icacls_dir.stdout.strip(),
        "icacls_child_rc": icacls_child.returncode,
        "icacls_child_stdout": icacls_child.stdout.strip(),
        "missing_path_rc": rc_missing,
    }

    # 2. Atomic rename (MoveFileExW) with explicit CreateFileW handle validity checks
    active_log = os.path.join(LOGS_DIR, "probe_active.log")
    rotated_log = os.path.join(LOGS_DIR, "probe_active.1.log")
    with open(active_log, "w", encoding="utf-8") as fh:
        fh.write("line1\n")

    ok_closed = bool(kernel32.MoveFileExW(active_log, rotated_log, MOVEFILE_REPLACE_EXISTING))
    err_closed = 0 if ok_closed else ctypes.get_last_error()

    with open(active_log, "w", encoding="utf-8") as fh:
        fh.write("line2\n")

    h_no_del = kernel32.CreateFileW(
        active_log, GENERIC_READ, FILE_SHARE_READ, None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None
    )
    h_no_del_valid = h_no_del not in (None, 0, INVALID_HANDLE_VALUE)
    h_no_del_open_err = 0 if h_no_del_valid else ctypes.get_last_error()
    ok_locked = None
    err_locked = None
    try:
        if h_no_del_valid:
            ok_locked = bool(kernel32.MoveFileExW(active_log, rotated_log, MOVEFILE_REPLACE_EXISTING))
            err_locked = 0 if ok_locked else ctypes.get_last_error()
    finally:
        if h_no_del_valid:
            kernel32.CloseHandle(h_no_del)

    h_with_del = kernel32.CreateFileW(
        active_log,
        GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_ATTRIBUTE_NORMAL,
        None,
    )
    h_with_del_valid = h_with_del not in (None, 0, INVALID_HANDLE_VALUE)
    h_with_del_open_err = 0 if h_with_del_valid else ctypes.get_last_error()
    ok_shared_del = None
    err_shared_del = None
    try:
        if h_with_del_valid:
            ok_shared_del = bool(kernel32.MoveFileExW(active_log, rotated_log, MOVEFILE_REPLACE_EXISTING))
            err_shared_del = 0 if ok_shared_del else ctypes.get_last_error()
    finally:
        if h_with_del_valid:
            kernel32.CloseHandle(h_with_del)

    if not h_no_del_valid or not h_with_del_valid:
        rename_status = "INCONCLUSIVE"
    elif ok_closed and (ok_locked is False) and (err_locked == 32) and (ok_shared_del is True):
        rename_status = "PASS"
    else:
        rename_status = "FAIL"

    result["tests"]["atomic_rename"] = {
        "status": rename_status,
        "closed_handle_rename": {"ok": ok_closed, "win_error": err_closed},
        "open_handle_without_share_delete": {
            "share_flags": "FILE_SHARE_READ",
            "handle_valid": h_no_del_valid,
            "open_win_error": h_no_del_open_err,
            "rename_ok": ok_locked,
            "rename_win_error": err_locked,
        },
        "open_handle_with_share_delete": {
            "share_flags": "FILE_SHARE_READ | FILE_SHARE_DELETE",
            "handle_valid": h_with_del_valid,
            "open_win_error": h_with_del_open_err,
            "rename_ok": ok_shared_del,
            "rename_win_error": err_shared_del,
        },
    }

    # 3. FlushFileBuffers with explicit WriteFile return + bytes_written checks
    flush_target = os.path.join(LOGS_DIR, "flush_test.log")
    payload = b"flush-probe-line\n"
    buf = ctypes.create_string_buffer(payload, len(payload))
    h_write = kernel32.CreateFileW(
        flush_target, GENERIC_WRITE | GENERIC_READ, FILE_SHARE_READ, None, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, None
    )
    h_write_valid = h_write not in (None, 0, INVALID_HANDLE_VALUE)
    ok_write = False
    err_write = None
    bytes_written = 0
    ok_flush_write = None
    err_flush_write = None
    try:
        if h_write_valid:
            dw_written = wintypes.DWORD(0)
            ok_write = bool(kernel32.WriteFile(h_write, buf, len(payload), ctypes.byref(dw_written), None))
            err_write = 0 if ok_write else ctypes.get_last_error()
            bytes_written = int(dw_written.value)
            if ok_write and bytes_written == len(payload):
                ok_flush_write = bool(kernel32.FlushFileBuffers(h_write))
                err_flush_write = 0 if ok_flush_write else ctypes.get_last_error()
    finally:
        if h_write_valid:
            kernel32.CloseHandle(h_write)

    h_ro = kernel32.CreateFileW(
        flush_target, GENERIC_READ, FILE_SHARE_READ, None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None
    )
    h_ro_valid = h_ro not in (None, 0, INVALID_HANDLE_VALUE)
    ok_flush_ro = None
    err_flush_ro = None
    try:
        if h_ro_valid:
            ok_flush_ro = bool(kernel32.FlushFileBuffers(h_ro))
            err_flush_ro = 0 if ok_flush_ro else ctypes.get_last_error()
    finally:
        if h_ro_valid:
            kernel32.CloseHandle(h_ro)

    if not h_write_valid or not h_ro_valid or not ok_write or bytes_written != len(payload):
        flush_status = "INCONCLUSIVE"
    elif (ok_flush_write is True) and (ok_flush_ro is False) and (err_flush_ro == 5):
        flush_status = "PASS"
    else:
        flush_status = "FAIL"

    result["tests"]["flush_file_buffers"] = {
        "status": flush_status,
        "api_level_only_note": "API return values do not prove physical disk/SSD persistence against hardware write-cache power loss.",
        "writable_handle": {
            "handle_valid": h_write_valid,
            "write_ok": ok_write,
            "write_win_error": err_write,
            "bytes_expected": len(payload),
            "bytes_written": bytes_written,
            "flush_ok": ok_flush_write,
            "flush_win_error": err_flush_write,
        },
        "readonly_handle_negative": {
            "handle_valid": h_ro_valid,
            "flush_ok": ok_flush_ro,
            "flush_win_error": err_flush_ro,
        },
    }
    result["mem_after"] = get_memory_snapshot()
    result["finished_at"] = now_iso()
    return result


def main() -> int:
    if os.path.exists(PROBE_ROOT):
        print(
            json.dumps(
                {
                    "status": "ABORTED_PREEXISTING_PROBE_ROOT",
                    "probe_root": PROBE_ROOT,
                    "created_by_this_run": False,
                    "cleanup": {"attempted": False, "status": "SKIPPED_NOT_OWNED_BY_RUN"},
                },
                indent=2,
            )
        )
        return 2

    created_by_this_run = False
    probe_exception = None
    report = {
        "python_version": sys.version,
        "os_version": f"{sys.getwindowsversion().major}.{sys.getwindowsversion().minor}.{sys.getwindowsversion().build}",
        "probe_root": PROBE_ROOT,
        "created_by_this_run": False,
        "started_at": now_iso(),
        "dep_5b_02": None,
        "dep_5b_03": None,
        "probe_exception": None,
        "cleanup": {},
    }
    try:
        os.mkdir(PROBE_ROOT)
        created_by_this_run = True
        report["created_by_this_run"] = True
        os.mkdir(RUN_DIR)
        os.mkdir(LOGS_DIR)
        os.mkdir(EMPTY_MODELS_DIR)

        report["dep_5b_02"] = run_dep_5b_02()
        report["dep_5b_03"] = run_dep_5b_03()
    except Exception as exc:  # noqa: BLE001
        probe_exception = repr(exc)
        report["probe_exception"] = probe_exception
    finally:
        cleanup_ok = False
        cleanup_err = None
        if created_by_this_run and os.path.exists(PROBE_ROOT):
            try:
                shutil.rmtree(PROBE_ROOT)
                cleanup_ok = not os.path.exists(PROBE_ROOT)
            except Exception as exc:  # noqa: BLE001
                cleanup_err = repr(exc)
        report["cleanup"] = {
            "created_by_this_run": created_by_this_run,
            "probe_root_removed": not os.path.exists(PROBE_ROOT),
            "cleanup_ok": cleanup_ok,
            "cleanup_error": cleanup_err,
            "best_effort_only": True,
        }
        report["finished_at"] = now_iso()

    print(json.dumps(report, indent=2))
    return 1 if probe_exception is not None else 0


if __name__ == "__main__":
    raise SystemExit(main())
