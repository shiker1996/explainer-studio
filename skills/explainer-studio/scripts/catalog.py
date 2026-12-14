"""Read local asset metadata in Blender, optionally search the public Blendkit catalog."""
import json,os,sys,subprocess,tempfile,shutil,argparse
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen

def probe():
    import bpy
    prefs=bpy.context.preferences
    data={'plugins':[], 'roots':{}, 'packs':[], 'engon':[], 'errors':[]}
    data['roots']['Toolbox']=str(Path(__file__).resolve().parents[1]/'assets/template/blender/assets')
    for lib in prefs.filepaths.asset_libraries:
        data['roots']['Blender/'+lib.name]=bpy.path.abspath(lib.path)
    for addon in prefs.addons:
        name=addon.module
        key=name.split('.')[-1]
        if key not in ('blenderkit','blendkit','engon','botaniq'):continue
        data['plugins'].append(name)
        try:
            if key in ('blenderkit','blendkit'):
                folder=addon.preferences.global_dir
                if folder:data['roots']['Blendkit']=bpy.path.abspath(folder)
            if key=='engon':
                reg=sys.modules[name+'.asset_registry'].instance
                data['packs']=list(reg.get_registered_packs_full_names())
                for i,path in enumerate(reg.get_packs_paths()):
                    data['roots']['engon/'+str(i)]=str(path)
                provider=reg.master_asset_provider
                if data['packs']:
                    for asset in provider.list_assets(provider.get_root_category_id(),recursive=True):
                        data['engon'].append([str(asset.title),str(asset.id_)])
        except Exception as e:data['errors'].append(key+': '+str(e))
    for label,folder in list(data['roots'].items()):
        if not folder or Path(folder).is_file():continue
        if not Path(folder).is_dir():data['errors'].append('目录不可用 '+folder)
    data['native']=[]
    for label,path in data['roots'].items():
        if not (label.startswith('Blender/') or label=='Toolbox') or not path or not Path(path).is_dir():continue
        for file in Path(path).rglob('*.blend'):
            try:
                with bpy.data.libraries.load(str(file),assets_only=True) as (src,dst):
                    for kind in ('collections','objects','materials','worlds','node_groups'):
                        for n in getattr(src,kind,[]):data['native'].append([n,kind,str(file)])
            except Exception as e:data['errors'].append(str(file)+': '+str(e))
    Path(sys.argv[-1]).write_text(json.dumps(data),encoding='utf8')

def search(terms,online=False):
    terms=[t.strip().casefold() for t in terms if t.strip()]
    if not terms:raise ValueError('至少一个物件关键词')
    available=sorted(Path(os.getenv('ProgramFiles','C:/Program Files')).glob('Blender Foundation/*/blender.exe'))
    exe=os.getenv('BLENDER_BIN') or shutil.which('blender') or (str(available[-1]) if available else None)
    if not exe:raise RuntimeError('请设置 BLENDER_BIN')
    with tempfile.TemporaryDirectory() as temp:
        file=Path(temp)/'index.json'
        job=subprocess.run([exe,'-b','--disable-autoexec','--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',str(file)],capture_output=True,timeout=240)
        if job.returncode or not file.exists():raise RuntimeError('Blender 目录读取失败，请核对插件及 Blender 版本')
        data=json.loads(file.read_text(encoding='utf8'))
    data['roots']['workspace']=str(Path(__file__).resolve().parents[4]/'asset-library')

    hits={}
    def add(source,title,path,kind):
        if any(t in (title+' '+path).casefold() for t in terms):
            hits[(source,title,path)]={'source':source,'title':title,'path':path,'kind':kind}
    for title,kind,path in data.pop('native'):add('Blender',title,path,kind)
    for title,aid in data.pop('engon'):add('engon',title,aid,'asset id')
    for label,folder in data['roots'].items():
        if not folder or not Path(folder).is_dir():continue
        for p in Path(folder).rglob('*'):
            if p.suffix.lower() in {'.blend','.glb','.gltf','.fbx','.obj','.hdr','.exr','.usd','.usdz','.abc'} and p.is_file():
                add(label,p.stem,str(p),'file')
    data.update(terms=terms,local=list(hits.values()),online=[],requested=online)
    if online:
        for term in terms:
            try:
                url='https://www.blendkit.com/api/v1/search/?'+urlencode({'query':term+' asset_type:model','dict_parameters':1,'page_size':10})
                with urlopen(Request(url,headers={'User-Agent':'ExplainerStudio/1.0','Accept':'application/json'}),timeout=15) as response:
                    results=json.load(response)['results']
                for item in results[:10]:
                    data['online'].append({k:item.get(k) for k in ('displayName','name','assetBaseId','id','license','isFree','canDownload','thumbnailSmallUrl')})
            except Exception as e:data['errors'].append('Blendkit '+term+': '+str(e))
    return data

if __name__=='__main__':
    if 'bpy' in sys.modules and '--' in sys.argv:probe()
    else:
        ap=argparse.ArgumentParser()
        ap.add_argument('terms',nargs='+')
        ap.add_argument('--online',action='store_true')
        ap.add_argument('--out',type=Path)
        args=ap.parse_args()
        result=search(args.terms,args.online)
        report=json.dumps(result,ensure_ascii=False,indent=2)
        if args.out:
            args.out.parent.mkdir(exist_ok=True,parents=True)
            with args.out.open('x',encoding='utf8') as f:f.write(report)
            print(len(result['local']),len(result['online']),result['errors'])
        else:print(report)
