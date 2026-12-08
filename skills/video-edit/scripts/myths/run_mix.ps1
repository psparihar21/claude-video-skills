Set-Location "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work"
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" -I scripts\mix.py *> logs\mix.log
if (Select-String logs\mix.log -Pattern MIX_DONE -Quiet) { New-Item logs\mix.done -Force | Out-Null } else { New-Item logs\mix.failed -Force | Out-Null }
