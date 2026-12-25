@echo off
rem Brings the add-on and the objects into this project. Run it again after either has changed.
cd /d "%~dp0"
robocopy ..\addons\objects addons\objects /E /NJH /NJS /NDL /NFL
robocopy ..\objects\objects objects\objects /E /NJH /NJS /NDL /NFL
robocopy ..\objects\textures objects\textures /E /NJH /NJS /NDL /NFL
copy /Y ..\objects\materials.json objects\materials.json >nul
exit /b 0
