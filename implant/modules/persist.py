"""유지 (Run 키 + Startup 폴더)."""
import os
import sys
from typing import Dict


def _get_exe_path() -> str:
    """현재 실행 파일 경로."""
    if getattr(sys, "frozen", False):
        return sys.executable
    return os.path.abspath(__file__)


def _run_key_path() -> str:
    return os.path.join(
        os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
        "Microsoft", "Windows", "Start Menu", "Programs", "Startup",
    )


def persist() -> Dict:
    """Run 키 + Startup 폴더에 등록."""
    exe = _get_exe_path()
    results = {}

    # 1. Run 키 (HKCU)
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE,
        )
        winreg.SetValueEx(key, "WindowsUpdate", 0, winreg.REG_SZ, f'"{exe}"')
        winreg.CloseKey(key)
        results["run_key"] = "ok"
    except Exception as e:
        results["run_key"] = f"err: {e}"

    # 2. Startup 폴더
    try:
        startup = _run_key_path()
        os.makedirs(startup, exist_ok=True)
        lnk = os.path.join(startup, "WindowsUpdate.lnk")
        # .lnk 생성 (pywin32)
        try:
            import pythoncom
            from win32com.client import Dispatch
            pythoncom.CoInitialize()
            shell = Dispatch("WScript.Shell")
            link = shell.CreateShortcut(lnk)
            link.TargetPath = exe
            link.Save()
            results["startup"] = "ok"
        except ImportError:
            # .lnk 없이 .bat 폴백
            bat = os.path.join(startup, "WindowsUpdate.bat")
            with open(bat, "w") as f:
                f.write(f'@echo off\nstart "" "{exe}"\n')
            results["startup"] = "bat_fallback"
    except Exception as e:
        results["startup"] = f"err: {e}"

    return results


def unpersist() -> Dict:
    """Run 키 + Startup 폴더에서 제거."""
    results = {}

    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE,
        )
        try:
            winreg.DeleteValue(key, "WindowsUpdate")
            results["run_key"] = "removed"
        except FileNotFoundError:
            results["run_key"] = "not_found"
        winreg.CloseKey(key)
    except Exception as e:
        results["run_key"] = f"err: {e}"

    try:
        startup = _run_key_path()
        for name in ("WindowsUpdate.lnk", "WindowsUpdate.bat"):
            p = os.path.join(startup, name)
            if os.path.exists(p):
                os.remove(p)
                results["startup"] = "removed"
        if "startup" not in results:
            results["startup"] = "not_found"
    except Exception as e:
        results["startup"] = f"err: {e}"

    return results
