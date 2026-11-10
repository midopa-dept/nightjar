"""시스템 정보 수집."""
import platform
import socket
import os
import subprocess
from dataclasses import dataclass, asdict


def collect() -> dict:
    """시스템 정보 수집."""
    info = {
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "arch": platform.machine(),
        "hostname": socket.gethostname(),
        "username": os.environ.get("USERNAME", os.environ.get("USER", "")),
        "python": platform.python_version(),
        "ip": _get_ip(),
        "mac": _get_mac(),
        "cpus": os.cpu_count(),
        "mem_mb": _get_mem(),
        "uptime_s": _get_uptime(),
    }
    return info


def _get_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return socket.gethostbyname(socket.gethostname())


def _get_mac() -> str:
    try:
        import uuid
        return ":".join(f"{b:02x}" for b in uuid.getnode().to_bytes(6, "big"))
    except Exception:
        return ""


def _get_mem() -> int:
    try:
        if os.name == "nt":
            import ctypes
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalExtended", ctypes.c_ulonglong),
                    ("ullAvailExtended", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return int(stat.ullTotalPhys) // (1024 * 1024)
        else:
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 0


def _get_uptime() -> float:
    try:
        if os.name == "nt":
            import ctypes
            return ctypes.windll.kernel32.GetTickCount64() / 1000.0
        else:
            with open("/proc/uptime") as f:
                return float(f.read().split()[0])
    except Exception:
        return 0
