@echo off
REM YUEBone Core - Windows Batch File
REM This file provides easy access to YUEBone Core functionality

python simple_yuebone.py %*

if %ERRORLEVEL% neq 0 (
    echo.
    echo Error: YUEBone Core failed with error code %ERRORLEVEL%
    echo.
    echo Make sure Python is installed and available in PATH
    echo You can download Python from: https://www.python.org/downloads/
    echo.
    pause
)
