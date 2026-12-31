"""Confere as superfícies dos dois aros e da ponte contra a malha animada do rosto."""

import sys
from pathlib import Path

import bpy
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
        print(f"Quadro {quadro} sem interseção dos dois aros e da ponte com o rosto.")


if __name__ == "__main__":
    verificar(
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("Elemarzinho-Zero.blend")
    )
