"""ascii_check.py: list non-ASCII characters in the job scripts and gfx job file (PowerShell 5.1 Get-Content/Set-Content mangles UTF-8)."""
import glob, json
for f in glob.glob('scripts/*.py') + glob.glob('scripts/*.ps1') + ['gfx/jobs.json']:
    t = open(f, encoding='utf-8', errors='replace').read().lstrip('﻿')
    bad = [i for i, c in enumerate(t) if ord(c) > 127]
    if bad: print(f, len(bad), repr(t[max(0, bad[0] - 40):bad[0] + 20]))
print('checked')
