"""Windows-only job ownership for a controller and its descendants."""

import ctypes
from ctypes import wintypes
from pathlib import Path
import runpy
import sys
import time
from uuid import uuid4


class BasicLimits(ctypes.Structure):
    _fields_ = [
        ("process_time", ctypes.c_int64),
        ("job_time", ctypes.c_int64),
        ("flags", wintypes.DWORD),
        ("min_working_set", ctypes.c_size_t),
        ("max_working_set", ctypes.c_size_t),
        ("active_limit", wintypes.DWORD),
        ("affinity", ctypes.c_size_t),
        ("priority", wintypes.DWORD),
        ("scheduling", wintypes.DWORD),
    ]


class ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("basic", BasicLimits),
        ("io_counters", ctypes.c_uint64 * 6),
        ("memory_limits", ctypes.c_size_t * 4),
    ]


class Accounting(ctypes.Structure):
    _fields_ = [
        ("times", ctypes.c_int64 * 4),
        ("page_faults", wintypes.DWORD),
        ("total", wintypes.DWORD),
        ("active", wintypes.DWORD),
        ("terminated", wintypes.DWORD),
    ]


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
for name, result, arguments in (
    ("CreateJobObjectW", wintypes.HANDLE, (wintypes.LPVOID, wintypes.LPCWSTR)),
    ("OpenJobObjectW", wintypes.HANDLE, (wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR)),
    ("GetCurrentProcess", wintypes.HANDLE, ()),
    ("AssignProcessToJobObject", wintypes.BOOL, (wintypes.HANDLE, wintypes.HANDLE)),
    (
        "SetInformationJobObject",
        wintypes.BOOL,
        (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD),
    ),
    (
        "QueryInformationJobObject",
        wintypes.BOOL,
        (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD, wintypes.LPVOID),
    ),
    ("TerminateJobObject", wintypes.BOOL, (wintypes.HANDLE, wintypes.UINT)),
    ("CloseHandle", wintypes.BOOL, (wintypes.HANDLE,)),
):
    function = getattr(kernel, name)
    function.restype = result
    function.argtypes = arguments


def checked(result):
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())
    return result


class ControllerJob:
    def __init__(self):
        self.name = f"Local\\STLINK-controller-{uuid4()}"
        self.handle = checked(kernel.CreateJobObjectW(None, self.name))
        limits = ExtendedLimits()
        limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        try:
            checked(
                kernel.SetInformationJobObject(
                    self.handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)
                )
            )
        except BaseException:
            self.close()
            raise

    def active(self):
        accounting = Accounting()
        checked(
            kernel.QueryInformationJobObject(
                self.handle, 1, ctypes.byref(accounting), ctypes.sizeof(accounting), None
            )
        )
        return accounting.active

    def terminate(self):
        checked(kernel.TerminateJobObject(self.handle, 1))
        deadline = time.monotonic() + 5
        while self.active():
            if time.monotonic() >= deadline:
                raise TimeoutError("Controller job did not become empty")
            time.sleep(0.01)

    def close(self):
        checked(kernel.CloseHandle(self.handle))


def run_controller(name, script):
    # Enroll the interpreter itself, even when a Windows venv launcher sits above it.
    handle = checked(kernel.OpenJobObjectW(0x0001, False, name))  # JOB_OBJECT_ASSIGN_PROCESS
    try:
        checked(kernel.AssignProcessToJobObject(handle, kernel.GetCurrentProcess()))
    finally:
        checked(kernel.CloseHandle(handle))
    sys.argv[:] = [script]
    sys.path[0] = str(Path(script).parent)
    runpy.run_path(script, run_name="__main__")


if __name__ == "__main__":
    run_controller(*sys.argv[1:])
