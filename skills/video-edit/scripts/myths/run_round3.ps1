Set-Location "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work"
$py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"
$a = Start-Process $py -ArgumentList "-I","scripts\audio.py" -RedirectStandardOutput logs\audio_r3.log -RedirectStandardError logs\audio_r3.err -NoNewWindow -PassThru
& $py -I scripts\render.py preview > logs\preview_r3.log 2> logs\preview_r3.err
$a.WaitForExit()
& $py -I scripts\loud.py > logs\loud_r3.log 2> logs\loud_r3.err
ffmpeg -hide_banner -v error -y -i preview_video.mp4 -i episode_audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart ..\GTA6-Myths-preview-720p.mp4
New-Item logs\round3.end -Force | Out-Null
