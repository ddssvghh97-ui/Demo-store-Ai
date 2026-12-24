"""Render only the reviewed Demo Store Kidilo takes. Requires ffmpeg with libass."""
import sys, subprocess, tempfile, argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--choice',action='store_true',help='Alternative on-screen hook')
a=p.parse_args()
# file, source frame at 30 fps, frames to show
pictures=[(9731,80,36),(9712,36,45),(9726,12,33),
          (9722,5,68),(9725,95,66),(9705,0,44),(9729,186,55),
          (9724,4,141)]
voice=[(9712,0,114),(9722,5,134),(9705,0,99),(9724,4,141)]
assert sum(r[2] for r in pictures)==sum(r[2] for r in voice)
ids=list(dict.fromkeys(r[0] for r in pictures))
cmd=['ffmpeg','-v','error','-nostdin','-n','-filter_complex_threads','3']
for n in ids:
    file=a.folder/f'IMG_{n}.mp4'
    if not file.is_file():sys.exit('Missing '+str(file))
    cmd+=['-threads','2','-i',str(file.resolve())]
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Text,DejaVu Sans,47,&H00FFFFFF,&H00FFFFFF,&H00432A19,&H00432A19,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
def stamp(n):
    return '0:00:%05.2f'%(n/30)
def card(i,j,label):
    def line(k,s):
        return f'Dialogue: {k},{stamp(i)},{stamp(j)},Text,,0,0,0,,{s}\n'
    return (line(0,r'{\an7\pos(72,910)\1c&H442714&\p1}m 0 0 l 548 0 548 94 0 94')
            +line(1,r'{\an7\pos(620,910)\1c&H228AFF&\p1}m 0 0 l 9 0 9 94 0 94')
            +line(2,r'{\pos(346,955)\fad(60,40)}'+label))
titles=[(0,81,'سفر لو كشخة؟' if a.choice else 'محتارة شنو تختارين؟'),(81,114,'KIDILO'),
        (114,182,'للسفر؟ الخفيفة'),(182,248,'للكشخة؟ الفخامة'),(248,292,'يد قلّاب'),
        (292,347,'عجلات تفتر ٣٦٠°'),(347,397,'DEMO STORE'),(397,488,'راسلينا بكلمة «عربة»')]
f=[]
for k,(n,start,count) in enumerate(pictures):
    f.append(f'[{ids.index(n)}:v]fps=30,trim=start_frame={start}:end_frame={start+count},setpts=PTS-STARTPTS,scale=720:1280:flags=lanczos,setsar=1,format=yuv420p[v{k}]')
for k,(n,start,count) in enumerate(voice):
    d=count/30
    f.append(f'[{ids.index(n)}:a]atrim=start={start/30}:duration={d},asetpts=PTS-STARTPTS,highpass=f=75,loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000,apad,atrim=duration={d},afade=t=in:d=0.008,afade=t=out:st={d-.018}:d=0.018[a{k}]')
f.append(''.join(f'[v{i}]' for i in range(len(pictures)))+f'concat=n={len(pictures)}:v=1:a=0,ass=titles.ass[v]')
f.append(''.join(f'[a{i}]' for i in range(len(voice)))+f'concat=n={len(voice)}:v=0:a=1[a]')
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp)/'titles.ass').write_text(head+''.join(card(*row) for row in titles),encoding='utf8')
    subprocess.run(cmd+['-filter_complex',';'.join(f),'-map','[v]','-map','[a]','-c:v','libx264','-threads','5','-preset','veryfast','-crf','17','-c:a','aac','-b:a','160k','-movflags','+faststart',str(a.output.resolve())],cwd=tmp,check=True)
