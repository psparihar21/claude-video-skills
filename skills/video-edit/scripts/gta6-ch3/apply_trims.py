"""apply_trims.py: trims.json (trim_plan.py 20 3 3, reviewed by eye on sheets/trim_*.jpg, 2026-12-07) minus the vetoed story beats -> trims_ok.json."""
import json
T = json.load(open('trims.json'))
VETO = {37: 'pawn shop safe-cracking', 42: 'smashing the jewelry cases', 43: 'jewelry store safe', 56: 'Donovan Banks safe',
        67: 'damaging the drug lab', 84: 'ice-box discovery in the garage', 92: 'motorbike chase', 94: 'basketball-card clue', 120: 'Part 2 ending'}
CHANGE = {51: [3, 2767.0, 2835.0]}   # only the parking-lot walk before the masked break-in goes
out = [CHANGE.get(i, t) for i, t in enumerate(T) if i not in VETO]
json.dump(out, open('trims_ok.json', 'w'))
print(len(out), 'trims kept of', len(T), '| removes', round(sum(b - a for _, a, b in out) / 60, 1), 'min')
