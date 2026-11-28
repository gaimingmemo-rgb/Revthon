"""
Revthon Installer & Windows Integration Engine
==============================================
Registers Revthon into Windows:
- Adds Revthon bin to user PATH
- Associates .rev and .ztr file types with Revthon runtime
- Adds Context Menu options: "Run with Revthon"
- Links project icons and desktop shortcuts
"""

import os
import sys
from pathlib import Path

# Ensure revthon root is in sys.path
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import winreg
from revthon.runtime import AnsiColors, echo

REVTHON_ROOT = Path("C:/Users/ZarTo/Project Revision/Revthon").resolve()
BIN_DIR = REVTHON_ROOT / "bin"
ICON_PATH = REVTHON_ROOT / "assets" / "revthon.ico"
PYTHON_EXE = sys.executable

def add_to_user_path(directory: str):
    """Adds directory to User PATH environment variable."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment", 0, winreg.KEY_ALL_ACCESS) as key:
            try:
                current_path, _ = winreg.QueryValueEx(key, "Path")
            except FileNotFoundError:
                current_path = ""

            paths = [p.strip() for p in current_path.split(";") if p.strip()]
            if directory not in paths:
                paths.append(directory)
                new_path = ";".join(paths)
                winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, new_path)
                echo(f"{AnsiColors.GREEN}✓ Added to User PATH: {directory}{AnsiColors.RESET}")
            else:
                echo(f"{AnsiColors.GRAY}• Already in PATH: {directory}{AnsiColors.RESET}")
    except Exception as e:
        echo(f"{AnsiColors.CRIMSON}Warning setting PATH: {e}{AnsiColors.RESET}")

def register_file_association(extension: str, prog_id: str, description: str, icon_file: str, command: str):
    """Associates file extension in HKCU\Software\Classes."""
    try:
        base_path = r"Software\Classes"
        
        # 1. Extension key -> prog_id
        ext_key_path = f"{base_path}\\{extension}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, ext_key_path) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, prog_id)

        # 2. ProgID key
        prog_key_path = f"{base_path}\\{prog_id}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, prog_key_path) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, description)

        # 3. DefaultIcon
        if icon_file and os.path.exists(icon_file):
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{prog_key_path}\\DefaultIcon") as k:
                winreg.SetValueEx(k, "", 0, winreg.REG_SZ, icon_file)

        # 4. Open command
        shell_open = f"{prog_key_path}\\shell\\open\\command"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, shell_open) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, command)

        # 5. Context menu: "Run with Revthon"
        run_with = f"{prog_key_path}\\shell\\Run with Revthon\\command"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, run_with) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, command)

        echo(f"{AnsiColors.GREEN}✓ Registered file association for {extension} ({prog_id}){AnsiColors.RESET}")
    except Exception as e:
        echo(f"{AnsiColors.CRIMSON}Warning setting file association {extension}: {e}{AnsiColors.RESET}")

def install_system():
    echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}╔══════════════════════════════════════════════════════════════╗{AnsiColors.RESET}")
    echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}║             REVTHON // SYSTEM INSTALLATION WIZARD            ║{AnsiColors.RESET}")
    echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}╚══════════════════════════════════════════════════════════════╝{AnsiColors.RESET}\n")

    # 1. Ensure bin scripts exist
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    revthon_bat = BIN_DIR / "revthon.bat"
    rev_bat = BIN_DIR / "rev.bat"

    cli_script = str(REVTHON_ROOT / "revthon" / "cli.py")
    bat_content = f'@echo off\n"{PYTHON_EXE}" "{cli_script}" %*\n'

    with open(revthon_bat, 'w', encoding='utf-8') as f:
        f.write(bat_content)

    with open(rev_bat, 'w', encoding='utf-8') as f:
        f.write(bat_content)

    echo(f"{AnsiColors.GREEN}✓ Created CLI launchers: 'revthon.bat' and 'rev.bat'{AnsiColors.RESET}")

    # 2. Add to PATH
    add_to_user_path(str(BIN_DIR))

    # 3. Register .rev association
    cmd_string = f'"{PYTHON_EXE}" "{cli_script}" run "%1" %*'
    icon_str = str(ICON_PATH) if ICON_PATH.exists() else ""
    register_file_association(".rev", "RevthonScript", "Revthon Source File", icon_str, cmd_string)

    # 4. Upgrade .ztr association to run with Revthon
    register_file_association(".ztr", "RevthonZtr", "Revthon Multiversal File (.ztr)", icon_str, cmd_string)

    echo(f"\n{AnsiColors.CYAN}★ Revthon is now fully installed and registered across Windows!{AnsiColors.RESET}")
    echo(f"{AnsiColors.GRAY}You can now run 'revthon' or 'rev' in any Command Prompt or PowerShell!{AnsiColors.RESET}\n")

if __name__ == "__main__":
    install_system()
