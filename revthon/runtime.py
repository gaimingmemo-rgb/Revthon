"""
Revthon Runtime Engine
======================
Execution environment for Revthon programs.
Provides multiversal runtime primitives:
- echo / println / print (Rich & ANSI formatted)
- sh / bat (Batch & Shell command execution)
- vbs (Windows VBScript execution via WSH/CScript)
- hta (HTML Application launcher via MSHTA)
- gui (Modern Cyberpunk Reactive UI)
- game (3D Ursina/Panda3D Open World)
- rev.* standard library modules
"""

import os
import sys
import math
import random
import tempfile
import subprocess
import threading
from pathlib import Path
from rich.console import Console

# Initialize high-performance Rich console with clean Windows terminal handling
console = Console(highlight=False)

class AnsiColors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    CRIMSON = "\033[38;2;255;30;56m"
    CYAN = "\033[38;2;0;229;255m"
    YELLOW = "\033[38;2;255;215;0m"
    GREEN = "\033[38;2;0;230;118m"
    GRAY = "\033[38;2;140;145;155m"

def echo(*args, **kwargs):
    """Smart output formatting using Rich."""
    sep = kwargs.get('sep', ' ')
    end = kwargs.get('end', '\n')
    msg = sep.join(str(a) for a in args)
    # Check if string contains rich markup or plain text
    try:
        console.print(msg, end=end)
    except Exception:
        sys.stdout.write(msg + end)
        sys.stdout.flush()

println = echo
print = echo
print_alias = echo

def sh(cmd_or_script: str, capture: bool = False, timeout: int = None):
    """Execute batch / shell commands natively."""
    cmd_or_script = cmd_or_script.strip()
    if not cmd_or_script:
        return ""
    
    if "\n" in cmd_or_script:
        with tempfile.NamedTemporaryFile('w', suffix='.bat', delete=False, encoding='utf-8') as f:
            f.write("@echo off\n" + cmd_or_script + "\n")
            temp_path = f.name
        try:
            if capture:
                res = subprocess.run(["cmd.exe", "/c", temp_path], capture_output=True, text=True, timeout=timeout)
                return res.stdout.strip()
            else:
                return subprocess.run(["cmd.exe", "/c", temp_path], timeout=timeout).returncode
        finally:
            try:
                os.remove(temp_path)
            except Exception:
                pass
    else:
        if capture:
            res = subprocess.run(["cmd.exe", "/c", cmd_or_script], capture_output=True, text=True, timeout=timeout)
            return res.stdout.strip()
        else:
            return subprocess.run(["cmd.exe", "/c", cmd_or_script], timeout=timeout).returncode

bat = sh

def vbs(script_text: str, capture: bool = False):
    """Execute VBScript dynamically via Windows cscript engine."""
    with tempfile.NamedTemporaryFile('w', suffix='.vbs', delete=False, encoding='utf-8') as f:
        f.write(script_text)
        temp_vbs = f.name

    try:
        if capture:
            res = subprocess.run(["cscript.exe", "//nologo", temp_vbs], capture_output=True, text=True)
            return res.stdout.strip()
        else:
            return subprocess.run(["cscript.exe", "//nologo", temp_vbs]).returncode
    finally:
        try:
            os.remove(temp_vbs)
        except Exception:
            pass

def hta(html_content: str, wait: bool = False):
    """Launch an HTA window."""
    with tempfile.NamedTemporaryFile('w', suffix='.hta', delete=False, encoding='utf-8') as f:
        if "<html" not in html_content.lower():
            wrapped = f"""
            <html>
            <head>
            <title>Revthon HTA Window</title>
            <HTA:APPLICATION APPLICATIONNAME="RevthonHTA" BORDER="thin" CAPTION="yes" SHOWINTASKBAR="yes" SYSMENU="yes">
            <style>
                body {{ background: #08090c; color: #e8eaf0; font-family: 'Segoe UI', sans-serif; padding: 24px; }}
                h1 {{ color: #ff1e38; margin-top: 0; }}
                button {{ background: #ff1e38; color: #fff; border: none; padding: 8px 16px; cursor: pointer; border-radius: 4px; }}
                button:hover {{ background: #ff3a52; }}
            </style>
            </head>
            <body>
            {html_content}
            </body>
            </html>
            """
            f.write(wrapped)
        else:
            f.write(html_content)
        temp_hta = f.name

    def _launcher():
        subprocess.run(["mshta.exe", temp_hta])
        try:
            os.remove(temp_hta)
        except Exception:
            pass

    if wait:
        _launcher()
    else:
        t = threading.Thread(target=_launcher, daemon=True)
        t.start()
    return True

def gui(ui_title_or_code: str = "Revthon UI", **kwargs):
    """Launch a high-performance Cyberpunk GUI application."""
    from revthon.stdlib.ui import QuickWindow
    return QuickWindow.show(ui_title_or_code, **kwargs)

def game(script_or_fn = None, **kwargs):
    """Launch the built-in 3D game engine."""
    from revthon.stdlib.game import launch_gta_world
    return launch_gta_world(script_or_fn=script_or_fn, **kwargs)

# ── Standard Library Namespace Object ──────────────────────────────────────────

class RevNamespace:
    @property
    def core(self):
        import revthon.stdlib.core as core_mod
        return core_mod

    @property
    def sys(self):
        import revthon.stdlib.sys_ops as sys_mod
        return sys_mod

    @property
    def ui(self):
        import revthon.stdlib.ui as ui_mod
        return ui_mod

    @property
    def game(self):
        import revthon.stdlib.game as game_mod
        return game_mod

    @property
    def net(self):
        import revthon.stdlib.net as net_mod
        return net_mod

rev = RevNamespace()

class RevRuntime:
    """Evaluates and manages the runtime state."""
    def __init__(self):
        self.globals = {
            "rev": rev,
            "echo": echo,
            "println": println,
            "print": print_alias,
            "sh": sh,
            "bat": bat,
            "vbs": vbs,
            "hta": hta,
            "gui": gui,
            "game": game,
            "math": math,
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "pi": math.pi,
            "random": random,
            "__name__": "__main__",
        }

    def execute(self, py_code: str, filename: str = "<revthon>", custom_globals: dict = None):
        if custom_globals:
            self.globals.update(custom_globals)
        compiled = compile(py_code, filename, 'exec')
        exec(compiled, self.globals)
        return self.globals
