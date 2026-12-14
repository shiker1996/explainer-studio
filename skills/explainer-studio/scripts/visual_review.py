"""Sample the central picture, excluding the chapter heading and subtitles."""
import subprocess,sys,json
from pathlib import Path
from PIL import Image,ImageChops,ImageStat,ImageDraw
root=Path(sys.argv[1]).resolve()
name=sys.argv[2]
assert name in ('sample','final')
q=root/'qc'
q.mkdir(exist_ok=True)
shots=json.loads((root/'src/plan.json').read_text(encoding='utf-8-sig'))
t=json.loads((root/'src/timeline.json').read_text(encoding='utf-8-sig'))
starts={c['id']:c['from'] for c in t['cues']}
p=subprocess.Popen(['ffmpeg','-v','error','-i',str(root/'renders'/(name+'.mp4')),'-vf','fps=1,scale=180:320','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
prev=None
lines=['second,shot,mean_rgb_difference,review']
i=run=0
while buf:=p.stdout.read(180*320*3):
    im=Image.frombytes('RGB',(180,320),buf)
    roi=im.crop((0,34,180,262))
    delta=sum(ImageStat.Stat(ImageChops.difference(roi,prev)).mean)/3 if prev else 0
    run=run+1 if prev and delta<2 else 0
    prev=roi
    shot=next((s['id'] for s in reversed(shots) if starts[s['first']]<=30*i+16),'intro') if i*30+16<=t['frames'] else 'outro'
    lines.append(f'{i},{shot},{delta:.2f},{int(run>=4)}')
    if i%15==0:sheet=Image.new('RGB',(900,1020),'#101e2b')
    x,y=i%5*180,i%15//5*340
    sheet.paste(im,(x,y))
    ImageDraw.Draw(sheet).text((x+4,y+321),f'{i:03}s  {shot}',fill='white')
    i+=1
    if i%15==0:sheet.save(q/f'{name}-{(i-1)//15:02}.jpg',quality=92)
if p.wait() or not i:raise RuntimeError('无法解码视频')
if i%15:sheet.save(q/f'{name}-{(i-1)//15:02}.jpg',quality=92)
(q/(name+'-motion.csv')).write_text('\n'.join(lines),encoding='utf8')
print(i,'seconds;',sum(s.endswith(',1') for s in lines),'review points')
