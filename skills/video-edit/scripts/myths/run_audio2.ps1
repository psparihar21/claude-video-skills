Set-Location "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work"
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" -I scripts\mix.py *> logs\mix.log
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" -I scripts\audio.py *> logs\audio.log
if (Select-String logs\audio.log -Pattern AUDIO_DONE -Quiet) { New-Item logs\audio.done -Force | Out-Null } else { New-Item logs\audio.failed -Force | Out-Null }