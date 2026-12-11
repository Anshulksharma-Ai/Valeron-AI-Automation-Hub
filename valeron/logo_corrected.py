import json, sys
from pathlib import Path
p=Path(sys.argv[1]); d=json.loads((p/'voice.json').read_text()); w=d['words']
assert len(w)==53
groups=[
[(0,0,'Ye'),(1,1,'static'),(2,2,'logo'),(3,3,'dekho.')],
[(4,4,'Ab'),(5,6,'iska'),(7,7,'animation'),(8,8,'dekho.')],
[(9,10,'ChatGPT'),(11,11,'se'),(12,12,'kaho:')],
[(13,13,'ek'),(14,14,'SVG'),(15,15,'logo'),(16,16,'banao,')],
[(17,17,'aur'),(18,18,'CSS'),(19,19,'se'),(20,20,'animate'),(21,21,'karo.')],
[(22,22,'Code'),(23,23,'ko'),(24,24,'HTML file'),(25,25,'mein'),(26,26,'save'),(27,27,'karo,')],
[(28,28,'phir'),(29,29,'browser'),(30,30,'mein'),(31,31,'kholo.')],
[(32,32,'Dekho,'),(33,33,'logo'),(34,34,'draw'),(35,36,'ho raha hai,')],
[(37,37,'aur'),(38,38,'rang'),(39,39,'bhi'),(40,40,'badal'),(41,41,'rahe hain.')],
[(42,42,'Apna'),(43,43,'design'),(44,44,'banao.')],
[(45,45,'Agli'),(46,46,'branding'),(47,48,'ke liye')],
[(49,49,'ise'),(50,50,'save'),(51,52,'kar lo.')]]
def ts(t):
 c=round(t*100);return f'{c//360000}:{c//6000%60:02}:{c//100%60:02}.{c%100:02}'
head='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,48,&H00F4F4F4,&H00F4F4F4,&H000B1020,&H00000000,-1,0,0,0,100,100,0,0,1,1,0,5,60,100,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
lines=[]
for g in groups:
 for k,(a,b,word) in enumerate(g):
  start=w[a]['start']; end=w[g[k+1][0]]['start'] if k+1<len(g) else w[b]['end']+.13
  s=' '.join((r'{\c&H0061A5F4&}'+x[2]+r'{\c&H00F4F4F4&}') if j==k else x[2] for j,x in enumerate(g))
  lines.append(f'Dialogue: 0,{ts(start)},{ts(end)},Main,,0,0,0,,'+r'{\pos(508,1510)}'+s)
(p/'corrected.ass').write_text(head+'\n'.join(lines)+'\n')
