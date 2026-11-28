"""
Revthon Programming Language
============================
A modern, multiversal high-performance programming language built on Python
for the Project Revision ecosystem.

Evolution of the .ztr hybrid language (BAT + VBS + HTA) into a unified,
ultra-expressive, and fast programming platform.
"""

__version__ = "1.0.0"
__author__ = "ZarTo & Antigravity"
__license__ = "MIT"

from revthon.transpiler import RevthonCompiler
from revthon.runtime import RevRuntime
from revthon.legacy_ztr import ZtrLegacyRunner

def run_code(code: str, filename: str = "<revthon>", globals_dict: dict = None):
    """Compile and execute Revthon source code."""
    compiler = RevthonCompiler()
    py_code = compiler.transpile(code, filename=filename)
    runtime = RevRuntime()
    return runtime.execute(py_code, filename=filename, custom_globals=globals_dict)

def run_file(file_path: str, args: list = None):
    """Execute a .rev or .ztr file."""
    if file_path.lower().endswith('.ztr'):
        # Check if it's legacy polyglot or modern revthon ztr
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        if "<!--" in content or "<script language=\"VBScript\"" in content or "@echo" in content:
            runner = ZtrLegacyRunner()
            return runner.run(file_path, args=args)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        code = f.read()
    return run_code(code, filename=file_path)
