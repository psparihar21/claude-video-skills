<#
Template of the TLOU2 Ep 1 chain (2026-11-11): a no-cut story episode from TWO horizontal recordings plus a hook,
then the brand pack. Copy it, change the paths and the three segment files, run it in the BACKGROUND with its own
WorkDir names (two runs sharing a WorkDir overwrite each other's segments and the concat fails with "moov atom not found").

segment files ("start end" per line, source seconds):
  hook.txt  3 clips of ~2.1 s from the loudest action beats (action_peaks.py + frames), start before the peak
  segA.txt  recording 1 from the first real gameplay frame to the join point
  segB.txt  recording 2 from the matching join time to the end
audio:  stems of both recordings concatenated (48 kHz), voice-enhance on the mic, mixseg.txt = hook (offset by
        recording-1 length), segA, segB (offset by recording-1 length) -> mix_audio.ps1 -> finalize_audio.sh
brand:  IntroAt = hook length (6.3 s here); long end screen is appended (+15 s), the sting overlays, no time inserted.
Timeline after the join: T = recording2_time + (hook + (joinA - startA) - joinB).
#>
$g = "$env:USERPROFILE\.claude\skills\gameplay-longform-shorts\scripts"
$R = "$env:USERPROFILE\Videos\PS5 Recordings"
$W = "$PSScriptRoot"; Set-Location $W
& "$g\render_segments.ps1" -Source "$R\<rec2>.mp4" -Segments hook.txt -Audio long.m4a -Out hook4k.mp4 -WorkDir "$W\k_hook"
& "$g\render_segments.ps1" -Source "$R\<rec1>.mp4" -Segments segA.txt -Audio long.m4a -Out A4k.mp4 -WorkDir "$W\k_A"
& "$g\render_segments.ps1" -Source "$R\<rec2>.mp4" -Segments segB.txt -Audio long.m4a -Out B4k.mp4 -WorkDir "$W\k_B"   # 73 min of 4K took ~1 h 50 min on the RTX 5070
Set-Content cat4k.txt "file 'k_hook/video.mp4'`nfile 'k_A/video.mp4'`nfile 'k_B/video.mp4'" -Encoding ascii
ffmpeg -y -v error -f concat -safe 0 -i cat4k.txt -i long.m4a -map 0:v -map 1:a -c copy -movflags +faststart long_raw4k.mp4
& "$env:USERPROFILE\.claude\skills\video-edit\brand\brand_wrap.ps1" -Video long_raw4k.mp4 -Mode long -IntroAt 6.3 -Note '<Game>' -Kind gameplay -Next '<next>' -Out long_final4k.mp4
# Short: sh.txt = 11-13 action clips (3-4 s) in horizontal time, snap_cuts.py on the mic, then
# render_segments.ps1 -Source <vertical>.mp4 -SourceOffset <sync_offset> -Punch -Width 2160 -Height 3840, brand_wrap.ps1 -Mode short
