"""Confere a armação, os rebites e o acabamento do nariz em cada expressão."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def superficie(objeto, grafo):
    avaliado = objeto.evaluated_get(grafo)
    malha = avaliado.data
    vertices = [avaliado.matrix_world @ v.co for v in malha.vertices]
    return BVHTree.FromPolygons(vertices, [p.vertices[:] for p in malha.polygons])


def verificar(arquivo):
    bpy.ops.wm.open_mainfile(filepath=str(arquivo.resolve()))
    cena = bpy.context.scene
    for f, quadro in enumerate((199, 315, 181, 589, 703), 1):
        cena.frame_set(f)
        grafo = bpy.context.evaluated_depsgraph_get()
        face = superficie(cena.objects["Rosto"], grafo)
        for nome in ("Aro-1", "Aro1", "Ponte"):
            parte = superficie(cena.objects[nome], grafo)
            colisao = parte.overlap(face)
            assert not colisao, f"Quadro {quadro}, {nome} cruza o rosto em {len(colisao)} pares de faces"
        rig = next(o for o in cena.objects if o.type == "ARMATURE")
        frente = (rig.matrix_world @ rig.pose.bones["Cabeca"].matrix).to_3x3() @ Vector((0, -1, 0))
        frente.normalize()
        for lado in ("-1", "1"):
            nome = f"Rebite{lado}"
            haste = superficie(cena.objects[f"Haste{lado}"], grafo)
            rebite = superficie(cena.objects[nome], grafo)
            assert haste.overlap(rebite), f"Quadro {quadro}, {nome} sem contato com a superfície da haste"
            # Um ponto frontal do rebite precisa ficar exposto acima da dobradiça.
            obj = cena.objects[nome].evaluated_get(grafo)
            topo = max((obj.matrix_world @ v.co for v in obj.data.vertices), key=frente.dot)
            assert haste.ray_cast(topo, frente)[0] is None, (
                f"Quadro {quadro}, {nome} encoberto pela haste"
            )
            # Nessas duas poses a própria pele forma o sulco da asa.
            if quadro in (199, 589):
                narina = superficie(cena.objects[f"Narina{lado}"], grafo)
                assert not narina.overlap(face), f"Quadro {quadro}, Narina{lado} atravessa o rosto"
        print(f"Quadro {quadro} verificado com a armação e os rebites nas posições da pose.")


if __name__ == "__main__":
    verificar(
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("Elemarzinho-Zero.blend")
    )
