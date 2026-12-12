import json, pathlib, sys, numpy as np, soundfile as sf, torch
from kokoro import KPipeline
from faster_whisper import WhisperModel
from difflib import SequenceMatcher
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
torch.set_num_threads(2)
p=KPipeline(lang_code="h",repo_id="hexgrad/Kokoro-82M")
lines=[("ये प्रोडक्ट ऐड किसी कैमरे से शूट नहीं किया।","Ye product ad kisi camera se shoot nahi kiya."),("गिव मोशन में कोड से लाइट, कैमरा और मोशन डिज़ाइन कर सकते हो।","GiveMotion mein code se light, camera aur motion design kar sakte ho."),("ये एक असली रेंडर है, कोई वीडियो टेम्पलेट नहीं।","Ye ek asli render hai, koi video template nahi."),("गिटहब पर इसका सोर्स कोड मिलता है।","GitHub par iska source code milta hai.")]
clips=[];beats=[];start=0
for text,roman in lines:
 audio=np.concatenate([r.audio.cpu().numpy() for r in p(text,voice="hm_omega",speed=1.05) if r.audio is not None])
 assert len(audio)>12000 and np.max(np.abs(audio))>.025
 audio=np.r_[audio,np.zeros(3600,dtype=np.float32)];end=start+len(audio)/24000
 clips.append(audio);beats.append({"start":start,"end":end,"text":text,"roman":roman});start=end
sf.write(out/"voice.wav",np.concatenate(clips),24000)
model=WhisperModel("base",device="cpu",compute_type="int8",cpu_threads=2)
segments,_=model.transcribe(str(out/"voice.wav"),language="hi",word_timestamps=True,beam_size=5)
words=[{"start":w.start,"end":w.end,"word":w.word,"prob":w.probability} for s in segments for w in s.words]
assert len(words)>14
(out/"voice.json").write_text(json.dumps({"duration":start,"beats":beats,"words":words},ensure_ascii=False))
print("Actual narration",start,"seconds; recognized words",len(words),flush=True)
