@echo off
cd /d "%~dp0"
set "OUT=dist\CapgeminiBots"

REM Use the project's "venv" folder instead of uv's default ".venv"
if not exist "venv\Scripts\python.exe" (
    echo ERROR: venv not found. Run: uv venv venv
    goto :error
)
set "VIRTUAL_ENV=%~dp0venv"
set "UV_PROJECT_ENVIRONMENT=%~dp0venv"
set "PATH=%VIRTUAL_ENV%\Scripts;%PATH%"

uv pip install --link-mode=copy -r requirements.txt || goto :error

REM 1) App Streamlit (onedir) -> dist\CapgeminiBots\
uv run --active pyinstaller --noconfirm --onedir --name CapgeminiBots ^
 --collect-all streamlit --copy-metadata streamlit ^
 --add-data "app.py;." --add-data "images;images" ^
 run_app.py || goto :error

REM 2) Bots (onefile) -> same folder as CapgeminiBots.exe
uv run --active pyinstaller --noconfirm --onefile --name bot2 --paths . --collect-all extract_msg --distpath "%OUT%" bot2.py || goto :error
uv run --active pyinstaller --noconfirm --onefile --name bot4 --paths . --collect-all extract_msg --distpath "%OUT%" bot4.py || goto :error

REM 3) .env next to the .exe files
copy /Y .env "%OUT%\.env" || goto :error

echo Listo: revisa la carpeta %OUT%\
pause
exit /b 0

:error
echo ERROR: la compilacion fallo.
pause
exit /b 1
