"""Run with the installed interpreter. Never touches a production project."""
import argparse,sys,tempfile,subprocess,shutil,wave,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('workspace',type=Path)
p.add_argument('--render',action='store_true')
args=p.parse_args()
scripts=args.workspace.resolve()/'.agents/skills/explainer-studio/scripts'
sys.path.insert(0,str(scripts))
import studio
from video import encode,inspect_video
with tempfile.TemporaryDirectory(prefix='studio test ') as tmp:
    root=Path(tmp)/'demo'
    studio.init(root)
    (root/'workflow/spec.md').write_text('隔离测试',encoding='utf8')
    assert studio.workflow(root,'submit','spec')['waiting']
    try:studio.workflow(root,'submit','research')
    except ValueError:pass
    else:raise AssertionError('approval bypass')
    studio.save(root/'src/timeline.json',dict(frames=60,cues=[dict(id='C001',chapter='测试',text='欢迎使用',**{'from':1,'to':60})]))
    with wave.open(str(root/'public/voice.wav'),'wb') as w:
        w.setparams((1,2,48000,0,'NONE',''));w.writeframes(bytes(192000))
    shot=dict(id='Demo',first='C001',last='C001',title='科普工作室',blender=False,actions={})
    studio.save(root/'src/plan.json',[shot])
    try:studio.plan(root)
    except ValueError:pass
    else:raise AssertionError('missing action')
    shot['actions']['C001']='显示欢迎标题'
    studio.save(root/'src/plan.json',[shot])
    studio.plan(root)
    if args.render:
        subprocess.run([shutil.which('npm'),'ci','--no-audit','--no-fund','--prefer-offline'],cwd=root,check=True)
        t=studio.timing(root)
        encode(root,t,False)
        studio.verify(root,'render')
        inspect_video(root,t)
        studio.files(root,'qc/C001.jpg','qc/outro.jpg','renders/final.srt')
        print('PASS 150 frames + audio stream + SRT + stills')
    print('PASS approval gate and cue validation')
