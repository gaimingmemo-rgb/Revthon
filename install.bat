@echo off
setlocal
cd /d "%~dp0"
echo Installing Revthon into Windows environment...
python revthon\cli.py install
pause
