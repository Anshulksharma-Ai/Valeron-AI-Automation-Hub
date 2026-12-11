import json, pathlib, sys, numpy as np, soundfile as sf, torch
from kokoro import KPipeline
from faster_whisper import WhisperModel
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
torch.set_num_threads(2)
p=KPipeline(lang_code="h",repo_id="hexgrad/Kokoro-82M")
lines=[
"ये स्टैटिक लोगो देखो। अब इसका ऐनिमेशन देखो।",
"चैट जी पी टी से कहो, एक एस वी जी लोगो बनाओ, और सी एस एस से ऐनिमेट करो।",
"कोड को एच टी एम एल फ़ाइल में सेव करो, फिर ब्राउज़र में खोलो।",
"देखो, लोगो ड्रॉ हो रहा है, और रंग भी बदल रहे हैं।",
"अपना डिज़ाइन बनाओ। अगली ब्रांडिंग के लिए इसे सेव कर लो।"]
clips=[];timing=[];start=0
for i,s in enumerate(lines):
    audio=np.concatenate([r.audio.cpu().numpy() for r in p(s,voice="hm_omega",speed=1.04) if r.audio is not None])
    assert len(audio)>24000 and np.max(np.abs(audio))>.025
    audio=np.r_[audio,np.zeros(6000,dtype=np.float32)]
    clips.append(audio);end=start+len(audio)/24000
    timing.append({"start":start,"end":end,"text":s});start=end
audio=np.concatenate(clips);sf.write(out/"voice.wav",audio,24000)
assert 12<start<45
asr=WhisperModel("base",device="cpu",compute_type="int8",cpu_threads=2)
segments,info=asr.transcribe(str(out/"voice.wav"),language="hi",word_timestamps=True,beam_size=3)
words=[{"start":w.start,"end":w.end,"word":w.word,"probability":w.probability} for s in segments for w in s.words]
assert len(words)>=15,"insufficient recognized speech"
(out/"voice.json").write_text(json.dumps({"voice":"Kokoro hm_omega","duration":start,"beats":timing,"words":words,"recognized":" ".join(w["word"] for w in words)},ensure_ascii=False))
print("Voice seconds",start,"ASR words",len(words),flush=True)
