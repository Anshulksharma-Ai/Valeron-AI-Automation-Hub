"""Local VoiceStudio adapter. No external provider, model download or publish."""
import base64, json, os, re, urllib.request
from urllib.parse import quote, urlsplit
from pathlib import Path
def synthesize(text, voice_id, model_id, outdir, base_url="http://127.0.0.1:3900"):
    u=urlsplit(base_url)
    if u.scheme!="http" or u.hostname not in {"127.0.0.1","localhost","::1"} or u.username or u.password or u.path not in {"","/"} or u.query or u.fragment:
        raise ValueError("only local VoiceStudio endpoint allowed")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",voice_id) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",model_id):
        raise ValueError("explicit installed engine and voice required")
    if model_id.lower() in {"default","omnivoice","omnivoice-subprocess","omnivoice-gguf"} or model_id.startswith("eleven_"):
        raise ValueError("default or unmapped model not approved")
    if os.environ.get("VALERON_MODEL_RIGHTS_VERIFIED")!="1":
        raise RuntimeError("model and voice rights must be independently reviewed first")
    req=urllib.request.Request(base_url.rstrip("/")+"/elevenlabs/v1/text-to-speech/"+quote(voice_id,safe="")+"/with-timestamps?output_format=wav_44100",data=json.dumps({"text":text,"model_id":model_id,"language_code":"hi"}).encode(),headers={"Content-Type":"application/json"},method="POST")
    key=os.environ.get("OMNIVOICE_API_KEY")
    if key:req.add_header("xi-api-key",key)
    with urllib.request.urlopen(req,timeout=180) as res:
        if res.headers.get("X-OmniVoice-Alignment","").lower()!="recognized":raise RuntimeError("recognized speech alignment required")
        data=json.loads(res.read(25_000_000))
    audio=base64.b64decode(data["audio_base64"],validate=True)
    if len(audio)<1000 or audio[:4]!=b"RIFF" or audio[8:12]!=b"WAVE":raise RuntimeError("expected nonempty WAV")
    alignment=data.get("alignment") or data.get("normalized_alignment")
    if not alignment:raise RuntimeError("missing alignment")
    chars=alignment.get("characters",[]);starts=alignment.get("character_start_times_seconds",[]);ends=alignment.get("character_end_times_seconds",[])
    if not chars or len(chars)!=len(starts) or len(chars)!=len(ends) or any(s<0 or e<s for s,e in zip(starts,ends)) or any(b<a for a,b in zip(starts,starts[1:])):raise RuntimeError("invalid alignment")
    out=Path(outdir);out.mkdir(parents=True,exist_ok=True)
    (out/"voice.wav").write_bytes(audio)
    (out/"alignment.json").write_text(json.dumps({"alignment":alignment,"model":model_id,"status":"recognized; listening and script checks still required"},ensure_ascii=False))
    return out/"voice.wav"
