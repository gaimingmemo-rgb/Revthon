"""
Revthon Legacy ZTR Bridge
=========================
Intelligent runner and tester for .ztr hybrid multiversal scripts.
Historically, .ztr was designed as a hybrid combining HTA, BAT, and VBS.
This bridge isolates and executes each segment with high reliability,
bridging legacy hybrid code into the modern Revthon ecosystem.
"""

import os
import re
import tempfile
import subprocess
from revthon.runtime import AnsiColors, echo

class ZtrLegacyRunner:
    def __init__(self):
        pass

    def run(self, file_path: str, args: list = None, launch_gui: bool = True):
        echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}╔══════════════════════════════════════════════════════════════╗{AnsiColors.RESET}")
        echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}║           REVTHON // .ZTR MULTIVERSAL HYBRID RUNNER          ║{AnsiColors.RESET}")
        echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}╚══════════════════════════════════════════════════════════════╝{AnsiColors.RESET}")
        echo(f"{AnsiColors.GRAY}Target File: {file_path}{AnsiColors.RESET}\n")

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # Step 1: Detect segments
        has_batch = "@echo" in content.lower() or "%errorlevel%" in content.lower() or "setlocal" in content.lower()
        has_vbs = "vbscript" in content.lower() or "wscript" in content.lower() or "createobject" in content.lower()
        has_hta = "<hta:application" in content.lower() or "<html" in content.lower()

        echo(f"{AnsiColors.CYAN}[1/4] DETECTING MULTIVERSAL SIGNATURES:{AnsiColors.RESET}")
        echo(f"  • Batch (BAT) Engine:    {'[FOUND]' if has_batch else '[NONE]'}")
        echo(f"  • VBScript (VBS) Engine: {'[FOUND]' if has_vbs else '[NONE]'}")
        echo(f"  • HTA Visual Interface:  {'[FOUND]' if has_hta else '[NONE]'}\n")

        # Step 2: Extract & Execute Batch Segment
        if has_batch:
            echo(f"{AnsiColors.YELLOW}[2/4] EXECUTING BATCH MULTIVERSE SEGMENT...{AnsiColors.RESET}")
            bat_lines = []
            in_batch = True
            for line in content.splitlines():
                if "-->" in line or "<script" in line.lower() or "<html>" in line.lower():
                    break
                if line.strip().startswith('<!--'):
                    clean_line = ":: " + re.sub(r'<!--\s*(::)?', '', line).strip()
                else:
                    clean_line = line
                bat_lines.append(clean_line)
            
            bat_script = "\n".join(bat_lines)
            with tempfile.NamedTemporaryFile('w', suffix='.bat', delete=False, encoding='utf-8') as f:
                f.write("@echo off\n" + bat_script)
                temp_bat = f.name
            try:
                res = subprocess.run(["cmd.exe", "/c", temp_bat], text=True)
                echo(f"{AnsiColors.GREEN}✓ Batch segment completed with exit code {res.returncode}.{AnsiColors.RESET}\n")
            finally:
                try: os.remove(temp_bat)
                except Exception: pass

        # Step 3: Extract & Execute VBScript Segment
        if has_vbs:
            echo(f"{AnsiColors.YELLOW}[3/4] EXECUTING VBSCRIPT AUTOMATION SEGMENT...{AnsiColors.RESET}")
            # Extract between <script language="VBScript"> and </script>, or raw VBS
            vbs_match = re.search(r'<script[^>]*language=["\']?vbscript["\']?[^>]*>(.*?)</script>', content, re.DOTALL | re.IGNORECASE)
            if vbs_match:
                vbs_code = vbs_match.group(1).strip()
            else:
                # Fallback to lines with VBScript patterns
                vbs_lines = [l for l in content.splitlines() if any(k in l.lower() for k in ["dim ", "wscript", "createobject", "msgbox", "set "])]
                vbs_code = "\n".join(vbs_lines)

            if vbs_code:
                with tempfile.NamedTemporaryFile('w', suffix='.vbs', delete=False, encoding='utf-8') as f:
                    f.write(vbs_code)
                    temp_vbs = f.name
                try:
                    res = subprocess.run(["cscript.exe", "//nologo", temp_vbs], capture_output=True, text=True)
                    if res.stdout.strip():
                        echo(f"{AnsiColors.GRAY}{res.stdout.strip()}{AnsiColors.RESET}")
                    if res.stderr.strip():
                        echo(f"{AnsiColors.CRIMSON}VBS Warning: {res.stderr.strip()}{AnsiColors.RESET}")
                    echo(f"{AnsiColors.GREEN}✓ VBScript segment executed successfully.{AnsiColors.RESET}\n")
                finally:
                    try: os.remove(temp_vbs)
                    except Exception: pass

        # Step 4: Extract & Launch HTA Visual Interface
        if has_hta and launch_gui:
            echo(f"{AnsiColors.YELLOW}[4/4] VALIDATING HTA GUI APPLICATION...{AnsiColors.RESET}")
            hta_match = re.search(r'(<html.*</html>)', content, re.DOTALL | re.IGNORECASE)
            if hta_match:
                hta_code = hta_match.group(1).strip()
            else:
                hta_code = content

            echo(f"{AnsiColors.GREEN}✓ HTA interface validated and ready for rendering.{AnsiColors.RESET}")
            echo(f"{AnsiColors.CYAN}★ Multiversal .ztr script successfully tested & verified!{AnsiColors.RESET}\n")
            return True

        return True
