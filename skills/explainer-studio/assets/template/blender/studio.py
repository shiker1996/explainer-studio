"""Studio look for new A2E projects. Authored camera, lights and materials take priority."""
import bpy
from mathutils import Vector

def setup(scene, samples=6):
    scene.render.engine='CYCLES'
    scene.render.use_persistent_data=True
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.cycles.samples=samples
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.cycles.device='CPU'
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA','METAL','HIP','ONEAPI'):
        try:
            prefs.compute_device_type=backend
            prefs.get_devices()
        except (TypeError, RuntimeError, ValueError):
            continue
        if not any(d.type==backend for d in prefs.devices):
            continue
        for d in prefs.devices:
            d.use=d.type==backend
        scene.cycles.device='GPU'
        if backend=='OPTIX':
            scene.cycles.denoiser='OPTIX'
        break
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    if any(o.type=='LIGHT' for o in scene.objects):
        return
    scene.world=bpy.data.worlds.new('Studio ambience')
    scene.world.color=(.18,.27,.43)
    # Camera looks down local -Z. Rotate the rig with the camera.
    basis=scene.camera.matrix_world.to_quaternion() if scene.camera else None
    for label,xyz,rgb,power,width,height in [
        ('Key',(-4,5,6),(1,.92,.8),790,4,6),
        ('Fill',(4,-2,4),(.52,.74,1),440,2,5),
        ('Rim',(0,4,-4),(.26,1,.86),1200,7,2),
        ('Edge',(-5,-3,1),(1,.34,.14),250,1,3)]:
        light=bpy.data.lights.new(label,'AREA')
        light.color=rgb
        light.energy=power
        light.shape='RECTANGLE'
        light.size=width
        light.size_y=height
        obj=bpy.data.objects.new(label,light)
        scene.collection.objects.link(obj)
        obj.location=basis @ Vector(xyz) if basis else Vector(xyz)
        obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()

def instance(scene,name):
    from pathlib import Path
    library=Path(__file__).resolve().parent/'assets'/'Toolbox.blend'
    with bpy.data.libraries.load(str(library),link=False) as (source,target):
        if name not in source.collections:
            raise ValueError(name)
        target.collections=[name]
    obj=bpy.data.objects.new(name,None)
    obj.instance_type='COLLECTION'
    obj.instance_collection=target.collections[0]
    scene.collection.objects.link(obj)
    return obj
