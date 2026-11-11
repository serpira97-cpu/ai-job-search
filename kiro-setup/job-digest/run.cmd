@echo off
rem Daily job digest (top 10 new roles) - appends output to a monthly log
set PATH=%USERPROFILE%\.bun\bin;%USERPROFILE%\AppData\Local\Toolbox\bin;%PATH%
set LOGDIR=%USERPROFILE%\.kiro\job-digest\logs
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
for /f %%a in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM"') do set YM=%%a
echo ===== %DATE% %TIME% ===== >> "%LOGDIR%\digest_%YM%.log"
python -X utf8 "%USERPROFILE%\.kiro\job-digest\send_digest.py" %* >> "%LOGDIR%\digest_%YM%.log" 2>&1
echo exit %ERRORLEVEL% >> "%LOGDIR%\digest_%YM%.log"
