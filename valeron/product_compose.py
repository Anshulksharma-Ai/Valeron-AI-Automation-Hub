import pathlib,sys,json,html
out=pathlib.Path(sys.argv[1]);d=json.loads((out/"voice.json").read_text());b=d["beats"];duration=d["duration"]
template=(pathlib.Path(__file__).resolve().parents[1]/"examples/product-motion-gm.html").read_text()
# Correct script captions, use recognized word timings only where count matches;
# otherwise phrase-level timing from actual synthesized clips, clearly reported.
caps=[];alignment=[]
for beat in b:
 w=[x for x in d["words"] if beat["start"]<=x["start"]<beat["end"]];r=beat["roman"].split()
 exact=len(w)==len(r) and all(x["prob"]>=.5 for x in w)
 if exact:
  for i in range(0,len(r),3):caps.append({"s":w[i]["start"],"e":min(beat["end"],w[min(i+2,len(w)-1)]["end"]+.12),"text":" ".join(r[i:i+3])})
 else:
  for i in range(0,len(r),3):caps.append({"s":beat["start"]+(beat["end"]-beat["start"])*i/len(r),"e":beat["start"]+(beat["end"]-beat["start"])*min(i+3,len(r))/len(r),"text":" ".join(r[i:i+3])})
 alignment.append({"matched_count_and_confidence":exact,"recognized":" ".join(x["word"] for x in w),"script":beat["text"]})
(out/"product.html").write_text(template.replace("__DURATION__",str(duration)).replace("__BEATS__",json.dumps(b,ensure_ascii=False)).replace("__CAPS__",json.dumps(caps)))
(out/"alignment-review.json").write_text(json.dumps(alignment,ensure_ascii=False))
