"""Visibilidade da luz ao redor da cabeça, em cada pose do GLB."""

import json
import struct

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def pigmento(camadas, camada, tamanho):
    cores = np.empty(tamanho * 4, dtype="f")
    camadas[camada].data.foreach_get("color", cores)
    return np.rint(255 * cores.reshape(-1, 4)[:, :3].clip(0, 1)).astype("u1")


def bake(cena, gltf, data, quadros):
    # A geometria da cabeça é independente dos objetos ocultáveis no visor.
    assert tuple(quadros) == (199, 315, 181, 589, 703)
    objetos = [o for o in cena.objects if o.type == "MESH" and o.get("osso") == "Cabeca"]
    malhas = {m["name"]: m for m in gltf["meshes"]}
    alvos = {}
    partes_ao = {}
    for o in objetos:
        if o.data.materials[0].name not in ("Pele", "Pelos", "Osso", "Esclera", "Castanho", "Armação"):
            continue
        at = malhas[o.name]["primitives"][0]["attributes"]
        acc = gltf["accessors"][at["POSITION"]]
        view = gltf["bufferViews"][acc["bufferView"]]
        off = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        pos = np.frombuffer(data, "<f4", count=acc["count"] * 3, offset=off).copy().reshape(-1, 3)
        base = np.array([v.co[:] for v in o.data.vertices])[:, [0, 2, 1]] * [1, 1, -1]
        # O exportador precisa manter a ordem dos vértices.
        assert pos.shape == base.shape and np.allclose(pos, base, atol=1e-6), o.name
        alvos[o.name] = at
    # Amostragem determinística da esfera, ponderada pelo cosseno da incidência.
    count = 36
    i = np.arange(count) + 0.5
    t = 2.399963229728653 * i
    z = 1 - 2 * i / count
    r = np.sqrt(1 - z * z)
    direcoes = np.stack((np.cos(t) * r, np.sin(t) * r, z), axis=1)
    for f, q in enumerate(quadros, 1):
        cena.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        vertices = []
        poligonos = []
        partes = {}
        for o in objetos:
            obj = o.evaluated_get(deps)
            me = obj.data
            n = len(vertices)
            vertices.extend([v.co.copy() for v in me.vertices])
            poligonos.extend(tuple(n + x for x in face.vertices) for face in me.polygons)
            if o.name not in alvos:
                continue
            partes[o.name] = (
                n,
                len(me.vertices),
                np.array([v.normal[:] for v in me.vertices]),
                np.array([e.vertices[:] for e in me.edges]),
            )
        bvh = BVHTree.FromPolygons(vertices, poligonos)
        for nome, (inicio, tam, normais, arestas) in partes.items():
            origens = np.array(vertices[inicio : inicio + tam]) + normais * 0.0018
            pontos = [Vector(v) for v in origens]
            peso = np.zeros(tam)
            livre = np.zeros(tam)
            for d in direcoes:
                raio = Vector(d)
                incidencia = normais @ d
                inds = np.flatnonzero(incidencia > 0.015)
                peso[inds] += incidencia[inds]
                dist = np.fromiter(
                    (bvh.ray_cast(pontos[j], raio, 0.178)[3] or 0.178 for j in inds), float
                )
                livre[inds] += incidencia[inds] * np.minimum(1, (dist / 0.178) ** 1.47)
            ao = np.divide(livre, peso, out=np.ones(tam), where=peso > 0)
            # Filtrar em vizinhos da própria superfície, sem atravessar bordas.
            a, b = arestas.T
            grau = np.bincount(a, minlength=tam) + np.bincount(b, minlength=tam)
            for _ in range(4):
                soma = np.bincount(a, ao[b], minlength=tam) + np.bincount(b, ao[a], minlength=tam)
                ao = (soma + 2 * ao) / (grau + 2)
            # O glTF exige que cada elemento de atributo inicie em múltiplo de quatro.
            if f == 1:
                partes_ao[nome] = np.zeros((tam, len(quadros)), dtype="u1")
            partes_ao[nome][:, f - 1] = np.rint(ao.clip(0, 1) * 255).astype("u1")
        print("Visibilidade", q, flush=True)
    for nome, atributos in alvos.items():
        valores = partes_ao[nome]
        camadas = cena.objects[nome].data.color_attributes

        blocos = {"_LUZ0": valores[:, :4], "_LUZ1": np.zeros((len(valores), 4), dtype="u1")}
        blocos["_LUZ1"][:, 0] = valores[:, 4]
        if "Sorriso" in camadas:
            # Nas arcadas o segundo bloco guarda a cor de 199 nos três
            # canais disponíveis após a visibilidade do quadro 703.
            blocos["_LUZ1"][:, 1:] = pigmento(camadas, "Sorriso", len(valores))
        elif "Susto" in camadas:
            blocos["_LUZ1"][:, 1:] = pigmento(camadas, "Susto", len(valores))
        if "Mergulho" in camadas:
            blocos["_TOM589"] = np.full((len(valores), 4), 255, dtype="u1")
            blocos["_TOM589"][:, :3] = pigmento(camadas, "Mergulho", len(valores))
        for camada, atributo in (("Fecho", "_TOM703"), ("Impacto", "_TOM315")):
            if camada in camadas:
                bloco = np.full((len(valores), 4), 255, dtype="u1")
                bloco[:, :3] = pigmento(camadas, camada, len(valores))
                blocos[atributo] = bloco
        for atributo, bloco in blocos.items():
            gltf["bufferViews"].append(
                {"buffer": 0, "byteLength": bloco.nbytes, "byteOffset": len(data), "target": 34962}
            )
            data.extend(bloco.tobytes())
            atributos[atributo] = len(gltf["accessors"])
            gltf["accessors"].append(
                {
                    "bufferView": len(gltf["bufferViews"]) - 1,
                    "count": len(valores),
                    "normalized": True,
                    "componentType": 5121,
                    "type": "VEC4",
                }
            )


def processar(arquivo, quadros):
    raw = arquivo.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20 : 20 + size])
    data = bytearray(raw[28 + size :])
    bake(bpy.context.scene, gltf, data, quadros)
    from iluminacao import incorporar

    incorporar(bpy.context.scene, gltf, data, quadros)
    gltf["buffers"][0]["byteLength"] = len(data)
    meta = json.dumps(gltf, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    arquivo.write_bytes(
        struct.pack("<4s4I", b"glTF", 2, len(meta) + len(data) + 28, len(meta), 0x4E4F534A)
        + meta
        + struct.pack("<II", len(data), 0x004E4942)
        + data
    )
