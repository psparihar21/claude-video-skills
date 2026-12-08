"""card_jobs.py [KEY ...] -> gfx/card_jobs.json for run_cards.ps1: the long video's own myth card (brand/hf/myth_card.html),
same label / number / name / shape as in the long video, rendered again with alpha so the Short can show it smaller and on its own."""
import json, sys; sys.path.insert(0, __import__("os").path.dirname(__file__))
from pathlib import Path
W = Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts")
NAMES = {1: 'Indicators Work', 2: 'Secret Vehicle Menu', 3: 'Side-Mirror Collision', 4: 'Tight-Parking Squeeze', 5: 'Flip Your Car by Hand',
         6: 'Revving Blows the Engine', 7: 'Light Poles Break', 8: 'Fly Through the Windshield', 9: 'Tailgating Freaks Out NPCs',
         10: 'Gas Station Explodes', 11: 'Taxi Fast Travel', 12: 'Unlimited "Hurry Up"', 13: 'Escape Cops in a Taxi',
         14: 'Snapmatic Shows Locations', 15: 'Photos Make People Angry', 16: 'Photograph the Cops', 17: 'Cap + Shades Fool the Cops',
         18: 'Free Guns in Cop Cars', 19: 'Siren Pulls Cars Over', 20: 'Drink and Drive', 21: 'Dive to Escape the Cops',
         22: 'Your Car Gets Impounded', 23: "Arthur Morgan's Hat", 24: 'Eating Makes You Fat', 25: 'Shot Boats Sink',
         26: 'Jason Raises His Gun in Water', 27: 'Cars Drive Underwater', 28: 'Rip an ATM with a Tow Truck', 29: 'Shove a Shopping Cart',
         30: 'Medkits in Ambulances', 31: 'Fire Truck Water Cannon', 32: 'Watches Show Real Time', 33: 'The Forklift',
         34: 'Stop a Train with Your Car', 35: 'Drive the Train', 36: 'Start a Forest Fire', 37: 'Adrenaline vs Penthouse Jump',
         38: 'Shoot the Moon'}  # card names from the long edit's myth_plan.py
SHAPES = ['triangle', 'circle', 'cross', 'square']

def card_vars(k):
    if k == 'B': return {'label': 'BONUS MYTH', 'num': '+1', 'name': 'Alligators in the rivers', 'shape': SHAPES[27 % 4]}
    if k == 'S': return {'label': 'SECRET MYTH', 'num': '??', 'name': 'Hidden fastest car', 'shape': SHAPES[39 % 4]}
    n = int(k[1:]); i = n - 1 if n <= 27 else n  # long-video order: 1-27, bonus, 28-38, secret
    return {'label': 'MYTH', 'num': f'#{n:02d}', 'name': NAMES[n], 'shape': SHAPES[i % 4]}

if __name__ == '__main__':
    from plan import M
    keys = sys.argv[1:] or list(M)
    (W / 'gfx').mkdir(exist_ok=True)
    json.dump([[f'card_{k}', card_vars(k)] for k in keys], open(W / 'gfx' / 'card_jobs.json', 'w'), indent=0)
    print(len(keys), 'cards')
