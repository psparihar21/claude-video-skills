"""finalize.py P OUT : join p{P}_final4k pieces + p{P}_audio.m4a straight into OUT (one pass, -c copy, faststart),
deleting each piece once ffmpeg has moved past it, so the disk never holds the 4K video twice (C: has ~190 GB for ~120 GB of finals).
A piece counts as consumed when a LATER piece is the one ffmpeg holds open (exclusive CreateFile fails with a sharing violation).
Then checks: frame count, A/V duration within 0.05 s, 3840x2160 HEVC + one AAC track."""
import os, sys, subprocess, json, time, threading, ctypes
from ctypes import wintypes
P, OUT = int(sys.argv[1]), sys.argv[2]; D = f'p{P}_final4k'
names = [l.split("'")[1] for l in open(f'{D}/list.txt') if l.strip()]
want = sum(round(p['dur'] * 30) for p in json.load(open(f'p{P}_pieces.json')))
assert all(os.path.exists(f'{D}/{n}') for n in set(names)), 'missing pieces'
last_use = {n: i for i, n in enumerate(names)}
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.restype = wintypes.HANDLE
def in_use(path):
    h = k32.CreateFileW(path, 0x80000000, 0, None, 3, 0x80, None)   # GENERIC_READ, no sharing, OPEN_EXISTING
    if h == wintypes.HANDLE(-1).value: return ctypes.get_last_error() == 32   # ERROR_SHARING_VIOLATION
    k32.CloseHandle(h); return False
done = threading.Event(); freed = [0]
def reaper():
    i = 0
    while not done.is_set():
        cur = next((j for j in range(i, len(names)) if in_use(os.path.abspath(f'{D}/{names[j]}'))), None)
        if cur is not None:
            for j in range(i, cur):
                if last_use[names[j]] == j:
                    try: freed[0] += os.path.getsize(f'{D}/{names[j]}'); os.remove(f'{D}/{names[j]}')
                    except OSError: pass
            i = cur
        time.sleep(0.2)
t = threading.Thread(target=reaper, daemon=True); t.start()
r = subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{D}/list.txt', '-i', f'p{P}_audio.m4a',
                    '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-metadata:s:a:0', 'language=eng', OUT], capture_output=True, text=True)
done.set(); t.join(timeout=30)
print('freed during concat', round(freed[0] / 1e9, 1), 'GB', flush=True)
if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,codec_type,width,height,nb_read_packets,duration', '-of', 'json', OUT], capture_output=True, text=True).stdout)['streams']
v = [s for s in pr if s['codec_type'] == 'video'][0]; a = [s for s in pr if s['codec_type'] == 'audio']
print('video', v['codec_name'], v['width'], v['height'], 'frames', v['nb_read_packets'], 'want', want, '| audio tracks', len(a), 'A/V', round(float(a[0]['duration']) - float(v['duration']), 3))
assert int(v['nb_read_packets']) == want and v['codec_name'] == 'hevc' and (v['width'], v['height']) == (3840, 2160) and len(a) == 1
assert abs(float(a[0]['duration']) - float(v['duration'])) <= 0.05
print('FINAL_DONE', OUT)
