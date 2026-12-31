"""Confere a visibilidade dos dentes na projeção frontal da cabeça no Blender."""

import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

# As linhas 64 a 67 do gerador unem os lábios pelo interior da boca.
COLUNAS = 256
PAREDES_DA_BOCA = range(64, 67)
QUADROS = (199, 315, 181, 589, 703)


def conferir(arquivo):
    bpy.ops.wm.open_mainfile(filepath=str(arquivo.resolve()))
    cena = bpy.context.scene
    rig = next(obj for obj in cena.objects if obj.type == "ARMATURE")
    for frame, quadro in enumerate(QUADROS, 1):
        cena.frame_set(frame)
        inversa = (rig.matrix_world @ rig.pose.bones["Cabeca"].matrix).inverted()
        deps = bpy.context.evaluated_depsgraph_get()

        def pontos(nome, deps=deps, inversa=inversa):
            obj = cena.objects[nome].evaluated_get(deps)
            local = inversa @ obj.matrix_world
            return [(local @ v.co) * 250 for v in obj.data.vertices]

        malha = cena.objects["Rosto"].data
        assert len(malha.vertices) == 188 * COLUNAS
        rosto = BVHTree.FromPolygons(pontos("Rosto"), [face.vertices[:] for face in malha.polygons])
        for nome in ("Dentes-1", "Dentes1"):
            visiveis = 0
            for indice, v in enumerate(pontos(nome)):
                hit, _, poligono, _ = rosto.ray_cast((v.x, -160, v.z), (0, 1, 0))
                assert hit is not None, (quadro, nome, indice)
                if hit.y > v.y:
                    visiveis += 1
                    assert poligono // COLUNAS in PAREDES_DA_BOCA, (quadro, nome, indice, "fora da boca")
            assert (visiveis > 0) == (quadro in (199, 315, 589)), (quadro, nome, visiveis)
        print(f"Quadro {quadro} verificado na vista frontal.")


if __name__ == "__main__":
    conferir(
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("Elemarzinho-Zero.blend")
    )
