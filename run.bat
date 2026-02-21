@echo off
cd /d "%~dp0"
echo Checking for authentication...
if not exist headers_auth.json (
    echo.
    echo [!] Authentication missing.
    echo.
    echo Running authentication script...
    python setup_headers.py
    echo.
    if not exist headers_auth.json (
         echo Authentication failed or was cancelled.
         pause
         exit /b
    )
)

echo Starting Playlist Creation...
python create_playlist.py
pause
