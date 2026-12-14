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
    save(r/'workflow/studio.json',dict(stage='spec',waiting=False,history=[],asset_selection=True,hybrid=True))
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
    if read(r/'workflow/studio.json').get('spatial'):
        ratio=sum(b-a+1 for h,a,b in rows if h['blender'])/t['frames']
        if ratio<.7:files(r,'workflow/visual-exception.md')
        for q in {c['chapter'][:2] for c in cues if c['chapter'].startswith('Q')}:
            need(any(h['blender'] and h.get('camera') and h.get('result') and cues[ids.index(h['first'])]['chapter'].startswith(q) for h,a,b in rows),'缺季度三维设计 '+q)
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

def inventory(r):
    return {s['id']:s.get('asset') or s['title'] for s,_,_ in plan(r) if s['blender']}

def check_assets(r):
    from PIL import Image
    required=inventory(r)
    data=read(r/'workflow/assets.json')
    need(data.get('shots')==required,'分镜资产已改变，请同步 assets.json 的 shots 和 items')
    covered=set()
    for item in data['items']:
        ids=item['shots']
        need(isinstance(ids,list) and ids and set(ids)<=required.keys(),'资产镜头编号错误')
        covered.update(ids)
        for field in ('name','search','reason','changes'):
            need(isinstance(item.get(field),str) and item[field].strip(),'请填写 '+field)
        candidates=item['candidates']
        need(item['choice'] in candidates,'请选择候选或填写自行建模方案')
        for name,c in candidates.items():
            for field in ('source','author','license','commercial','mesh','rig','textures','animation','review'):
                need(isinstance(c.get(field),str) and c[field].strip(),name+' 缺少 '+field)
            if name!=item['choice'] and not c.get('preview'):continue
            need(c.get('rights_ok') is True,name+' 未核实使用许可')
            if c.get('kind')=='custom':continue
            need(c.get('kind') in ('library','external','provided'),'请标明候选来源类别')
            need(c.get('preview'),name+' 缺少 Blender 试渲图')
            path=(r/c['preview']).resolve()
            need(r.resolve() in path.parents,'试渲图须保存在工程中')
            with Image.open(path) as im:im.verify()
    need(covered==set(required),'缺少三维镜头选型 '+str(set(required)-covered))

def verify(r,stage):
    if stage in ('storyboard','assets','design','sample','build','render','qc','delivery') and read(r/'workflow/studio.json').get('hybrid'):
        from hybrid import validate
        rows=plan(r)
        if stage=='sample':files(r,'renders/quarters.mp4','qc/sample-review.md','qc/sample-clips.json')
        if stage=='qc':files(r,'qc/final-motion.csv')
        if stage!='storyboard' and any(h['blender'] for h,a,b in rows):
            files(r,'workflow/assets.json')
            if stage!='assets':check_assets(r)
        if stage not in ('storyboard','assets') and any('source' in h.get('media',[]) for h,a,b in rows):
            files(r,'workflow/sources.json')
        validate(r,stage,rows)
    if stage=='assets':return check_assets(r)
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
        if read(r/'workflow/studio.json').get('spatial'):files(r,'renders/quarters.mp4','qc/sample-review.md')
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
    order=ORDER.copy()
    if d.get('asset_selection') and (current=='assets' or any(h['stage']=='assets' for h in d['history']) or (current=='storyboard' and cmd=='submit' and inventory(r))):
        order.insert(order.index('design'),'assets')
    if cmd=='validate':
        target=stage or current
        if target=='done':
            for step in order:verify(r,step)
        else:verify(r,target)
        return {'ok':True,'stage':target}
    need(current in order and current==stage,'当前阶段 '+current)
    if cmd=='approve':
        need(d['waiting'] and stage in GATES and note.strip(),'需要明确确认依据')
        verify(r,stage);d['waiting']=False
    elif cmd=='submit':
        need(not d['waiting'],'等待用户确认')
        verify(r,stage);d['waiting']=stage in GATES
    else:raise ValueError(cmd)
    if not d['waiting']:
        d['stage']=(order+['done'])[order.index(stage)+1]
        if d['stage']=='assets' and not (r/'workflow/assets.json').exists():
            shots=inventory(r)
            save(r/'workflow/assets.json',dict(shots=shots,items=[dict(name=v,shots=[k],catalog='',search='',choice='',reason='',changes='',candidates={}) for k,v in shots.items()]))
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
