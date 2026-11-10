"""프로세스 목록/종료."""
import os
import signal
import subprocess
from typing import List, Dict


def list_processes() -> List[Dict]:
    """프로세스 목록 (psutil → tasklist → ps 폴백)."""
    try:
        import psutil
        out = []
        for p in psutil.process_iter(["pid", "name", "username", "memory_info"]):
            try:
                out.append({
                    "pid": p.pid,
                    "name": p.name(),
                    "user": p.username(),
                    "mem_mb": p.memory_info().rss // (1024 * 1024),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return out
    except ImportError:
        if os.name == "nt":
            return _tasklist()
        return _ps()


def _tasklist() -> List[Dict]:
        """tasklist 폴백 (Windows)."""
        try:
            r = subprocess.run(
                ["tasklist", "/fo", "csv", "/nh"],
                capture_output=True, text=True, timeout=10,
            )
            out = []
            for line in r.stdout.strip().splitlines():
                parts = [p.strip('"') for p in line.split(",")]
                if len(parts) >= 2:
                    out.append({
                        "name": parts[0],
                        "pid": int(parts[1]) if parts[1].isdigit() else 0,
                    })
            return out
        except Exception as e:
            return [{"error": str(e)}]


def _ps() -> List[Dict]:
    """ps 폴백 (macOS/Linux)."""
    try:
        r = subprocess.run(
            ["ps", "-eo", "pid,comm"],
            capture_output=True, text=True, timeout=10,
        )
        out = []
        for line in r.stdout.strip().splitlines()[1:]:
            parts = line.split(None, 1)
            if len(parts) == 2:
                out.append({"pid": int(parts[0]), "name": parts[1]})
        return out
    except Exception as e:
        return [{"error": str(e)}]


def kill_process(pid: int) -> Dict:
    """프로세스 종료."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)],
                           capture_output=True, timeout=10)
        else:
            os.kill(pid, signal.SIGTERM)
        return {"ok": True, "pid": pid}
    except Exception as e:
        return {"error": str(e)}
