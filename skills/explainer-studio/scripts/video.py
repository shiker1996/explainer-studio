import os,subprocess as sp,shutil
from pathlib import Path

def run(r,*args):
    sp.run(list(map(str,args)),cwd=r,check=True)

def encode(r,t,sample):
    node=shutil.which('node')
    run(r,node,'node_modules/typescript/bin/tsc','--noEmit')
    cli=r/'node_modules/@remotion/cli/remotion-cli.js'
    chrome=os.getenv('REMOTION_BROWSER_EXECUTABLE')
    for path in ['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe']:
        if not chrome and Path(path).exists():chrome=path
    def render(comp,path,*flags):
        extra=['--browser-executable='+chrome] if chrome else []
        run(r,node,cli,'render','src/index.tsx',comp,path,'--muted','--crf=15','--overwrite','--log=error',*extra,*flags)
    n=min(t['frames'],900) if sample else t['frames']+90
    target='sample' if sample else 'final'
    render('Film','renders/picture.mp4','--frames=0-'+str(n-1))
    if sample:render('Outro','renders/outro.mp4')
    from studio import read
    extra=['-i','public/sfx.wav'] if read(r/'studio.json')['sfx'] else []
    audio='[1:a][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.94:level=0:latency=1,' if extra else '[1:a]'
    run(r,'ffmpeg','-loglevel','error','-y','-i','renders/picture.mp4','-i','public/voice.wav',*extra,
        '-filter_complex',audio+'apad[a]','-map','0:v','-map','[a]','-t',str(n/30),'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','renders/'+target+'.mp4')

def stamp(frame):
    ms=round(frame*1000/30)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def inspect_video(r,t):
    cues=t['cues']
    lines=[]
    for i,c in enumerate(cues,1):
        lines.append(f"{i}\n{stamp(c['from']-1)} --> {stamp(c['to'])}\n{c['text']}\n")
    (r/'renders/final.srt').write_text('\n'.join(lines),encoding='utf-8-sig')
    for i in range(0,len(cues),40):
        batch=cues[i:i+40]
        expr='+'.join('eq(n,%d)'%(c['from']-1+min(10,(c['to']-c['from'])//2)) for c in batch)
        run(r,'ffmpeg','-loglevel','error','-y','-i','renders/final.mp4','-vf',"select='"+expr+"'",'-fps_mode','vfr','-start_number',i+1,'-q:v','2','qc/C%03d.jpg')
    run(r,'ffmpeg','-loglevel','error','-y','-i','renders/final.mp4','-vf',f"select='gte(n,{t['frames']})',scale=90:160,tile=10x9",'-frames:v','1','qc/outro.jpg')
