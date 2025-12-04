@echo off
REM Usage:
REM   run_generate_mp3.bat [path\to\python.exe]
REM If no python path is provided, it defaults to D:\package\venv310\Scripts\python.exe


set PY=%1
if "%PY%"=="" set PY=D:\package\venv310\Scripts\python.exe

if not exist "%PY%" (
  echo ERROR: Python executable not found: %PY%
  echo Please provide a valid path to python.exe when running this batch file.
  popd
  exit /b 3
)

REM Ensure we run from the script directory (where this .bat lives)
pushd "%~dp0"

echo Using Python: %PY%
"%PY%" -c "import sys; print('sys.executable ->', sys.executable); print('sys.version ->', sys.version)"

echo Installing requirements...
"%PY%" -m pip install -r requirements.txt

echo Running generator and saving stdout/stderr to run.log
"%PY%" "%~dp0generate_mp3_from_jsonl.py" -i "%~dp0text_convert_mp3.jsonl" -o "%~dp0output_mp3" > "%~dp0run.log" 2>&1

echo ----- run.log -----
type run.log
echo -------------------

if exist output_mp3 (
  echo Output files written to %CD%\output_mp3
) else (
  echo No output_mp3 directory found; check run.log for errors.
)

echo Done.
