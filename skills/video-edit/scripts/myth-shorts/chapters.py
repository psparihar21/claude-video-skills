import json
C = """0:00 HOOK
1:05 M2 Secret Vehicle Menu
2:01 M3 Side-Mirror Collision
3:02 M4 Tight-Parking Squeeze
4:31 M5 Flip Your Car by Hand
5:45 M6 Revving Blows the Engine
7:26 M7 Light Poles Break
8:10 M8 Fly Through the Windshield
9:44 M9 Tailgating Freaks Out NPCs
11:03 M10 Gas Station Explodes
11:39 M11 Taxi Fast Travel
12:55 M12 Unlimited Hurry Up
14:06 M13 Escape Cops in a Taxi
16:10 M14 Snapmatic Shows Locations
18:17 M15 Photos Make People Angry
20:40 M16 Photograph the Cops
21:49 M17 Cap + Shades Fool the Cops
23:17 M18 Free Guns in Cop Cars
24:19 M19 Siren Pulls Cars Over
25:14 M20 Drink and Drive
27:47 M21 Dive to Escape the Cops
28:56 M22 Your Car Gets Impounded
29:39 M23 Arthur Morgan's Hat
31:09 M24 Eating Makes You Fat
33:35 M25 Shot Boats Sink
36:01 M26 Jason Raises His Gun in Water
36:49 M27 Cars Drive Underwater
38:33 B Alligators in the Rivers
38:57 M28 Rip an ATM with a Tow Truck
40:40 M29 Shove a Shopping Cart
41:38 M30 Medkits in Ambulances
42:06 M31 Fire Truck Water Cannon
42:52 M32 Watches Show Real Time
43:58 M33 The Forklift
46:01 M34 Stop a Train with Your Car
46:27 M35 Drive the Train
48:04 M36 Start a Forest Fire
48:36 M37 Adrenaline Survives a Penthouse Jump
49:32 M38 Shoot the Moon
50:41 S SECRET MYTH: Hidden fastest car
54:51 END"""
out = []
for l in C.splitlines():
    t, k, *n = l.split(' ', 2); m, s = t.split(':'); out.append(dict(t=int(m) * 60 + int(s), key=k, name=n[0] if n else ''))
W = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts"
segs = json.load(open(W + r"\transcript\segments.json", encoding='utf-8'))
with open(W + r"\transcript\by_myth.txt", 'w', encoding='utf-8') as f:
    for a, b in zip(out, out[1:]):
        f.write(f"\n## {a['key']} {a['name']} [{a['t']}-{b['t']}]\n")
        for s in segs:
            if a['t'] - 1 <= s['start'] < b['t']:
                f.write(f"{s['start']:7.1f}-{s['end']:7.1f} {s['text'].strip()}\n")
json.dump(out, open(W + r"\chapters.json", 'w'), indent=0)
