"""GTA 6 myths -> 18 Shorts. Times are seconds in UPLOAD/GTA6-Myths-final-4K.mp4 (the approved long cut).
Each myth: (key, top title, verdict C/B/H, [(a, b), ...]) - ranges cut at word ends from transcript/words.json,
proof shots picked on contact sheets, every range that holds a verdict line contains its burned-in stamp (stamps.json)."""
M = {
 'M1':  ('#1',  'DO INDICATORS WORK?', 'C', [(25.7, 33.1), (37.0, 49.1)]),
 'M2':  ('#2',  'SECRET CAR MENU?', 'C', [(64.5, 72.4), (95.3, 105.0), (113.3, 117.7)]),
 'M3':  ('#3',  'DO SIDE MIRRORS BREAK?', 'C', [(120.1, 129.1), (158.0, 169.5)]),
 'M4':  ('#4',  'SQUEEZE OUT OF A TIGHT SPOT?', 'C', [(181.1, 192.9), (260.1, 267.1)]),
 'M5':  ('#5',  'FLIP YOUR CAR BY HAND?', 'C', [(271.6, 280.0), (286.0, 292.2), (303.9, 307.8), (315.0, 317.1), (321.8, 327.4), (329.6, 346.0)]),
 'M6':  ('#6',  'CAN REVVING BLOW THE ENGINE?', 'B', [(345.9, 354.1), (420.0, 431.5), (439.4, 445.4)]),
 'M7':  ('#7',  'DO LIGHT POLES BREAK?', 'C', [(445.5, 448.5), (456.6, 460.4), (463.5, 477.8), (485.9, 488.8)]),
 'M8':  ('#8',  'FLY THROUGH THE WINDSHIELD?', 'C', [(491.2, 501.95), (502.4, 505.2), (517.5, 523.0), (555.0, 573.0), (574.4, 582.6)]),
 'M9':  ('#9',  'TAILGATE NPCs = PANIC?', 'C', [(583.8, 596.9), (651.0, 662.5)]),
 'M10': ('#10', 'DOES THE GAS STATION EXPLODE?', 'C', [(663.0, 669.0), (672.5, 676.0), (680.5, 698.9)]),
 'M11': ('#11', 'TAXI FAST TRAVEL?', 'C', [(698.9, 700.7), (728.5, 733.9), (736.9, 745.6), (767.6, 775.7)]),
 'M12': ('#12', "UNLIMITED 'HURRY UP'?", 'B', [(776.5, 789.3), (805.0, 815.2), (838.6, 842.0)]),
 'M13': ('#13', 'ESCAPE THE COPS IN A TAXI?', 'H', [(846.9, 853.0), (914.0, 921.2), (938.5, 945.0), (965.2, 968.4)]),
 # M14 / M15 / M32 re-cut 2026-12-04 (user: "short 14 ... skips most of the thing"): the whole test now, not only setup + verdict
 'M14': ('#14', 'SNAPMATIC SHOWS LOCATIONS?', 'C', [(970.0, 990.8), (993.8, 997.0), (1013.2, 1019.1), (1044.0, 1056.2), (1062.4, 1065.3), (1086.9, 1097.9)]),
 'M15': ('#15', 'PHOTOS MAKE PEOPLE ANGRY?', 'B', [(1097.9, 1106.8), (1108.0, 1112.0), (1122.0, 1128.0), (1131.0, 1139.2), (1145.8, 1152.5),
                                                  (1223.0, 1227.4), (1236.5, 1239.8)]),
 'M16': ('#16', 'PHOTOGRAPH THE COPS?', 'C', [(1241.0, 1246.9), (1266.0, 1276.0), (1289.5, 1301.1)]),
 'M17': ('#17', 'CAP + SHADES FOOL THE COPS?', 'C', [(1312.5, 1318.1), (1349.5, 1363.8), (1378.8, 1381.9)]),
 'M18': ('#18', 'FREE GUNS IN COP CARS?', 'C', [(1399.4, 1410.6), (1412.0, 1418.5), (1427.3, 1430.5)]),
 'M19': ('#19', 'SIREN PULLS CARS OVER?', 'C', [(1459.0, 1467.4), (1481.0, 1486.0), (1496.0, 1506.4)]),
 'M20': ('#20', 'DRINK AND DRIVE?', 'C', [(1514.5, 1516.8), (1524.3, 1531.4), (1592.5, 1606.0), (1640.0, 1652.0), (1652.8, 1664.2)]),
 'M21': ('#21', 'DIVE TO ESCAPE THE COPS?', 'B', [(1667.3, 1673.4), (1705.0, 1716.0), (1722.6, 1729.0), (1732.8, 1735.5)]),
 'M22': ('#22', 'DOES YOUR CAR GET IMPOUNDED?', 'C', [(1736.9, 1744.1), (1750.0, 1757.5)]),
 # M23 got its own Short 2026-12-04 (user: "deserves its own short, make that with the map and locations")
 'M23': ('#23', "ARTHUR MORGAN'S HAT?", 'C', [(1780.0, 1795.7), (1809.6, 1820.0), (1823.8, 1825.6), (1828.8, 1830.8), (1833.0, 1837.0), (1838.8, 1847.0)]),
 'M24': ('#24', 'EATING MAKES YOU FAT?', 'C', [(1869.3, 1873.8), (1891.8, 1899.0), (1935.2, 1941.0), (1994.7, 2003.6)]),
 'M25': ('#25', 'DO SHOT BOATS SINK?', 'C', [(2015.4, 2017.6), (2022.8, 2028.0), (2125.3, 2129.2), (2142.9, 2148.1), (2155.2, 2157.9)]),
 'M26': ('#26', 'GUN UP IN THE WATER?', 'C', [(2164.8, 2173.0), (2180.6, 2184.6), (2193.0, 2199.1), (2200.4, 2204.0)]),
 'M27': ('#27', 'CAN CARS DRIVE UNDERWATER?', 'B', [(2209.9, 2217.8), (2292.0, 2302.1), (2303.9, 2305.6)]),
 'B':   ('BONUS', 'ALLIGATORS IN THE RIVERS?', 'C', [(2316.0, 2336.9)]),
 'M28': ('#28', 'RIP AN ATM WITH A TOW TRUCK?', 'C', [(2337.8, 2349.1), (2386.0, 2394.6), (2396.0, 2409.2), (2421.9, 2430.0), (2432.9, 2439.4)]),
 'M29': ('#29', 'SHOVE A SHOPPING CART?', 'C', [(2440.4, 2449.3), (2460.0, 2473.3)]),
 'M30': ('#30', 'MEDKITS IN AMBULANCES?', 'C', [(2497.8, 2516.5), (2518.4, 2521.3)]),
 'M31': ('#31', 'FIRE TRUCK WATER CANNON?', 'C', [(2527.0, 2531.0), (2540.0, 2541.4), (2551.5, 2567.3)]),
 'M32': ('#32', 'DO WATCHES SHOW REAL TIME?', 'C', [(2572.9, 2584.4), (2585.0, 2588.6), (2599.2, 2602.0), (2603.4, 2611.2), (2617.4, 2621.0)]),
 'M33': ('#33', 'WHAT CAN THE FORKLIFT LIFT?', 'C', [(2640.8, 2652.6), (2661.3, 2672.4), (2702.0, 2712.7), (2713.0, 2717.8), (2725.0, 2728.3), (2747.3, 2753.3)]),
 'M34': ('#34', 'STOP A TRAIN WITH YOUR CAR?', 'C', [(2761.5, 2767.4), (2772.0, 2787.9)]),
 'M35': ('#35', 'CAN YOU DRIVE THE TRAIN?', 'B', [(2788.6, 2793.3), (2796.3, 2799.3), (2866.0, 2870.9), (2879.8, 2884.3)]),
 'M36': ('#36', 'START A FOREST FIRE?', 'H', [(2884.3, 2892.1), (2893.0, 2900.8), (2900.9, 2903.7), (2907.0, 2912.0)]),
 'M37': ('#37', 'ADRENALINE VS PENTHOUSE JUMP?', 'B', [(2916.4, 2931.0), (2945.5, 2970.0)]),
 'M38': ('#38', 'SHOOT THE MOON?', 'B', [(2972.8, 2978.0), (2987.2, 2992.5), (3000.0, 3008.0), (3036.8, 3040.6)]),
 'S':   ('SECRET', 'HIDDEN FASTEST CAR', None, [(3047.6, 3050.4), (3052.0, 3057.9), (3061.0, 3073.6), (3074.3, 3082.4), (3086.8, 3092.0),
                                              (3150.0, 3156.0), (3174.6, 3180.3), (3183.0, 3190.0)]),
}
MUSIC = {'h': ('Hyperfun.mp3', 0.0), 'f': ('Funkorama.mp3', 5.0)}
SHORTS = [  # (id, slug, myth keys, music, headline for combos)
 ('01', 'gas-station-explodes', ['M10'], 'h', None),
 ('02', 'flip-car-by-hand', ['M5'], 'f', None),
 ('03', 'fly-through-windshield', ['M8'], 'h', None),
 ('04', 'drink-and-drive', ['M20'], 'f', None),
 ('05', 'atm-tow-truck', ['M28'], 'h', None),
 ('06', 'forklift', ['M33'], 'f', None),
 ('07', 'penthouse-jump', ['M37'], 'h', None),
 ('08', 'secret-fastest-car', ['S'], 'f', None),
 ('09', 'car-details', ['M3', 'M4', 'M1'], 'h', '3 CAR MYTHS'),
 ('10', 'car-tricks', ['M7', 'M6', 'M2'], 'f', '3 CAR MYTHS'),
 ('11', 'npc-and-taxi', ['M9', 'M11', 'M12'], 'h', '3 TAXI MYTHS'),
 ('12', 'escape-the-cops', ['M13', 'M17', 'M21'], 'f', '3 COP MYTHS'),
 ('13', 'cops', ['M16', 'M18', 'M19', 'M22'], 'h', '4 COP MYTHS'),
 ('14', 'phone-and-camera', ['M14', 'M15', 'M32'], 'f', '3 PHONE MYTHS'),
 ('15', 'life-hacks', ['M24', 'M30'], 'h', '2 LIFE MYTHS'),
 ('16', 'water', ['M27', 'M25', 'M26', 'B'], 'f', '4 WATER MYTHS'),
 ('17', 'crazy-vehicles', ['M31', 'M29', 'M36'], 'h', '3 VEHICLE MYTHS'),
 ('18', 'train-and-moon', ['M34', 'M35', 'M38'], 'f', '3 WILD MYTHS'),
 ('19', 'arthur-morgan-hat', ['M23'], 'f', None),
]
PINS = {  # location pins (final-video time from, to, text), shown low in the game area
 'M23': [(1809.6, 1818.0, 'PORT GELLHORN'), (1828.8, 1837.0, 'YARD SALE')],
}
CLEAN_SKIP = {'M10', 'M28'}  # verdicts where the original recording is black after "wasted" (the long video shows a replay): keep the long video's picture
END_CUT = 1.0  # user 2026-12-04: the last second of every Short showed the start of the next myth
assert sorted(k for s in SHORTS for k in s[2]) == sorted(M), 'every myth in exactly one Short'
for k, (_, _, _, rs) in M.items():
    assert all(a < b for a, b in rs) and all(rs[i][1] <= rs[i + 1][0] for i in range(len(rs) - 1)), k
