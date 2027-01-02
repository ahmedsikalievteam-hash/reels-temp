import numpy as np, json
from faster_whisper import WhisperModel
a=np.fromfile('a16.raw',np.float32)
m=WhisperModel("medium",device="cpu",compute_type="int8")
seg,_=m.transcribe(a,language="ru",word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
out=[[w.start,w.end,w.word.strip()] for s in seg for w in s.words]
json.dump(out,open('words_med.json','w'),ensure_ascii=False)
print(' '.join(f'{w[2]}[{w[0]:.2f}]' for w in out))
