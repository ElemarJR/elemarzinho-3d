"""Importa o GLB animável com as faixas NLA e abre na posição de repouso."""

from pathlib import Path

import bpy
from mathutils import Vector

pasta = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(pasta / "Elemarzinho-Fight.glb"), bone_heuristic="BLENDER")
s = bpy.context.scene
s.name = "Elemarzinho • Fight Zero"
s.render.fps = 24
s.render.engine = "CYCLES"
s.cycles.samples = 12
s.render.resolution_x = s.render.resolution_y = 800
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Estúdio")
s.world.color = (0.41, 0.38, 0.40)
s.view_settings.view_transform = "Standard"
s.view_settings.exposure = -0.19
for act in bpy.data.actions:
    act.use_fake_user = True
for ob in list(bpy.data.objects) + list(bpy.data.shape_keys):
    ad = ob.animation_data
    if not ad or not ad.nla_tracks:
        continue
    ad.action = None
    for t in ad.nla_tracks:
        t.mute = t.name != "Parado"
        if not t.mute:
            s.frame_end = int(t.strips[0].frame_end)
s.frame_set(1)
print("animacoes", len(bpy.data.actions), s.frame_end)


def mirar(o, p, alvo):
    s.collection.objects.link(o)
    o.location = p
    o.rotation_euler = (Vector(alvo) - o.location).to_track_quat("-Z", "Y").to_euler()


for nome, posicao, energia, tamanho in [
    ("Janela", (-1.9, -2.4, 4.1), 119, 3.0),
    ("Reflexo", (3, -2, 2.3), 67, 3.4),
    ("Contorno", (1.3, 1.6, 3.1), 75, 2.2),
]:
    l = bpy.data.lights.new(nome, "AREA")
    l.energy = energia
    l.size = tamanho
    mirar(bpy.data.objects.new(nome, l), posicao, (0, 0, 1.14))
cam = bpy.data.cameras.new("Frente")
cam.type = "ORTHO"
cam.ortho_scale = 2.12
s.camera = bpy.data.objects.new("Frente", cam)
mirar(s.camera, (0, -4, 0.94), (0, 0, 0.94))
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.color_type = "MATERIAL"
        area.spaces.active.overlay.show_overlays = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(pasta / "Elemarzinho-Fight.blend"), compress=True)
if __name__ == "__main__":
    s.render.filepath = str(Path.cwd() / "conferencia.png")
    bpy.ops.render.render(write_still=True)
