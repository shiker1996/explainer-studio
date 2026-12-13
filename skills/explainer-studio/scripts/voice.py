import asyncio, hashlib, json, re, subprocess, wave, os
from pathlib import Path
import numpy as np

def norm(text):
    return ''.join(c.lower() for c in text if c.isalnum())

async def synth(text,voice,cache):
    import edge_tts
    key=hashlib.sha256((voice+'|+0%|'+text).encode()).hexdigest()
    mp3,meta=cache/(key+'.mp3'),cache/(key+'.json')
    if not (mp3.exists() and meta.exists()):
        buf=bytearray()
        words=[]
        async for item in edge_tts.Communicate(text,voice,rate='+0%',boundary='WordBoundary').stream():
            if item['type']=='audio':buf.extend(item['data'])
            if item['type']=='WordBoundary':words.append([item['text'],item['offset']/1e7])
        if not buf or not words:raise ValueError('没有音频或词边界 '+text)
        mp3.write_bytes(buf)
        meta.write_text(json.dumps(words))
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(mp3),'-ar','48000','-ac','1','-f','s16le','-'])
    x=np.frombuffer(raw,dtype='<i2')
    active=np.flatnonzero(np.abs(x.astype(float))>90)
    if not len(active):raise ValueError('静音 '+text)
    skip=max(0,int(active[0])-960)
    return x[skip:active[-1]+2401],json.loads(meta.read_text()),skip

async def build(root,voice):
    cache=root/'cache'
    cache.mkdir(exist_ok=True)
    cues=[];audio=[];pos=0;gap=0;chapter='';review=[]
    for line in (root/'script/narration.txt').read_text(encoding='utf-8-sig').splitlines():
        line=line.strip()
        if not line:
            gap=max(gap,30);continue
        if line.startswith('#'):
            chapter=re.sub(r'^#+\s*(?:CHAPTER\s+\d+\s*)?','',line)
            gap=45;continue
        chunks=[v.strip() for v in line.split('|')]
        if not all(norm(v) for v in chunks):raise ValueError(line)
        if pos:
            pos+=gap;audio.append(bytes(gap*3200))
        gap=10
        x,words,skip=await synth(''.join(chunks),voice,cache)
        n=(len(x)+1599)//1600
        audio.append(x.tobytes().ljust(n*3200,b'\0'))
        matched=norm(''.join(chunks))==norm(''.join(w for w,_ in words))
        points=[0];length=0
        for chunk in chunks[:-1]:
            length+=len(norm(chunk))
            offset=0;frame=None
            for w,t in words:
                if matched and offset==length:
                    frame=round((t-skip/48000)*30);break
                offset+=len(norm(w))
            if frame is None:
                review.append(line)
                frame=round(n*length/len(norm(''.join(chunks))))
            if not points[-1]<frame<n:raise ValueError('请调整字幕切分 '+line)
            points.append(frame)
        points.append(n)
        for text,a,b in zip(chunks,points,points[1:]):
            cues.append(dict(id='C%03d'%(len(cues)+1),chapter=chapter,text=text,**{'from':pos+a+1,'to':pos+b}))
        pos+=n
    if not pos:raise ValueError('旁白为空')
    with wave.open(str(root/'public/voice.wav'),'wb') as w:
        w.setparams((1,2,48000,0,'NONE',''));w.writeframes(b''.join(audio))
    (root/'src/timeline.json').write_text(json.dumps(dict(frames=pos,cues=cues,voice=voice,review=list(dict.fromkeys(review))),ensure_ascii=False,indent=2),encoding='utf8')
    print('配音秒数',pos/30,'字幕数',len(cues),'需复核分界',len(set(review)))
