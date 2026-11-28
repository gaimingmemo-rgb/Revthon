"""
Revthon Cyberpunk Interactive Terminal // REPL
===============================================
A next-generation interactive terminal built with Rich for Project Revision.
Features:
- Natural, intuitive commands (no forced prefixes: run, cd, ls, dir, gta, help, clear)
- Ultra-forgiving syntax (print hello world, print "hello", echo x)
- State persistence across turns
- Multiversal execution (run shell commands, VBS, HTA, and GTA 3D engine)
- Beautiful Noir-Crimson and Cyan styling with zero escape artifacting
"""

import os
import sys
import shlex
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich.text import Text

from revthon import __version__
from revthon.transpiler import RevthonCompiler
from revthon.runtime import RevRuntime

console = Console()

BANNER_TEXT = f"""[bold red]
  ██████╗ ███████╗██╗   ██╗████████╗██╗  ██╗ ██████╗ ███╗   ██╗
  ██╔══██╗██╔════╝██║   ██║╚══██╔══╝██║  ██║██╔═══██╗████╗  ██║
  ██████╔╝█████╗  ██║   ██║   ██║   ███████║██║   ██║██╔██╗ ██║
  ██╔══██╗██╔══╝  ╚██╗ ██╔╝   ██║   ██╔══██║██║   ██║██║╚██╗██║
  ██║  ██║███████╗ ╚████╔╝    ██║   ██║  ██║╚██████╔╝██║ ╚████║
  ╚═╝  ╚═╝╚══════╝  ╚═══╝     ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝[/bold red]
      [bold cyan]Project Revision Multiversal Language // v{__version__}[/bold cyan]
  [dim]Type 'help' for commands, 'gta' to launch 3D game, 'exit' to quit[/dim]
"""

HELP_PANEL = """[bold red]REVTHON COMMAND & SYNTAX GUIDE[/bold red]

[bold cyan]Natural Terminal Commands:[/bold cyan]
  [yellow]run <file>[/yellow]       Execute a .rev or .ztr script file (e.g. [green]run examples/hello_world.rev[/green])
  [yellow]gta[/yellow]              Launch the 1-script 3D GTA Vice Revision open world
  [yellow]cd <folder>[/yellow]       Change current working directory (e.g. [green]cd ..[/green] or [green]cd examples[/green])
  [yellow]ls[/yellow] or [yellow]dir[/yellow]        List files in current directory with details
  [yellow]pwd[/yellow]              Print current directory path
  [yellow]cat <file>[/yellow]        Inspect file contents with syntax highlighting
  [yellow]vars[/yellow]             Display all currently loaded variables and values
  [yellow]clear[/yellow] or [yellow]cls[/yellow]     Clear the terminal screen
  [yellow]exit[/yellow] or [yellow]quit[/yellow]     Exit Revthon terminal

[bold cyan]Language Expressions & Multiversal Primitives:[/bold cyan]
  [green]print hello world[/green]          Print unquoted or quoted strings with zero errors
  [green]let speed = 180[/green]            Assign variables that persist across turns
  [green]print $"Top speed: {speed}"[/green] String interpolation
  [green]speak("Hello ZarTo")[/green]       Text-to-speech voice synthesis
  [green]alert("System Ready")[/green]      Windows native message box
  [green]bat: dir /w[/green]                Run batch commands directly
  [green]vbs: MsgBox "Hi"[/green]           Run VBScript automation directly

[dim]Any standard system command (git, python, ping, ipconfig) runs automatically![/dim]
"""

def print_banner():
    console.print(BANNER_TEXT)

def show_help():
    console.print(Panel(HELP_PANEL, border_style="red", title="[bold white]Help & Docs[/bold white]"))

def list_directory(target_path="."):
    p = Path(target_path).resolve()
    table = Table(title=f"Directory: {p}", border_style="dim")
    table.add_column("Type", style="cyan", width=6)
    table.add_column("Name", style="bold white")
    table.add_column("Size", justify="right", style="green")

    try:
        entries = sorted(p.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower()))
        for item in entries:
            if item.name.startswith('.'):
                continue
            if item.is_dir():
                table.add_row("📁 DIR", f"[blue]{item.name}[/blue]", "-")
            else:
                sz = item.stat().st_size
                sz_str = f"{sz} B" if sz < 1024 else f"{sz/1024:.1f} KB"
                ext = item.suffix.lower()
                color = "red" if ext in ('.rev', '.ztr') else "white"
                table.add_row("📄 FILE", f"[{color}]{item.name}[/{color}]", sz_str)
        console.print(table)
    except Exception as e:
        console.print(f"[bold red]Cannot list directory: {e}[/bold red]")

def show_vars(globals_dict):
    table = Table(title="Revthon Session Variables", border_style="red")
    table.add_column("Variable", style="cyan")
    table.add_column("Type", style="yellow")
    table.add_column("Value", style="white")

    skip = {'__name__', '__doc__', '__builtins__', 'rev', 'echo', 'println', 'print', 'sh', 'bat', 'vbs', 'hta', 'gui', 'game', 'math', 'sqrt', 'sin', 'cos', 'pi', 'random', 'alert', 'speak', 'reg_read', 'reg_write'}
    found = False
    for k, v in globals_dict.items():
        if k in skip or k.startswith('_'):
            continue
        found = True
        table.add_row(k, type(v).__name__, repr(v))
    if found:
        console.print(table)
    else:
        console.print("[dim]No user variables defined yet. Try: [green]let x = 100[/green][/dim]")

def start_repl():
    print_banner()
    runtime = RevRuntime()
    compiler = RevthonCompiler()

    # Base built-ins
    custom_scope = runtime.globals

    while True:
        try:
            cwd_name = Path.cwd().name or str(Path.cwd())
            prompt_str = f"[bold red]rev[/bold red] [dim]({cwd_name})[/dim] [bold cyan]›[/bold cyan] "
            line = console.input(prompt_str).strip()

            if not line:
                continue

            # Check built-in terminal commands
            lower = line.lower()
            parts = line.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1].strip() if len(parts) > 1 else ""

            # 1. Exit
            if lower in ('exit', 'quit', ':exit', ':quit'):
                console.print("[dim]Exiting Revthon. Stay revolutionary.[/dim]")
                break

            # 2. Help
            if lower in ('help', ':help', '?'):
                show_help()
                continue

            # 3. Clear
            if lower in ('clear', 'cls', ':clear'):
                os.system('cls' if os.name == 'nt' else 'clear')
                continue

            # 4. GTA
            if lower in ('gta', ':gta'):
                console.print("[bold red]► Launching 1-Script GTA VI Simulation...[/bold red]")
                from revthon.stdlib.game import launch_gta_world
                launch_gta_world(title="Revthon // GTA VI Vice City Engine")
                continue

            # 4.5. TEST
            if lower in ('test', ':test'):
                from revthon.cli import cmd_test
                cmd_test(None)
                continue

            # 5. CD
            if cmd == 'cd':
                target = arg if arg else str(Path.home())
                if target == '~':
                    target = str(Path.home())
                try:
                    os.chdir(target)
                    console.print(f"[dim]Directory changed to: {Path.cwd()}[/dim]")
                except Exception as e:
                    console.print(f"[bold red]cd error: {e}[/bold red]")
                continue

            # 6. PWD
            if lower == 'pwd':
                console.print(f"[cyan]{Path.cwd()}[/cyan]")
                continue

            # 7. LS / DIR
            if lower in ('ls', 'dir'):
                list_directory(arg if arg else ".")
                continue

            # 8. RUN <file>
            if cmd == 'run':
                if not arg:
                    console.print("[yellow]Usage: run <filename.rev | filename.ztr>[/yellow]")
                    continue
                # Search locally, then in examples
                target_file = Path(arg)
                if not target_file.exists():
                    candidate = Path("C:/Users/ZarTo/Project Revision/Revthon/examples") / arg
                    if candidate.exists():
                        target_file = candidate
                    elif (candidate.with_suffix('.rev')).exists():
                        target_file = candidate.with_suffix('.rev')
                    elif (candidate.with_suffix('.ztr')).exists():
                        target_file = candidate.with_suffix('.ztr')

                if not target_file.exists():
                    console.print(f"[bold red]File not found: {arg}[/bold red]")
                    continue

                console.print(f"[dim]Executing: {target_file}[/dim]")
                from revthon import run_file
                try:
                    run_file(str(target_file))
                except Exception as e:
                    console.print(f"[bold red]Runtime Error in {target_file}: {e}[/bold red]")
                continue

            # 9. CAT / VIEW
            if cmd in ('cat', 'view', 'type'):
                p = Path(arg)
                if not p.exists():
                    console.print(f"[bold red]File not found: {arg}[/bold red]")
                    continue
                with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                    code_text = f.read()
                lexer_name = "python" if p.suffix == '.rev' else "html"
                syntax = Syntax(code_text, lexer_name, theme="monokai", line_numbers=True)
                console.print(syntax)
                continue

            # 10. VARS
            if lower == 'vars':
                show_vars(custom_scope)
                continue

            # 11. Multiversal prefix execution: bat: ... or vbs: ...
            if line.startswith('bat:') or line.startswith('sh:'):
                cmd_to_run = line.split(':', 1)[1].strip()
                runtime.globals['sh'](cmd_to_run)
                continue

            if line.startswith('vbs:'):
                vbs_code = line.split(':', 1)[1].strip()
                runtime.globals['vbs'](vbs_code)
                continue

            # 12. Evaluate or execute Revthon code
            py_code = compiler.transpile(line, filename="<repl>", scope=custom_scope)
            
            # Extract just the transpiled line (strip preamble for single statements)
            clean_py = "\n".join(l for l in py_code.splitlines() if not l.startswith('#') and not l.startswith('import ') and not l.startswith('from '))

            try:
                # If it's an assignment or statement (contains =, def, import, for, while, if)
                if any(k in clean_py for k in ('=', 'def ', 'import ', 'for ', 'while ', 'if ')):
                    exec(clean_py, custom_scope)
                else:
                    # Try eval first for immediate expressions
                    try:
                        res = eval(clean_py, custom_scope)
                        if res is not None:
                            console.print(f"[bold cyan]{repr(res)}[/bold cyan]")
                    except Exception:
                        exec(clean_py, custom_scope)
            except Exception as e:
                # If python failed, check if this is a system command like git, ipconfig, etc.
                is_system_cmd = False
                first_word = line.split()[0]
                # Check if executable exists in system path or standard commands
                if first_word in ('git', 'npm', 'node', 'python', 'pip', 'curl', 'ping', 'ipconfig', 'tree', 'mkdir', 'rmdir', 'notepad', 'calc', 'tasklist'):
                    is_system_cmd = True
                
                if is_system_cmd:
                    subprocess.run(line, shell=True)
                else:
                    console.print(f"[bold red]Error: {e}[/bold red]")

        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Session closed.[/dim]")
            break
