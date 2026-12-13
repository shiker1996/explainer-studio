from pathlib import Path
import argparse,json,os,shutil,subprocess,sys,venv
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description='Install Explainer Studio for a Codex workspace')
parser.add_argument('workspace',type=Path,help='Destination workspace')
parser.add_argument('--mcp',action='store_true',help='Install the optional MCP SDK and print the configuration')
parser.add_argument('--check',action='store_true',help='Check dependencies without installing')
args=parser.parse_args()
ws=args.workspace.expanduser().resolve()
target=ws/'.agents/skills/explainer-studio'
runtime=ws/'.explainer-studio'
py=runtime/('venv/Scripts/python.exe' if os.name=='nt' else 'venv/bin/python')
def run(*cmd):
    subprocess.run([str(c) for c in cmd],check=True)
def check():
    missing=[]
    for tool in ['node','npm','ffmpeg','ffprobe']:
        exe=shutil.which(tool)
        print(tool,exe or 'MISSING')
        if not exe:missing.append(tool)
    if shutil.which('node'):
        major=int(subprocess.check_output(['node','-p','process.versions.node.split(".")[0]']))
        if major<20:missing.append('Node.js >=20')
    print('Blender (optional)',os.environ.get('BLENDER_BIN') or shutil.which('blender') or next(Path('C:/Program Files/Blender Foundation').glob('*/blender.exe'), 'set BLENDER_BIN'))
    if not (target/'SKILL.md').exists() or not py.exists():missing.append('workspace installation')
    if missing:raise SystemExit('Missing: '+', '.join(missing))
    run(py,'-B','-c','import edge_tts,numpy,PIL'+(',mcp' if args.mcp else ''))
    run(py,'-B',target/'scripts/studio.py','--help')
if sys.version_info<(3,11):raise SystemExit('Python 3.11+ required')
if not args.check:
    if target.exists():raise SystemExit(f'Already present, no changes made: {target}')
    if runtime.exists() and not (runtime/'managed-v1').is_file():raise SystemExit(f'Reserved path in use: {runtime}')
    runtime.mkdir(parents=True,exist_ok=True)
    (runtime/'managed-v1').touch()
    (runtime/'.gitignore').write_text('*\n')
    if not py.exists():venv.create(runtime/'venv',with_pip=True)
    source=ROOT/'skills/explainer-studio'
    run(py,'-m','pip','install','--disable-pip-version-check','-q','-r',source/'scripts/requirements.txt',*(['mcp>=1,<2'] if args.mcp else []))
    shutil.copytree(source,target,ignore=shutil.ignore_patterns('__pycache__','*.pyc','node_modules'))
    print('Installed:',target)
check()
if args.mcp:
    print('\n[mcp_servers.explainer_studio]')
    print('command = '+json.dumps(str(py)))
    print('args = '+json.dumps(['-B','-X','utf8',str(target/'scripts/server.py')]))
