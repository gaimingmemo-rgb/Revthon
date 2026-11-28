"""
Revthon Standard Library // Sys
===============================
Windows system interaction, registry management, clipboard, and processes.
"""

import os
import sys
import subprocess
import winreg
from typing import Optional

def get_env(key: str, default: str = "") -> str:
    return os.environ.get(key, default)

def set_env(key: str, val: str):
    os.environ[key] = val

def reg_read(root: str, subkey: str, value_name: str = "") -> Optional[str]:
    """Read a Windows registry key value."""
    root_map = {
        "HKCR": winreg.HKEY_CLASSES_ROOT,
        "HKCU": winreg.HKEY_CURRENT_USER,
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
    }
    hroot = root_map.get(root.upper(), winreg.HKEY_CURRENT_USER)
    try:
        with winreg.OpenKey(hroot, subkey, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, value_name)
            return val
    except Exception:
        return None

def reg_write(root: str, subkey: str, value_name: str, value: str, reg_type=winreg.REG_SZ):
    """Write to a Windows registry key."""
    root_map = {
        "HKCR": winreg.HKEY_CLASSES_ROOT,
        "HKCU": winreg.HKEY_CURRENT_USER,
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
    }
    hroot = root_map.get(root.upper(), winreg.HKEY_CURRENT_USER)
    with winreg.CreateKey(hroot, subkey) as key:
        winreg.SetValueEx(key, value_name, 0, reg_type, value)

def alert(message: str, title: str = "Revthon"):
    """Show a Windows native message box."""
    import ctypes
    ctypes.windll.user32.MessageBoxW(0, message, title, 0x40 | 0x1)

def speak(text: str):
    """VBScript / SAPI Voice synthesis."""
    from revthon.runtime import vbs
    escaped = text.replace('"', '""')
    vbs(f'CreateObject("SAPI.SpVoice").Speak "{escaped}"')
