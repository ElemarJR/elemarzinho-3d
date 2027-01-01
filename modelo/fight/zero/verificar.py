"""Valida o arquivo entregue ou uma nova geração do modelo, sem iniciar o Blender."""

import json
import struct
import sys
from pathlib import Path


def validar(arquivo):
    bruto = arquivo.read_bytes()
    assinatura, versao, tamanho, n, tipo = struct.unpack_from("<4s4I", bruto, 0)
    assert (assinatura, versao, tamanho, tipo) == (b"glTF", 2, len(bruto), 0x4E4F534A)
    gltf = json.loads(bruto[20 : 20 + n])
    comprimento, formato = struct.unpack_from("<II", bruto, 20 + n)
    assert formato == 0x004E4942 and comprimento + n + 28 == tamanho
    dados = memoryview(bruto)[28 + n :]
    for bloco in gltf["bufferViews"]:
        assert bloco.get("byteOffset", 0) + bloco["byteLength"] <= len(dados)

    def valores(indice):
        a = gltf["accessors"][indice]
        b = gltf["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and "byteStride" not in b
        pos = b.get("byteOffset", 0) + a.get("byteOffset", 0)
        return struct.unpack_from(f"<{a['count']}f", dados, pos)

    assert len(gltf["skins"]) == 1
    ossos = gltf["skins"][0]["joints"]
    assert len(ossos) == 18
    malhas = gltf["meshes"]
    assert len(malhas) == 94
    nos = gltf["nodes"]
    # Luz difusa em espaço linear, codificada pela raiz quadrada para preservar as sombras.
    for m in malhas:
        atributos = m["primitives"][0]["attributes"]
        canais_luz = {k for k in atributos if k.startswith("_DIF")}
        if m["name"].startswith(("Globo", "Rebite", "Brilho", "Dentes")):
            assert not canais_luz, m["name"]
            continue
        assert canais_luz == {"_DIF199", "_DIF315", "_DIF181", "_DIF589", "_DIF703"}, m["name"]
        total = gltf["accessors"][atributos["POSITION"]]["count"]
        amostras = set()
        for nome in canais_luz:
            a = gltf["accessors"][atributos[nome]]
            assert a["type"] == "VEC4" and a["componentType"] == 5121 and a["normalized"]
            assert a["count"] == total
            bloco = gltf["bufferViews"][a["bufferView"]]
            inicio = bloco["byteOffset"]
            assert inicio % 4 == 0 and bloco["byteLength"] == 4 * total
            assert not any(x != 255 for x in dados[inicio + 3 : inicio + 4 * total : 4])
            if m["name"].startswith(("Rosto", "Braço", "Antebraço", "Pálpebra")):
                canal = bytes(dados[inicio : inicio + 4 * total : 4])
                assert max(canal) > 48 and min(canal) < max(canal), (m["name"], nome)
                amostras.add(canal)
        if m["name"] == "Rosto":
            assert len(amostras) == 5
    # Os primeiros quatro canais trazem a oclusão de 199, 315, 181 e 589.
    # O quinto valor cobre 703. O restante guarda as cores das arcadas
    # no sorriso e no mergulho ou as do rosto no susto e no mergulho.
    for m in malhas:
        if not m["name"].startswith(
            ("Rosto", "Dentes", "Pálpebra", "Orelha", "Sobrancelha", "Globo", "Íris")
        ):
            continue
        atributos = m["primitives"][0]["attributes"]
        total = gltf["accessors"][atributos["POSITION"]]["count"]
        canais = []
        blocos = ["_LUZ0", "_LUZ1", "_TOM589", "_TOM315"]
        if not m["name"].startswith("Dentes"):
            blocos.append("_TOM703")
        for nome in blocos:
            a = gltf["accessors"][atributos[nome]]
            assert a["type"] == "VEC4" and a["componentType"] == 5121 and a["normalized"]
            assert a["count"] == total
            bloco = gltf["bufferViews"][a["bufferView"]]
            assert bloco["byteLength"] == 4 * total and bloco["byteOffset"] % 4 == 0
            inicio = bloco["byteOffset"]
            canais.extend(bytes(dados[inicio + i : inicio + 4 * total : 4]) for i in range(4))
        if m["name"].startswith("Dentes"):
            # As duas arcadas têm gradientes independentes no sorriso e no mergulho.
            assert all(min(c) < max(c) for c in canais[5:11]), m["name"]
            assert canais[5:8] != canais[8:11], m["name"]
            assert sum(canais[5]) > sum(canais[6]) > sum(canais[7]) > 0
        if m["name"] == "Rosto":
            assert all(min(c) < max(c) for c in canais[:11])
            assert len(set(canais[:5])) == 5
            assert len({canais[i] for i in (5, 8, 12, 16)}) == 4
        if m["name"].startswith(("Rosto", "Íris")):
            for i in (5, 8, 12, 16):
                assert sum(canais[i]) > sum(canais[i + 1]) > sum(canais[i + 2]) > 0, m["name"]
    # A cor efetiva das íris está nos vértices, multiplicada pelo material.
    iris = [no for no in nos if no.get("name", "").startswith("Íris ")]
    assert len(iris) == 2
    for no in iris:
        primitiva = malhas[no["mesh"]]["primitives"][0]
        material = gltf["materials"][primitiva["material"]]
        assert material["name"] == "Castanho"
        fator = material["pbrMetallicRoughness"].get("baseColorFactor", [1] * 4)
        cores = gltf["accessors"][primitiva["attributes"]["COLOR_0"]]
        assert cores["componentType"] == 5126 and cores["type"] == "VEC3"
        bloco = gltf["bufferViews"][cores["bufferView"]]
        inicio = bloco.get("byteOffset", 0) + cores.get("byteOffset", 0)
        for i in range(cores["count"]):
            cor = struct.unpack_from("<3f", dados, inicio + i * bloco.get("byteStride", 12))
            r, g, b = (canal * m for canal, m in zip(cor, fator))
            assert r > g > b > 0, no["name"]
    rosto = next(i for i, no in enumerate(nos) if no.get("name") == "Rosto")
    formas = malhas[nos[rosto]["mesh"]]["extras"]["targetNames"]
    quadros = {
        "Video199": None,
        "Video315": "Impacto",
        "Video181": "Susto",
        "Video589": "Mergulho",
        "Video703": "Fecho",
    }
    assert len(gltf["animations"]) == len(quadros)
    assert {a["name"] for a in gltf["animations"]} == set(quadros)
    assert set(formas) == set(quadros.values()) - {None}
    for clipe in gltf["animations"]:
        canais = clipe["channels"]
        alvos = {(c["target"]["node"], c["target"]["path"]): c["sampler"] for c in canais}
        assert len(alvos) == len(canais)
        assert all((osso, canal) in alvos for osso in ossos for canal in ("translation", "rotation"))
        amostra = clipe["samplers"][alvos[rosto, "weights"]]
        assert valores(amostra["input"]) == (0.0, 1.0)
        pesos = tuple(float(nome == quadros[clipe["name"]]) for nome in formas)
        assert valores(amostra["output"]) == pesos * 2, clipe["name"]
    print(
        f"{arquivo.name} contém {len(ossos)} ossos, {len(malhas)} malhas e {len(quadros)} poses verificadas."
    )


if __name__ == "__main__":
    validar(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("Elemarzinho-Zero.glb"))
