"""Transfere a luz difusa de cada pose para os vértices do GLB."""

import bpy
import numpy as np
from mathutils.kdtree import KDTree


def calcular(objetos):
    bpy.ops.object.select_all(action="DESELECT")
    campos = {}
    try:
        for o in objetos:
            o.select_set(True)
            cores = o.data.color_attributes
            anterior = cores.active_color_index
            novo = cores.new(name="Irradiancia", type="FLOAT_COLOR", domain="POINT")
            campos[o.name] = (cores, anterior, novo)
            cores.active_color_index = cores.find(novo.name)
        bpy.context.view_layer.objects.active = bpy.context.scene.objects["Rosto"]
        status = bpy.ops.object.bake(
            type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS", use_clear=True
        )
        if "FINISHED" not in status:
            raise RuntimeError("Falha ao calcular a luz difusa no Cycles")
        valores = {}
        for nome, (_, _, campo) in campos.items():
            v = np.empty(len(campo.data) * 4, dtype="f")
            campo.data.foreach_get("color", v)
            valores[nome] = v.reshape(-1, 4)[:, :3].copy()
        return valores
    finally:
        for cores, anterior, novo in campos.values():
            cores.remove(novo)
            if anterior >= 0 and len(cores):
                cores.active_color_index = anterior


def sem_margens(cena):
    sobrepostas = [
        o for o in cena.objects if o.name.startswith(("Sobrancelha", "Pálpebra")) and not o.hide_render
    ]
    try:
        for o in sobrepostas:
            o.hide_render = True
        return calcular([cena.objects["Rosto"]])["Rosto"]
    finally:
        for o in sobrepostas:
            o.hide_render = False


def rampa(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def pos(o):
    v = np.empty(len(o.data.vertices) * 3, "f")
    o.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def costura(cena, vals, aberto):
    """Dissolve a sombra das superfícies sobrepostas na junção com a pele."""
    deps = bpy.context.evaluated_depsgraph_get()
    face = cena.objects["Rosto"].evaluated_get(deps)
    xyz = pos(face)
    # A sombra projetada da armação permanece nos dois cálculos.
    x, y, z = xyz.T * 250
    zona = rampa(43, 34, np.abs(z - 9)) * rampa(0, -24, y) * rampa(2, 10, abs(x)) * rampa(55, 44, abs(x))
    troca = zona * rampa(0.04, 0.23, aberto[:, 0] - vals["Rosto"][:, 0])
    vals["Rosto"] += (aberto - vals["Rosto"]) * troca[:, None]
    dados = suavizar(face.data, aberto)
    arv = KDTree(len(xyz))
    for i, co in enumerate(xyz):
        arv.insert(co, i)
    arv.balance()
    for nome, v in vals.items():
        if not nome.startswith(("Pálpebra", "Sobrancelha")):
            continue
        coords = pos(cena.objects[nome].evaluated_get(deps))
        viz = [arv.find_n(co, 5) for co in coords]
        inds = np.array([[a[1] for a in linha] for linha in viz])
        dist = np.array([[a[2] for a in linha] for linha in viz])
        pesos = 1 / (dist**2 + 1e-7)
        pesos /= pesos.sum(axis=1)[:, None]
        alvo = np.sum(dados[inds] * pesos[..., None], axis=1)
        if nome.startswith("Sobrancelha"):
            peso = 0.95
        else:
            i, j = np.divmod(np.arange(len(v)), 91)
            peso = rampa(9, 17, i)
            peso = np.maximum(peso, rampa(17, 30, abs(j - 45)))
            peso = peso[:, None]
        v += (alvo - v) * peso


def suavizar(malha, valores):
    a, b = np.array([e.vertices[:] for e in malha.edges]).T
    n = len(valores)
    peso = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    v = np.maximum(0, valores)
    for it in range(4):
        u = np.stack(
            [np.bincount(a, c[b], minlength=n) + np.bincount(b, c[a], minlength=n) for c in v.T], axis=1
        )
        v = (u + v * 2) / (peso + 2)[:, None]
    return v


def anexo(gl, data, m, v, nome):
    g = m["primitives"][0]["attributes"]
    assert len(v) == gl["accessors"][g["POSITION"]]["count"]
    bloco = np.full((len(v), 4), 255, dtype="u1")
    bloco[:, :3] = np.rint(np.sqrt(np.clip(v / 4, 0, 1)) * 255)
    gl["bufferViews"].append(
        {"buffer": 0, "byteLength": bloco.nbytes, "byteOffset": len(data), "target": 34962}
    )
    data.extend(bloco.tobytes())
    g[nome] = len(gl["accessors"])
    gl["accessors"].append(
        {
            "bufferView": len(gl["bufferViews"]) - 1,
            "count": len(v),
            "normalized": True,
            "componentType": 5121,
            "type": "VEC4",
        }
    )


def incorporar(cena, gl, data, quadros):
    # Esmalte, branco dos olhos, pontos de luz e rebites usam o material dinâmico.
    malhas = [
        m for m in gl["meshes"] if not m["name"].startswith(("Globo", "Rebite", "Brilho", "Dentes"))
    ]
    objetos = [cena.objects[m["name"]] for m in malhas]
    inverter = [o for o in objetos if o.name.startswith(("Braço", "Antebraço"))]
    ciclos = cena.cycles
    anterior = ciclos.samples, ciclos.use_adaptive_sampling, ciclos.use_denoising
    quadro = cena.frame_current
    try:
        ciclos.samples = 48
        ciclos.use_adaptive_sampling = False
        ciclos.use_denoising = False
        # A parametrização dos braços tem a ordem inversa à do restante da pele.
        for o in inverter:
            o.data.flip_normals()
        for idx, n in enumerate(quadros, 1):
            cena.frame_set(idx)
            valores = calcular(objetos)
            costura(cena, valores, sem_margens(cena))
            for m, o in zip(malhas, objetos):
                anexo(gl, data, m, suavizar(o.data, valores[o.name]), f"_DIF{n}")
            print("Luz difusa", n, flush=True)
    finally:
        for o in inverter:
            o.data.flip_normals()
        ciclos.samples, ciclos.use_adaptive_sampling, ciclos.use_denoising = anterior
        cena.frame_set(quadro)
