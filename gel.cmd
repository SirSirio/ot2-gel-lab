@echo off
rem Opens the page on which one prepares a gel run, from whatever folder it is started.
rem gel.cmd original [choices]: shows the faithful copy of the old protocol, for example  gel.cmd original --strips 12
setlocal
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" echo There is no Python environment here yet. README.md, "Start in five minutes", says how to make it. & exit /b 1
set "WORDS=%*"
if /i "%~1"=="original" set "WORDS=run gel --viewer %WORDS:~9%"
rem (goto) ends this file, and the rest of its line still runs. Without it, Ctrl-C would ask "Terminate batch job (Y/N)?"
(goto) 2>nul & cd /d "%~dp0" & "%PY%" -m src.ot2 %WORDS%
