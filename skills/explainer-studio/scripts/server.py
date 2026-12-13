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

if __name__=='__main__':server.run()
