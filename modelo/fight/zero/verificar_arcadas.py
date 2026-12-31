"""Confere a visibilidade dos dentes em cinco ângulos da cabeça no Blender."""

import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Vector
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
        vertices = pontos("Rosto")
        rosto = BVHTree.FromPolygons(vertices, [face.vertices[:] for face in malha.polygons])
        # Obstrução virtual entre as duas bordas da boca. Em ângulos oblíquos,
        # um raio livre pode passar pelos lábios e só atingir a outra bochecha.
        abertura = BVHTree.FromPolygons(
            vertices,
            [
                (
                    64 * COLUNAS + j,
                    64 * COLUNAS + (j + 1) % COLUNAS,
                    67 * COLUNAS + (j + 1) % COLUNAS,
                    67 * COLUNAS + j,
                )
                for j in (i % COLUNAS for i in range(-32, 32))
            ],
        )
        for nome in ("Dentes-1", "Dentes1"):
            dentes = pontos(nome)
            for angulo in (0, -45, 45, -75, 75):
                direcao = Vector((sin(radians(angulo)), cos(radians(angulo)), 0))
                visiveis = 0
                for indice, v in enumerate(dentes):
                    _, _, poligono, distancia = rosto.ray_cast(v - 190 * direcao, direcao)
                    if poligono is None or distancia > 190:
                        visiveis += 1
                        assert abertura.ray_cast(v - 190 * direcao, direcao)[0] is not None, (
                            quadro,
                            nome,
                            angulo,
                            indice,
                            "fora da abertura",
                        )
                        if angulo == 0:
                            assert poligono is not None and poligono // COLUNAS in PAREDES_DA_BOCA, (
                                quadro,
                                nome,
                                angulo,
                                indice,
                                "fora da boca",
                            )
                if not angulo or quadro in (181, 703):
                    assert (visiveis > 0) == (quadro in (199, 315, 589)), (quadro, nome, angulo, visiveis)
        print(f"Quadro {quadro} verificado em cinco ângulos.")


if __name__ == "__main__":
    conferir(
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("Elemarzinho-Zero.blend")
    )
