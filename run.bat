@echo off
title Concrete Strength Predictor

echo ============================================
echo   Concrete Compressive Strength Predictor
echo   Based on UCI Dataset + XGBoost
echo ============================================
echo.

:: --- Scan Python install paths ---
set PYTHON_PATH=
for %%p in (
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python39\python.exe"
    "%ProgramFiles%\Python311\python.exe"
    "%ProgramFiles%\Python310\python.exe"
    "%ProgramFiles%\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
    "C:\Python312\python.exe"
    "%USERPROFILE%\Anaconda3\python.exe"
    "%USERPROFILE%\miniconda3\python.exe"
    "%USERPROFILE%\AppData\Local\anaconda3\python.exe"
    "%USERPROFILE%\AppData\Local\miniconda3\python.exe"
    "%USERPROFILE%\.conda\python.exe"
) do (
    if exist %%p (
        set PYTHON_PATH=%%p
        goto :python_found
    )
)

:: Fallback: try python command directly
where python >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_PATH=python
    goto :python_found
)

echo [ERROR] Python not found!
echo Please install Python 3.10+ from https://www.python.org/downloads/
pause
exit /b 1

:python_found
echo [INFO] Python: %PYTHON_PATH%
echo.

:: --- Install dependencies (Tsinghua mirror first) ---
echo [INFO] Installing dependencies...
%PYTHON_PATH% -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn -q
if %errorlevel% neq 0 (
    echo [WARN] Tsinghua mirror failed, trying default PyPI...
    %PYTHON_PATH% -m pip install -r requirements.txt -q
)

:: --- Launch Streamlit ---
echo.
echo [INFO] Starting Streamlit on http://localhost:8505
echo [INFO] Press Ctrl+C to stop
echo.

%PYTHON_PATH% -m streamlit run app.py --server.port 8505 --server.headless true

pause
