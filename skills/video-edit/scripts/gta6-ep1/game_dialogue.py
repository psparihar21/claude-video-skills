"""English in-game dialogue (word timestamps) for the Short windows, CPU int8 (keeps the GPU free and away from the CUDA blue screen)."""
import json, subprocess, numpy as np
from faster_whisper import WhisperModel
WIN = [(1040,1190),(2740,2980),(3000,3150),(4740,4960),(5230,5530),(5630,5820),(7200,7680)]
m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=12)
out = []
for a, b in WIN:
    pcm = subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i','game_clean.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm,np.float32), language='en', word_timestamps=True, vad_filter=True, beam_size=5, condition_on_previous_text=False)
    for s in segs:
        out.append({'start':round(a+s.start,2),'end':round(a+s.end,2),'text':s.text.strip(),'words':[[round(a+w.start,2),round(a+w.end,2),w.word.strip()] for w in s.words or []]})
    print('window', a, b, 'done', flush=True)
json.dump(out, open('game_dialogue.json','w'), indent=0); print('DIALOGUE_DONE', len(out))
