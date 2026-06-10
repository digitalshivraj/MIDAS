@echo off
:: ⬡ M.I.D.A.S. v3.0 - INSTITUTIONAL BATCH LAUNCHER
:: =============================================================
title M.I.D.A.S. v3.0 - COMMAND CENTER
color 0A
cd /d "%~dp0"

echo [1/2] INITIATING MT5 TERMINAL HANDSHAKE...

:: Check if MetaTrader 5 is already active
tasklist /fi "imagename eq terminal64.exe" 2>NUL | find /i /n "terminal64.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [!] MT5 IS ALREADY ACTIVE. PROCEEDING TO HANDSHAKE...
) else (
    echo [!] MT5 TERMINAL NOT DETECTED. LAUNCHING...
    :: Target path confirmed from previous logs
    start "" "C:\Program Files\MetaTrader 5\terminal64.exe"
    :: Increased timeout to 15s to allow for server login synchronization
    timeout /t 15 /nobreak
)

echo.
echo [2/2] ENGAGING M.I.D.A.S. QUANT ENGINE...
echo -------------------------------------------------------------
:: Executes the bot directly in this console window
python midas_bot.py

:: Keep window open if the python script crashes for error review
pause