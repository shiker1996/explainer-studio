import argparse, asyncio, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path

HOME=Path(__file__).resolve().parents[1]
ORDER=['spec','research','narration','voice','storyboard','design','sample','build','render','qc','delivery']
GATES={'spec','narration','sample'}
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,data):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(path)
def need(ok,msg):
    if not ok:raise ValueError(msg)
def files(r,*names):
    for n in names:
        p=r/n
        need(p.is_file() and p.stat().st_size>0,'缺文件 '+n)
def init(r):
    need(not r.exists() or not any(r.iterdir()),'目标非空，保留现有文件')
    shutil.copytree(HOME/'assets/template',r,dirs_exist_ok=True)
    for folder in ['workflow','research','script','renders','qc','public']:(r/folder).mkdir(exist_ok=True)
    save(r/'workflow/studio.json',dict(stage='spec',waiting=False,history=[]))
    print('已创建',r)

def timing(r):
    t=read(r/'src/timeline.json')
    last=0;ids=set()
    for c in t['cues']:
        need(c['id'] not in ids and c['text'].strip() and last<c['from']<=c['to'] and (last or c['from']==1),'时间轴错误 '+c['id'])
        ids.add(c['id']);last=c['to']
    need(last and last==t['frames'],'时间轴与总帧数不符')
    with wave.open(str(r/'public/voice.wav'),'rb') as w:
        need(abs(w.getnframes()/w.getframerate()-last/30)<.04,'声音时长不符')
    return t

def plan(r):
    t=timing(r);cues=t['cues'];ids=[c['id'] for c in cues];used=set()
    start=0;rows=[]
    for shot in read(r/'src/plan.json'):
        name=shot['id']
        need(re.fullmatch('[A-Za-z0-9_-]+',name) and name not in used,'镜头编号无效 '+name)
        used.add(name)
        need(start<len(ids) and shot['first']==ids[start],'字幕重复或遗漏 '+name)
        stop=ids.index(shot['last'])+1
        need(stop>start and isinstance(shot['blender'],bool) and shot['title'].strip(),'镜头范围或标题错误 '+name)
        need(set(shot['actions'])==set(ids[start:stop]),'缺少或多余的画面事件 '+name)
        for k,v in shot['actions'].items():need(isinstance(v,str) and v.strip(),'空动作 '+k)
        rows.append((shot,cues[start]['from'],cues[stop]['from']-1 if stop<len(ids) else t['frames']))
        start=stop
    need(start==len(ids),'字幕未全部分镜')
    return rows

def layers(r,sample,render=False):
    from PIL import Image
    for s,a,b in plan(r):
        if not s['blender'] or sample and a>900:continue
        count=(min(b,900) if sample else b)-a+1
        name=s['id'];file='blender/'+name+'.blend'
        files(r,file)
        if render:
            exe=os.getenv('BLENDER_BIN') or shutil.which('blender')
            if not exe:
                choices=sorted(Path(os.environ.get('ProgramFiles','C:/Program Files')).glob('Blender Foundation/*/blender.exe'))
                if not choices and sys.platform=='darwin':choices=list(Path('/Applications').glob('Blender*.app/Contents/MacOS/Blender'))
                need(choices,'请设置 BLENDER_BIN');exe=str(choices[-1])
            subprocess.run([exe,'-b',file,'--python-exit-code','1','-P','blender/render.py','--',name,str(count)],cwd=r,check=True)
        for i in range(1,count+1):
            f=r/f'public/layers/{name}/r{i:04}.png'
            with Image.open(f) as im:
                need(im.mode=='RGBA' and im.size==(720,1280),'透明层错误 '+str(f))
                im.verify()

def check_movie(r,name,n,sound=True):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(r/name)]))
    v=next(x for x in info['streams'] if x['codec_type']=='video')
    need((v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(720,1280,'30/1',n),'画幅帧率或时长不符 '+name)
    if sound:need(any(x['codec_type']=='audio' and abs(float(x['duration'])-n/30)<.1 for x in info['streams']),'音轨异常 '+name)

def verify(r,stage):
    need(stage in ORDER,'未知阶段')
    required={'spec':'workflow/spec.md','research':'research/sources.md','narration':'script/narration.txt','design':'workflow/design.md','qc':'qc/report.md','delivery':'renders/delivery.md'}
    if stage in required:files(r,required[stage])
    if stage=='voice':timing(r)
    if stage=='storyboard':plan(r)
    if stage in ['design','build','sample','render','qc']:
        files(r,'src/Artwork.tsx')
        if read(r/'studio.json').get('avatar'):files(r,'public/brand.jpg')
        if read(r/'studio.json')['sfx']:files(r,'public/sfx.wav')
        if stage=='design':plan(r)
        else:layers(r,stage=='sample')
    if stage=='sample':
        check_movie(r,'renders/sample.mp4',min(900,timing(r)['frames']))
        check_movie(r,'renders/outro.mp4',90,False)
    if stage in ['render','qc','delivery']:
        t=timing(r);check_movie(r,'renders/final.mp4',t['frames']+90)
        if stage!='render':
            files(r,'renders/final.srt')
            for c in t['cues']:files(r,'qc/'+c['id']+'.jpg')

def workflow(r,cmd,stage='',note=''):
    state=r/'workflow/studio.json'
    d=read(state);current=d['stage']
    if cmd=='status':return d
    if cmd=='validate':
        target=stage or current
        if target=='done':
            for step in ORDER:verify(r,step)
        else:verify(r,target)
        return {'ok':True,'stage':target}
    need(current in ORDER and current==stage,'当前阶段 '+current)
    if cmd=='approve':
        need(d['waiting'] and stage in GATES and note.strip(),'需要明确确认依据')
        verify(r,stage);d['waiting']=False
    elif cmd=='submit':
        need(not d['waiting'],'等待用户确认')
        verify(r,stage);d['waiting']=stage in GATES
    else:raise ValueError(cmd)
    if not d['waiting']:d['stage']=(ORDER+['done'])[ORDER.index(stage)+1]
    d['history'].append(dict(stage=stage,action=cmd,evidence=note))
    save(state,d)
    return {'stage':d['stage'],'waiting':d['waiting']}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['init','status','submit','approve','validate','voice','layers','sample','render','inspect'])
    p.add_argument('project',type=Path);p.add_argument('stage',nargs='?',default='')
    p.add_argument('--note',default='');p.add_argument('--voice',default='zh-CN-YunxiNeural')
    p.add_argument('--sample',action='store_true')
    a=p.parse_args();r=a.project.resolve();cmd=a.command
    if cmd=='init':init(r)
    elif cmd in ['status','submit','approve','validate']:print(json.dumps(workflow(r,cmd,a.stage,a.note),ensure_ascii=False))
    else:
        state=workflow(r,'status')
        stage=state['stage']
        allowed={'voice':['voice'],'layers':['sample'] if a.sample else ['build','render'],'sample':['sample'],'render':['render'],'inspect':['qc']}
        need(stage in allowed[cmd] and not state['waiting'],'先完成当前阶段 '+stage)
        if cmd=='voice':
            from voice import build
            asyncio.run(build(r,a.voice));timing(r)
        elif cmd=='layers':layers(r,a.sample,True)
        elif cmd=='inspect':
            from video import inspect_video
            inspect_video(r,timing(r))
        else:
            from video import encode
            layers(r,cmd=='sample')
            encode(r,timing(r),cmd=='sample');verify(r,cmd)
