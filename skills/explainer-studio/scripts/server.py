from pathlib import Path
from typing import Literal
from mcp.server.fastmcp import FastMCP
from studio import workflow

server=FastMCP('explainer-studio')
import os
outputs=Path(os.environ.get('STUDIO_OUTPUTS') or Path(__file__).resolve().parents[4]/'outputs')

@server.tool()
def studio_workflow(project:str,action:Literal['status','submit','approve','validate']='status',stage:str='',note:str='')->dict:
    """Manage an initialized explainer-studio project under outputs. Approve only with explicit user evidence in note."""
    root=(outputs/project).resolve()
    if root.parent!=outputs.resolve():raise ValueError('只允许 outputs 下的独立项目')
    return workflow(root,action,stage,note)

@server.tool()
def studio_catalog(project:str,key:str,terms:list[str],online:bool=False)->dict:
    """Search local Blender libraries and optionally public Blendkit models. Save a new catalog record."""
    import re,json
    from catalog import search
    root=(outputs/project).resolve()
    if root.parent!=outputs.resolve() or not (root/'workflow/studio.json').is_file():
        raise ValueError('需要已初始化项目')
    if not re.fullmatch('[a-zA-Z0-9_-]{1,64}',key):raise ValueError('检索编号无效')
    path=(root/'workflow/catalog'/(key+'.json')).resolve()
    if root not in path.parents:raise ValueError('输出位置越界')
    if path.exists():raise ValueError('编号已存在，请使用新编号')
    result=search(terms,online)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    return dict(record=key,plugins=result['plugins'],packs=result['packs'],errors=result['errors'],
                local=result['local'][:20],online=result['online'][:20],local_count=len(result['local']))

if __name__=='__main__':server.run()
