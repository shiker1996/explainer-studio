import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'blender'))
import studio
name,count=sys.argv[sys.argv.index('--')+1:]
shot=next(x for x in json.loads((root/'src/plan.json').read_text(encoding='utf-8-sig')) if x['id']==name)
scene=bpy.context.scene
if shot.get('look','studio')=='studio':
    studio.setup(scene,shot.get('samples',6))
r=scene.render
r.resolution_x,r.resolution_y,r.resolution_percentage=720,1280,100
r.fps,r.fps_base=30,1
r.film_transparent=True
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGBA'
r.use_file_extension=True
scene.frame_start,scene.frame_end,scene.frame_step=1,int(count),1
r.filepath=str(root/'public'/'layers'/name/'r')
bpy.ops.render.render(animation=True)
