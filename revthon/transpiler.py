"""
Revthon Transpiler Engine
=========================
Transpiles Revthon (.rev / .ztr) source code into optimized Python bytecode.
Handles:
- Multiversal blocks: bat { ... }, sh { ... }, vbs { ... }, hta { ... }, gui { ... }, game { ... }
- Ultra-forgiving print/echo: print hello world, print "hello world", echo x
- Modern keywords: fn, let, var, const, pipeline |>, $"interpolated"
- Shorthand shell execution: $ command
- Automatic standard library injection
"""

import re
import math
import random

class RevthonCompiler:
    def __init__(self):
        self.preamble = (
            "# --- Auto-injected Revthon Standard Environment ---\n"
            "import sys, os, math, random, time\n"
            "from revthon.runtime import rev, echo, println, print, sh, bat, vbs, hta, gui, game\n"
            "from revthon.stdlib.sys_ops import alert, speak, reg_read, reg_write\n"
            "# --------------------------------------------------\n"
        )

    def transpile(self, source: str, filename: str = "<revthon>", scope: dict = None) -> str:
        lines = source.splitlines()
        output_lines = []
        i = 0
        n = len(lines)

        while i < n:
            line = lines[i]
            stripped = line.strip()

            # Handle Multiline Multiversal Blocks
            block_match = re.match(r'^(bat|sh|vbs|hta|gui|game)\s*\{$', stripped, re.IGNORECASE)
            if block_match:
                block_type = block_match.group(1).lower()
                indent = line[:len(line) - len(stripped)]
                block_content = []
                i += 1
                while i < n and lines[i].strip() != "}":
                    block_content.append(lines[i])
                    i += 1
                
                raw_text = "\n".join(block_content).replace('"""', r'\"\"\"')
                if block_type in ('bat', 'sh'):
                    output_lines.append(f'{indent}sh(r"""\n{raw_text}\n""")')
                elif block_type == 'vbs':
                    output_lines.append(f'{indent}vbs(r"""\n{raw_text}\n""")')
                elif block_type == 'hta':
                    output_lines.append(f'{indent}hta(r"""\n{raw_text}\n""")')
                elif block_type == 'gui':
                    output_lines.append(f'{indent}gui(r"""\n{raw_text}\n""")')
                elif block_type == 'game':
                    output_lines.append(f'{indent}game(r"""\n{raw_text}\n""")')
                i += 1
                continue

            # Handle single-line shell runner: $ cmd
            if stripped.startswith('$ ') or stripped.startswith('$\t'):
                indent = line[:len(line) - len(stripped)]
                cmd_content = stripped[2:].strip()
                if cmd_content.startswith('"') and cmd_content.endswith('"'):
                    output_lines.append(f'{indent}sh({cmd_content})')
                else:
                    escaped_cmd = cmd_content.replace('"', r'\"')
                    output_lines.append(f'{indent}sh("{escaped_cmd}")')
                i += 1
                continue

            transformed = self._transform_line(line, scope=scope)
            output_lines.append(transformed)
            i += 1

        compiled_code = self.preamble + "\n".join(output_lines)
        return compiled_code

    def _transform_line(self, line: str, scope: dict = None) -> str:
        indent_len = len(line) - len(line.lstrip())
        indent = line[:indent_len]
        code = line[indent_len:].strip()

        if not code:
            return ""

        # Comments: // to #
        if code.startswith('//'):
            return indent + '#' + code[2:]

        # Pipeline operator: a |> b or a |> b(arg)
        if '|>' in code and not (code.startswith('"') or code.startswith("'")):
            parts = [p.strip() for p in code.split('|>')]
            res = parts[0]
            for fn_call in parts[1:]:
                if '(' in fn_call and fn_call.endswith(')'):
                    fn_name, inner = fn_call.split('(', 1)
                    inner_args = inner[:-1].strip()
                    if inner_args:
                        res = f"{fn_name}({res}, {inner_args})"
                    else:
                        res = f"{fn_name}({res})"
                else:
                    res = f"{fn_call}({res})"
            return indent + res

        # Variable declarations: let / var / const
        code = re.sub(r'^(let|var|const)\s+([a-zA-Z_][a-zA-Z0-9_]*\s*=)', r'\2', code)

        # Function declaration: fn name(args): or func name(args):
        code = re.sub(r'^(fn|func)\s+([a-zA-Z_][a-zA-Z0-9_]*\s*\(.*?\)):', r'def \2:', code)

        # Flexible Print / Echo / Say handling
        print_match = re.match(r'^(print|echo|println|say)\b\s*(.*)$', code, re.IGNORECASE)
        if print_match:
            rest = print_match.group(2).strip()
            # If empty: print()
            if not rest:
                return indent + "echo()"
            # If already has parentheses: print(...)
            if rest.startswith('(') and rest.endswith(')'):
                return indent + f"echo{rest}"
            # If wrapped in quotes: print "hello"
            if (rest.startswith('"') and rest.endswith('"')) or (rest.startswith("'") and rest.endswith("'")):
                return indent + f"echo({rest})"
            # If string interpolation: print $"hello {x}"
            if rest.startswith('$"') and rest.endswith('"'):
                f_str = 'f"' + rest[2:]
                return indent + f"echo({f_str})"
            # Check if rest is a known variable or valid Python expression
            if scope and rest in scope:
                return indent + f"echo({rest})"
            try:
                # If it compiles as an expression, keep it (e.g. 5 + 10 or [1,2,3])
                compile(rest, '<string>', 'eval')
                # But check if it's multiple unquoted words like 'hello world'
                # In Python 'hello world' is a SyntaxError in eval!
                return indent + f"echo({rest})"
            except SyntaxError:
                # SyntaxError on unquoted words like `print hello world` -> treat as string!
                escaped = rest.replace('"', r'\"')
                return indent + f'echo("{escaped}")'
            except Exception:
                escaped = rest.replace('"', r'\"')
                return indent + f'echo("{escaped}")'

        # String interpolation: $"Hello {name}" -> f"Hello {name}"
        code = re.sub(r'\$"([^"]*)"', r'f"\1"', code)

        return indent + code
