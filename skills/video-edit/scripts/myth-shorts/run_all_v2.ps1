$s = "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts\scripts"
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" -I "$s\render_short.py" 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 2>&1 | ForEach-Object { "$_" }
& powershell -ExecutionPolicy Bypass -File "$s\wrap_all.ps1"
