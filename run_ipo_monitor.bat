@echo off
REM IPO Monitor - Windows Task Scheduler runner
REM This script is designed to be called by Windows Task Scheduler

cd /d "%~dp0"

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

REM Run the IPO monitor
python -m ipo_monitor.main

REM Log completion
echo IPO Monitor completed at %date% %time% >> ipo_monitor.log
