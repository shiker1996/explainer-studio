"""Validation for projects created with the mixed-media workflow."""
import json,subprocess
from pathlib import Path

def check(ok,msg):
    if not ok:raise ValueError(msg)

def text(row,*fields):
    for k in fields:check(isinstance(row.get(k),str) and row[k].strip(),'缺少 '+k)

def validate(r,stage,rows):
    shots={s['id']:s for s,a,b in rows}
    forms=set()
    for s,a,b in rows:
        text(s,'camera','asset','result','transition')
        kinds=s.get('media')
        check(isinstance(kinds,list) and kinds and set(kinds)<={'3d','source','graphic'},'请标记 media '+s['id'])
        check(('3d' in kinds)==s['blender'],'三维标记冲突 '+s['id'])
        forms.update(kinds)
    if stage=='storyboard':return
    if '3d' in forms:
        covered=set()
        for path in (r/'workflow/catalog').glob('*.json'):
            record=json.loads(path.read_text(encoding='utf-8-sig'))
            check(record.get('terms') and 'local' in record and 'errors' in record,'无效检索 '+path.name)
            covered.add(path.stem)
        for obj in json.loads((r/'workflow/assets.json').read_text(encoding='utf-8-sig'))['items']:
            check(obj.get('catalog') in covered,'未关联检索文件 '+obj['name'])
    if stage=='assets':return
    needed={k for k,v in shots.items() if 'source' in v['media']}
    if needed:
        used=set()
        for item in json.loads((r/'workflow/sources.json').read_text(encoding='utf-8-sig')):
            text(item,'source','publisher','date','rights','file','usage')
            path=(r/item['file']).resolve()
            check(r.resolve() in path.parents and path.is_file() and path.stat().st_size,'缺少资料 '+item['file'])
            check(item['shots'] and set(item['shots'])<=needed,'资料镜头不在分镜中')
            used.update(item['shots'])
        check(needed==used,'资料未覆盖 '+str(needed-used))
    if stage=='sample':
        clips=json.loads((r/'qc/sample-clips.json').read_text(encoding='utf-8-sig'))
        seen=set()
        positions=set()
        for clip in clips:
            idx=clip['shot']
            check(idx in shots and clip.get('media') and set(clip['media'])<=set(shots[idx]['media']),'样片镜头无效 '+idx)
            seen.update(clip['media'])
            _,a,b=next(row for row in rows if row[0]['id']==idx)
            check(a<=clip['from']<=clip['to']<=b,'样片范围越界 '+idx)
            positions.add((clip['from']-1)*3//rows[-1][2])
        check(positions=={0,1,2} and seen==forms,'混剪需覆盖前中后三段和全部视觉形式')
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(r/'renders/quarters.mp4')]))
        check({'video','audio'}<={s['codec_type'] for s in info['streams']},'跨段预览缺画面或音轨')
    if stage=='qc':
        import csv
        with (r/'qc/final-motion.csv').open(encoding='utf-8-sig') as f:
            points={x['second'] for x in csv.DictReader(f) if x['review']=='1'}
        if points:
            reviewed=json.loads((r/'qc/holds.json').read_text(encoding='utf-8-sig'))
            check(all(isinstance(reviewed.get(k),str) and reviewed[k].strip() for k in points),'请逐项说明低变化秒点 '+str(sorted(points)))
