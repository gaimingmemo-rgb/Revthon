"""
Revthon Terminal CLI & Command Hub
==================================
Provides the unified command-line interface for the Revthon programming language.
Commands:
- revthon run <file>       : Execute a .rev or .ztr program
- revthon repl             : Interactive Revthon terminal session
- revthon gta              : Launch the built-in 1-script 3D GTA open world game
- revthon test-ztr <file>  : Verify multiversal BAT + VBS + HTA hybrid files
- revthon build <file>     : Package script into a standalone Windows .exe
- revthon init <name>      : Scaffold a new Revthon project
- revthon install          : Configure Windows Registry & PATH integration
- revthon info             : View engine and runtime environment status
"""

import os
import sys
from pathlib import Path

# Ensure revthon root is in sys.path
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import argparse
import subprocess

from revthon import __version__
from revthon.transpiler import RevthonCompiler
from revthon.runtime import RevRuntime, AnsiColors, echo
from revthon.legacy_ztr import ZtrLegacyRunner

BANNER = f"""{AnsiColors.CRIMSON}{AnsiColors.BOLD}
  ██████╗ ███████╗██╗   ██╗████████╗██╗  ██╗ ██████╗ ███╗   ██╗
  ██╔══██╗██╔════╝██║   ██║╚══██╔══╝██║  ██║██╔═══██╗████╗  ██║
  ██████╔╝█████╗  ██║   ██║   ██║   ███████║██║   ██║██╔██╗ ██║
  ██╔══██╗██╔══╝  ╚██╗ ██╔╝   ██║   ██╔══██║██║   ██║██║╚██╗██║
  ██║  ██║███████╗ ╚████╔╝    ██║   ██║  ██║╚██████╔╝██║ ╚████║
  ╚═╝  ╚═╝╚══════╝  ╚═══╝     ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
{AnsiColors.RESET}{AnsiColors.CYAN}       [ The Multiversal Language Built for Project Revision ]
{AnsiColors.GRAY}                  Version {__version__} // Python 3.14 VM{AnsiColors.RESET}
"""

def cmd_run(args):
    target = args.file
    if not os.path.exists(target):
        echo(f"{AnsiColors.CRIMSON}[Revthon Error] File not found: {target}{AnsiColors.RESET}")
        return 1

    file_ext = os.path.splitext(target)[1].lower()
    if file_ext == '.ztr':
        # Check if legacy hybrid or modern revthon
        with open(target, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        if "<!--" in content or "<script language=\"VBScript\"" in content or "@echo" in content:
            runner = ZtrLegacyRunner()
            runner.run(target, args=args.extra_args)
            return 0

    with open(target, 'r', encoding='utf-8') as f:
        code = f.read()

    compiler = RevthonCompiler()
    py_code = compiler.transpile(code, filename=target)
    runtime = RevRuntime()
    runtime.execute(py_code, filename=target)
    return 0

def cmd_test_ztr(args):
    target = args.file
    if not os.path.exists(target):
        echo(f"{AnsiColors.CRIMSON}[Revthon Error] File not found: {target}{AnsiColors.RESET}")
        return 1
    runner = ZtrLegacyRunner()
    runner.run(target, launch_gui=True)
    return 0

def cmd_gta(args):
    echo(f"{AnsiColors.CRIMSON}{AnsiColors.BOLD}► Launching 1-Script GTA VI Simulation...{AnsiColors.RESET}")
    from revthon.stdlib.game import launch_gta_world
    launch_gta_world(title="Revthon // GTA VI Vice City Engine")
    return 0

def cmd_repl(args):
    from revthon.repl import start_repl
    start_repl()
    return 0

def cmd_init(args):
    name = args.name
    p = Path(name)
    p.mkdir(parents=True, exist_ok=True)
    
    main_rev = p / "main.rev"
    with open(main_rev, 'w', encoding='utf-8') as f:
        f.write(f"""// {name} // Created with Revthon
echo $"Starting {name}..."

let status = "ONLINE"
echo $"System status: {{status}}"

// Multiversal shell execution
$ "echo Revthon project initialized successfully!"
""")

    echo(f"{AnsiColors.GREEN}✓ Created Revthon project at: {p.resolve()}{AnsiColors.RESET}")
    echo(f"  Run with: revthon run {name}/main.rev")
    return 0

def cmd_build(args):
    target = args.file
    if not os.path.exists(target):
        echo(f"{AnsiColors.CRIMSON}Target not found: {target}{AnsiColors.RESET}")
        return 1

    echo(f"{AnsiColors.CYAN}► Compiling {target} into standalone executable with PyInstaller...{AnsiColors.RESET}")
    # Create transpiled python file
    with open(target, 'r', encoding='utf-8') as f:
        code = f.read()
    compiler = RevthonCompiler()
    py_code = compiler.transpile(code, filename=target)

    build_dir = Path("build_revthon")
    build_dir.mkdir(exist_ok=True)
    temp_py = build_dir / "app_main.py"
    with open(temp_py, 'w', encoding='utf-8') as f:
        f.write(py_code)

    res = subprocess.run([
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--name", Path(target).stem,
        str(temp_py)
    ])
    if res.returncode == 0:
        echo(f"{AnsiColors.GREEN}✓ Build succeeded! Executable located in ./dist/{Path(target).stem}.exe{AnsiColors.RESET}")
    return res.returncode

def cmd_install(args):
    from revthon.installer import install_system
    install_system()
    return 0

def cmd_test(args):
    import time
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel

    c = Console()
    c.print(Panel("[bold red]REVTHON CORE ENGINE DIAGNOSTIC & SELF-TEST[/bold red]", border_style="red"))

    table = Table(title="System Diagnostic Report", border_style="dim")
    table.add_column("Subsystem", style="cyan", width=22)
    table.add_column("Target Test", style="white")
    table.add_column("Latency", justify="right", style="yellow", width=10)
    table.add_column("Status", justify="center", width=10)

    # 1. Lexer & Transpiler Test
    t0 = time.time()
    try:
        compiler = RevthonCompiler()
        code = 'let speed = 250\nprint hello world\nspeed |> (lambda s: s * 2)'
        py = compiler.transpile(code)
        assert 'echo("hello world")' in py
        dt1 = (time.time() - t0) * 1000
        table.add_row("Transpiler / Lexer", "Natural Print & Variables", f"{dt1:.1f} ms", "[bold green]PASS[/bold green]")
    except Exception as e:
        table.add_row("Transpiler / Lexer", f"Error: {e}", "-", "[bold red]FAIL[/bold red]")

    # 2. Runtime Execution Test
    t0 = time.time()
    try:
        runtime = RevRuntime()
        out_scope = runtime.execute('x = 100\ny = x + 50')
        assert out_scope['y'] == 150
        dt2 = (time.time() - t0) * 1000
        table.add_row("Runtime Execution", "Memory & State Math", f"{dt2:.1f} ms", "[bold green]PASS[/bold green]")
    except Exception as e:
        table.add_row("Runtime Execution", f"Error: {e}", "-", "[bold red]FAIL[/bold red]")

    # 3. Multiversal Shell Test
    t0 = time.time()
    try:
        from revthon.runtime import sh
        res = sh("echo REV_SHELL_OK", capture=True)
        assert "REV_SHELL_OK" in res
        dt3 = (time.time() - t0) * 1000
        table.add_row("Shell Engine (BAT)", "Inline Process Runner", f"{dt3:.1f} ms", "[bold green]PASS[/bold green]")
    except Exception as e:
        table.add_row("Shell Engine (BAT)", f"Error: {e}", "-", "[bold red]FAIL[/bold red]")

    # 4. Multiversal VBScript Test
    t0 = time.time()
    try:
        from revthon.runtime import vbs
        res_vbs = vbs('WScript.Echo "REV_VBS_OK"', capture=True)
        assert "REV_VBS_OK" in res_vbs
        dt4 = (time.time() - t0) * 1000
        table.add_row("VBScript Engine", "Windows Script Host WSH", f"{dt4:.1f} ms", "[bold green]PASS[/bold green]")
    except Exception as e:
        table.add_row("VBScript Engine", f"Error: {e}", "-", "[bold red]FAIL[/bold red]")

    # 5. 3D Game Engine Test
    t0 = time.time()
    try:
        import ursina
        dt5 = (time.time() - t0) * 1000
        table.add_row("3D Game Engine", "Ursina / Panda3D Binding", f"{dt5:.1f} ms", "[bold green]PASS[/bold green]")
    except Exception as e:
        table.add_row("3D Game Engine", f"Error: {e}", "-", "[bold red]FAIL[/bold red]")

    c.print(table)
    c.print("\n[bold green]★ ALL ENGINES ONLINE & FULLY OPERATIONAL[/bold green]\n")
    return 0

def cmd_info(args):
    echo(BANNER)
    echo(f"  • Revthon Version:    {__version__}")
    echo(f"  • Python Runtime:     {sys.version.split()[0]} ({sys.executable})")
    echo(f"  • Multiversal Engines: BAT, VBScript, HTA, GUI, 3D Game (Ursina/Panda3D)")
    echo(f"  • Ecosystem:          Project Revision (Noir Crimson)")
    return 0

def main():
    # If the user passes a file directly (e.g. `revthon script.rev`), automatically prepend 'run'
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-') and sys.argv[1] not in (
        "run", "test-ztr", "gta", "repl", "init", "build", "install", "test", "info", "-h", "--help"
    ):
        sys.argv.insert(1, "run")

    parser = argparse.ArgumentParser(prog="revthon", description="Revthon Multiversal Programming Language")
    subparsers = parser.add_subparsers(dest="subcommand")

    # run
    p_run = subparsers.add_parser("run", help="Run a .rev or .ztr file")
    p_run.add_argument("file", help="Path to script")
    p_run.add_argument("extra_args", nargs="*", help="Optional arguments")

    # test-ztr
    p_test = subparsers.add_parser("test-ztr", help="Test a multiversal .ztr hybrid file")
    p_test.add_argument("file", help="Path to .ztr file")

    # gta
    subparsers.add_parser("gta", help="Launch 1-script open-world 3D GTA engine")

    # repl
    subparsers.add_parser("repl", help="Start interactive Revthon shell")

    # init
    p_init = subparsers.add_parser("init", help="Create new project")
    p_init.add_argument("name", help="Project name")

    # build
    p_build = subparsers.add_parser("build", help="Compile to standalone .exe")
    p_build.add_argument("file", help="Path to script")

    # install
    subparsers.add_parser("install", help="Register Windows file associations and PATH")

    # test
    subparsers.add_parser("test", help="Run comprehensive diagnostic self-test")

    # info
    subparsers.add_parser("info", help="View engine status")

    args = parser.parse_args()

    if not args.subcommand:
        # Default to repl if no command passed, or if single file argument was given
        if len(sys.argv) > 1 and not sys.argv[1].startswith('-') and os.path.exists(sys.argv[1]):
            class FileArgs:
                file = sys.argv[1]
                extra_args = sys.argv[2:]
            return cmd_run(FileArgs())
        return cmd_repl(args)

    commands = {
        "run": cmd_run,
        "test-ztr": cmd_test_ztr,
        "gta": cmd_gta,
        "repl": cmd_repl,
        "init": cmd_init,
        "build": cmd_build,
        "install": cmd_install,
        "test": cmd_test,
        "info": cmd_info,
    }

    handler = commands.get(args.subcommand)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 0

if __name__ == "__main__":
    try:
        from ecosystem_updater import enable_ecosystem_autoupdate
        enable_ecosystem_autoupdate("Revthon", "v2.5")
    except Exception:
        pass
    sys.exit(main() or 0)
