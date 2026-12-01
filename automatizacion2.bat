@echo off
setlocal

REM ---- Valores por defecto ----
set "DEF_MONTH=10. Octubre"
set "DEF_CONTROL=OTB C3.2"
set "DEF_PATH=C:\SharePoints\Unilever"
set "BOT=Bot2"

REM ---- Pedir argumentos ----
set "MONTH="
set /p "MONTH=Mes a revisar [%DEF_MONTH%]: "
if "%MONTH%"=="" set "MONTH=%DEF_MONTH%"

set "CONTROL="
set /p "CONTROL=Control (OTB C3.2 / OTB C5.2) [%DEF_CONTROL%]: "
if "%CONTROL%"=="" set "CONTROL=%DEF_CONTROL%"

set "UNILEVER_PATH="
set /p "UNILEVER_PATH=Ruta de Unilever SharePoint [%DEF_PATH%]: "
if "%UNILEVER_PATH%"=="" set "UNILEVER_PATH=%DEF_PATH%"

REM ---- Limpiar comillas y "\" final ----
set "UNILEVER_PATH=%UNILEVER_PATH:"=%"
if "%UNILEVER_PATH:~-1%"=="\" set "UNILEVER_PATH=%UNILEVER_PATH:~0,-1%"

REM ---- Validar control ----
if /i not "%CONTROL%"=="OTB C3.2" if /i not "%CONTROL%"=="OTB C5.2" (
    echo.
    echo [ERROR] Control no valido: %CONTROL%
    pause
    exit /b 1
)

REM ---- Validar que la ruta exista ----
if not exist "%UNILEVER_PATH%\" (
    echo.
    echo [ERROR] La ruta no existe: %UNILEVER_PATH%
    pause
    exit /b 1
)

REM ---- Validar que exista la carpeta del control ----
if not exist "%UNILEVER_PATH%\IOPs Control Documentos Nuevo - Deliver\%CONTROL%\" (
    echo.
    echo [ERROR] No existe la carpeta del control: %UNILEVER_PATH%\IOPs Control Documentos Nuevo - Deliver\%CONTROL%
    pause
    exit /b 1
)

echo.
echo Ejecutando con:
echo   --month         "%MONTH%"
echo   --control       "%CONTROL%"
echo   --unilever_path "%UNILEVER_PATH%"
echo   --bot           "%BOT%"
echo.

"%~dp0bot2.exe" --month "%MONTH%" --control "%CONTROL%" --unilever_path "%UNILEVER_PATH%" --bot "%BOT%"

echo.
pause
endlocal