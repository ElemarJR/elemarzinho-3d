"""Junta cabeça e corpo no esqueleto da Fight e grava o GLB.

python3 montar.py base.glb saida.glb [--cor pasta]
base: GLB com o esqueleto e os 22 movimentos (../livre/Elemarzinho-Fight.glb)
"""

import io
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from glb import Escritor, Glb

sys.path.insert(0, str(Path(__file__).parent))
import cabeca
import corpo
import pecas
from corpo import U, ficha, mundo
from pecas import ESTADOS, normais

REV = "F300"


def geometria(base):
    """todas as malhas em pixels da ficha, na pose Parado"""
    pose = base.clipe("Parado")
    J = {k[14:]: ficha(base.mundo(i, pose)[None, :3, 3])[0] for k, i in base.nome.items() if k and k.startswith("mixamorig:Left")}
    M = []

    def por(nome, mat, v, f, alvos=None, n=None, **ex):
        M.append(dict(nome=nome, mat=mat, v=v, f=np.asarray(f), alvos=alvos or {}, n=normais(v, f) if n is None else n, **ex))

    v, f, al, nb = pecas.rosto()
    n = normais(v, f)
    g = cabeca.grad(v[nb:])
    # a normal do campo é mais limpa, menos no vinco da boca
    anel = np.arange(len(g)) // pecas.NA
    w = cabeca.S(5, 11, anel)[:, None]
    n[nb:] = cabeca.unit(n[nb:] * (1 - w) + g * w)
    por("Rosto", "Pele", v, f, al, liso_anel(n), bolsa=nb)
    for s in (1, -1):
        t = str(s)
        for cima in (True, False):
            v, f, al = pecas.palpebra(s, cima)
            n = normais(v, f)
            q = v * [s, 1, 1]
            g = cabeca.grad(q) * [s, 1, 1]
            lin = np.arange(len(v)) // pecas.NT_ - 6
            w = cabeca.S(16, 26, lin)[:, None]
            por(f"Pálpebra{1 if cima else -1}{s}", "Pele", v, f, al, cabeca.unit(n * (1 - w) + g * w), linha=lin, vao=np.linspace(-1, 1, pecas.NT_)[np.arange(len(v)) % pecas.NT_])
        for nome, (v, f, al, r, a) in pecas.olhos(s).items():
            mat = {"Globo": "Esclera", "Íris castanha": "Castanho", "Pupila": "Pupila", "Brilho": "Luz"}[nome]
            por(nome + t, mat, v, f, al, None, raio=r, ang=a)
        v, f, al, q = pecas.orelha(s)
        por("Orelha" + t, "Pele", v, f, al, None, par=q)
        v, f, al, q = pecas.sobrancelha(s)
        por("Sobrancelha" + t, "Pelos", v, f, al, None, par=q)
        v, f, al, q = pecas.dentes(s)
        por("Dentes" + t, "Osso", v, f, al, None, par=q)
        v, f = pecas.haste(s)
        por("Haste" + t, "Armação", v, f)
    v, f, al, q = pecas.lingua()
    por("Língua", "Língua", v, f, al, None, par=q)
    plano, f = pecas.armacao()
    f = f[:, ::-1]
    v = pecas.dobrar_frente(plano)
    n = normais(v, f)
    # o brilho corre na borda sem acompanhar cada triângulo
    viz = np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]]
    viz = np.r_[viz, viz[:, ::-1]]
    for _ in range(4):
        m = n.copy()
        np.add.at(m, viz[:, 0], n[viz[:, 1]])
        n = cabeca.unit(m)
    cx = plano[f].mean(1)[:, 0]
    for nome, k in (("Aro1", cx > 8), ("Aro-1", cx < -8), ("Ponte", np.abs(cx) <= 8)):
        us, inv = np.unique(f[k], return_inverse=True)
        M.append(dict(nome=nome, mat="Armação", v=v[us], f=inv.reshape(-1, 3), alvos={}, n=n[us]))
    for s in (1, -1):
        # rebites: um na frente, outro na lateral da haste
        o = pecas.dobrar_frente(np.array([[87.2 * s, 136.6, 3.35], [87.2 * s, 136.6, 5.0]]))
        v, f = pecas.disco(o[0], o[1] - o[0], 2.55, 1.0)
        por(f"Rebite{s}", "Aço", v, f)
        v, f = pecas.disco(np.array([100.2 * s, 150 - 130.2, 67.5]), [s, 0, 0.32], 1.9, 0.8)
        por(f"Rebite lateral{s}", "Aço", v, f)
    # o pedaço de pescoço que fica dentro da gola
    t, S_ = np.linspace(0, 1, 24), cabeca.S
    c = np.c_[0 * t, -131 - 49 * t, -1.7 - 3 * t]
    v, f = pecas.tubo(c, np.tile([1.0, 0, 0], (24, 1)), np.tile([0, 0, -1.0], (24, 1)), 37.0 - 9 * S_(0.25, 1, t), 31.2 - 9 * S_(0.25, 1, t), 96, 2.1)
    por("Pescoco", "Pele", v, f)

    E = lambda q: q * [-1, 1, 1]
    v, f, n = corpo.malha(corpo.camiseta, (-145, -350, -90), (145, -115, 95), 1.0, 46000)
    banda = np.zeros(len(v))
    for i, (a, b, c) in enumerate(corpo.faixas_camiseta()):
        v, f, n, banda = np.r_[v, a], np.r_[f, b + len(v)], np.r_[n, c], np.r_[banda, np.full(len(a), 1.0 if i == 0 else 2.0)]
    por("camiseta", "camiseta", v, f, None, n, banda=banda)
    v, f, n = corpo.malha(corpo.calca, (-100, -535, -80), (100, -320, 80), 1.6, 16000)
    por("calca", "jeans", v, f, None, n)
    pares = [("sola", "tenis_sola", corpo.sola, (5, -566, -75), (125, -538, 90), 1.2, 5000), ("tenis", "tenis_couro", corpo.cabedal, (5, -552, -75), (125, -490, 90), 1.2, 7000), ("braco", "pele_bracos", lambda p: corpo.braco(p, J), (20, -415, -60), (185, -140, 55), 1.25, 20000)]
    for nome, mat, fn, lo, hi, h, al in pares:
        v, f, n = corpo.malha(fn, lo, hi, h, al)
        por(nome + "_E", mat, v, f, None, n)
        por(nome + "_D", mat, E(v), f[:, ::-1], None, E(n))
    cad, ilh = corpo.linguas()
    for L, mat in ((cad, "cadarço"), (ilh, "ilhós")):
        k = np.cumsum([0] + [len(v) for v, _ in L])
        v = np.concatenate([v for v, _ in L])
        f = np.concatenate([f + o for (_, f), o in zip(L, k)])
        por(mat + "_E", mat, v, f)
        por(mat + "_D", mat, E(v), f[:, ::-1], None, E(normais(v, f)))
    return M, J


def liso_anel(n):
    """normais do lábio contínuas ao longo da boca"""
    from scipy.ndimage import gaussian_filter1d

    q = n.reshape(-1, pecas.NA, 3).copy()
    a, b = pecas.NB - 2, pecas.NB + 12
    r = gaussian_filter1d(q[a:b], 3.5, axis=1, mode="wrap")
    k = np.clip((b - np.arange(a, b)) / 5, 0, 1)[:, None, None]
    q[a:b] = q[a:b] * (1 - k) + r * k
    # o fundo da boca é escuro e sem relevo
    q[: pecas.NB - 4] = [0, 0, 1]
    return cabeca.unit(q.reshape(-1, 3))


DE = {"camiseta": ["camiseta"], "jeans": ["calca"], "pele_bracos": ["braco_X"], "tenis_couro": ["tenis_X"], "tenis_sola": ["sola_X"], "cadarço": ["tenis_X"], "ilhós": ["tenis_X"]}


def pesos(M, base):
    """pesos do esqueleto lidos na superfície mais próxima do corpo anterior, e volta à pose de montagem"""
    from scipy.spatial import cKDTree

    sk = base.j["skins"][0]
    ib = base.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    pose = base.clipe("Parado")
    T = np.stack([base.mundo(i, pose) @ ib[k] for k, i in enumerate(sk["joints"])])
    nj = len(T)
    for m in M:
        if m["mat"] not in DE:
            continue
        lado = m["nome"][-2:]
        V, W = [], []
        for nome in DE[m["mat"]]:
            k = base.j["nodes"][base.nome[nome.replace("_X", lado)]]
            for p in base.j["meshes"][k["mesh"]]["primitives"][:1]:
                a = p["attributes"]
                v = base.acc(a["POSITION"]).astype(float)
                w = np.zeros((len(v), nj))
                np.put_along_axis(w, base.acc(a["JOINTS_0"]).astype(int), 0, 1)
                for q in range(4):
                    np.add.at(w, (np.arange(len(v)), base.acc(a["JOINTS_0"])[:, q].astype(int)), base.acc(a["WEIGHTS_0"])[:, q])
                R = np.einsum("vj,jab->vab", w, T)
                V.append(np.einsum("vab,vb->va", R, np.c_[v, np.ones(len(v))])[:, :3])
                W.append(w)
        V, W = np.concatenate(V), np.concatenate(W)
        x = mundo(m["v"])
        d, i = cKDTree(V).query(x, 8)
        k = 1 / (d + 0.002) ** 2
        w = np.einsum("vk,vkj->vj", k / k.sum(1, keepdims=True), W[i])
        # suavizar na malha nova
        f = m["f"]
        e = np.unique(np.sort(np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]], 1), axis=0)
        gr = np.bincount(e.ravel(), minlength=len(x))[:, None]
        for _ in range({"camiseta": 14, "jeans": 12, "pele_bracos": 5}.get(m["mat"], 0)):
            s = np.zeros_like(w)
            np.add.at(s, e[:, 0], w[e[:, 1]])
            np.add.at(s, e[:, 1], w[e[:, 0]])
            w = 0.5 * w + 0.5 * s / np.maximum(gr, 1)
        ossos = [base.j["nodes"][i]["name"].split(":")[1] for i in sk["joints"]]
        if m["mat"] == "camiseta":
            # a manga segue o braço. Só o tronco fica com a coluna e a clavícula
            l = np.clip(150 - m["v"][:, 1], 262, 520)
            fora = corpo.secao(m["v"][:, 0], m["v"][:, 2], corpo.T_W(l), corpo.T_B(l), corpo.T_F(l), 2.35)
            for sinal, osso in ((1, "LeftArm"), (-1, "RightArm")):
                q = m["v"] * [sinal, 1, 1] - corpo.MA
                t = q @ corpo.MD / np.linalg.norm(corpo.MB_ - corpo.MA)
                perto = cabeca.S(0.5, 7.0, fora)
                perto = np.maximum(perto, corpo.axila(t * corpo.L_M, q @ corpo.LAT) * cabeca.S(0.7, 2.2, fora) * cabeca.S(1.0, 0.93, t))
                k = (cabeca.S(0.10, 0.62, t) * perto * (q[:, 0] > -20))[:, None]
                alvo = np.zeros(nj)
                alvo[ossos.index(osso)] = 1
                w = w * (1 - k) + alvo * k
            # na axila a passagem do tronco para o braço é gradual: nenhum triângulo estica sozinho
            q = np.c_[np.abs(m["v"][:, 0]), m["v"][:, 1:]] - corpo.MA
            zona = (cabeca.S(44, 16, np.hypot(q[:, 0] - 10, q[:, 1] + 16)) * cabeca.S(0.80, 0.58, q @ corpo.MD / corpo.L_M))[:, None]
            for _ in range(90):
                s = np.zeros_like(w)
                np.add.at(s, e[:, 0], w[e[:, 1]])
                np.add.at(s, e[:, 1], w[e[:, 0]])
                w = w + zona * 0.8 * (s / np.maximum(gr, 1) - w)
            # a barra da manga é rígida com o braço
            for sinal, osso in ((1, "LeftArm"), (-1, "RightArm")):
                b = (m["banda"] == 2) & (m["v"][:, 0] * sinal > 0)
                w[b] = 0
                w[b, ossos.index(osso)] = 1
        if m["mat"] == "pele_bracos":
            # o braço começa dentro da manga: nada de tronco nos pesos
            tira = np.array([o.startswith(("Spine", "Hips", "Neck", "Head")) or o.endswith("Shoulder") for o in ossos])
            sobra = w[:, tira].sum(1)
            w[:, tira] = 0
            w[:, ossos.index("LeftArm" if lado == "_E" else "RightArm")] += sobra
        ij = np.argsort(-w, 1)[:, :4]
        ww = np.take_along_axis(w, ij, 1)
        ww /= ww.sum(1, keepdims=True)
        R = np.einsum("vk,vkab->vab", ww, T[ij])
        I = np.linalg.inv(R)
        m["bind"] = np.einsum("vab,vb->va", I, np.c_[x, np.ones(len(x))])[:, :3]
        nb = np.einsum("vba,vb->va", R[:, :3, :3], m["n"])
        m["nbind"] = nb / np.linalg.norm(nb, axis=1, keepdims=True)
        m["j"], m["w"] = ij.astype(np.uint8), ww.astype(np.float32)


def poros(M, lado=34.0):
    """UV da pele da cabeça. O grão é aleatório: a troca de eixo não aparece"""
    for m in M:
        if m["mat"] != "Pele":
            continue
        f, v = m["f"], m["v"]
        n = np.abs(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))
        eixo = np.argmax(n, 1)
        ch = f.astype(np.int64) * 3 + eixo[:, None]
        us, inv = np.unique(ch, return_inverse=True)
        o, e = us // 3, us % 3
        k = np.array([[2, 1], [0, 2], [0, 1]])[e]
        m["uv"] = (np.take_along_axis(v[o], k, 1) / lado).astype(np.float32)
        m["f"] = inv.reshape(-1, 3)
        m["n0"] = {"": normais(v, f)} | {a: normais(q, f) for a, q in m["alvos"].items()}
        if m["nome"] == "Rosto":
            m["n0"] = {a: liso_anel(q) for a, q in m["n0"].items()}
        m["n0"] = {a: q[o] for a, q in m["n0"].items()}
        for c in ("v", "n", "cor"):
            m[c] = m[c][o]
        m["alvos"] = {a: q[o] for a, q in m["alvos"].items()}


def grao(tam=256):
    """mapa de normais dos poros, sem emenda"""
    import cv2
    from scipy.ndimage import gaussian_filter as gf

    r = np.random.default_rng(5)
    a = r.normal(size=(tam, tam))
    h = gf(a, 1.5, mode="wrap") * 3.4 - gf(a, 3.4, mode="wrap") * 5
    b = gf((r.random((tam, tam)) > 0.9975).astype(float), 1.3, mode="wrap")
    h = h / h.std() * 0.34 - b / b.max() * 1.7
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return cv2.imencode(".png", ((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)[..., ::-1])[1].tobytes(), "image/png"


TEX = {"camiseta": 2048, "jeans": 2048, "pele_bracos": 1024, "tenis_couro": 1024, "tenis_sola": 512}


def mapas(M):
    """UV das peças com textura"""
    import xatlas

    for m in M:
        if m["mat"] not in TEX:
            continue
        espelho = m["nome"].endswith("_D")
        if espelho:  # usa o mesmo mapa do lado esquerdo
            e = next(q for q in M if q["nome"] == m["nome"][:-1] + "E")
            us = e["orig"]
            f = e["f"][:, ::-1]
            m["uv"] = e["uv"]
        else:
            at = xatlas.Atlas()
            at.add_mesh(m["v"].astype(np.float32), m["f"].astype(np.uint32), m["n"].astype(np.float32))
            co = xatlas.ChartOptions()
            co.max_iterations = 2
            co.normal_deviation_weight = 0.6
            po = xatlas.PackOptions()
            po.resolution, po.padding, po.bilinear = TEX[m["mat"]], 6, True
            at.generate(co, po)
            us, f, uv = at[0]
            m["uv"] = uv.astype(np.float32)
            print("  uv", m["nome"], len(m["v"]), "->", len(us), at.chart_count, "ilhas")
        m["orig"] = us
        # a costura do mapa repete o ponto com os mesmos pesos: a malha não abre ao dobrar
        for k in ("v", "n", "bind", "nbind", "j", "w"):
            m[k] = m[k][us]
        m["f"] = np.asarray(f).astype(int)


MAT = {
    "Pele": dict(r=0.50, esp=0.55), "Armação": dict(r=0.32, esp=0.8, cor=(0.0062, 0.0066, 0.0084)), "Luz": dict(r=0.3, cor=(1, 1, 1), emi=(0.9, 0.9, 0.9)), "Osso": dict(r=0.42, esp=0.5), "Língua": dict(r=0.55, esp=0.25), "Esclera": dict(r=0.35, esp=0.12),
    "Pupila": dict(r=0.35, esp=0.12, cor=(0.004, 0.003, 0.003)), "Aço": dict(r=0.28, m=0.55, cor=(0.80, 0.80, 0.82)), "Pelos": dict(r=0.85, esp=0.2), "Castanho": dict(r=0.35, esp=0.12),
    "camiseta": dict(r=0.92, esp=0.12), "jeans": dict(r=0.9, esp=0.12), "pele_bracos": dict(r=0.50, esp=0.55), "tenis_couro": dict(r=0.60, esp=0.40), "tenis_sola": dict(r=0.6, esp=0.35),
    "cadarço": dict(r=0.85, esp=0.1, cor=(0.0075, 0.0075, 0.0085)), "ilhós": dict(r=0.3, m=0.5, cor=(0.78, 0.78, 0.80)),
}


def gravar(M, base, saida, tex=None):
    """tex: {material: (bytes, mime)}. Cor por vértice, linear, em m['cor']"""
    E = Escritor()
    bj = base.j
    nos = [dict(k) for k in bj["nodes"]]
    fica = {i for i, k in enumerate(nos) if (k.get("name") or "").startswith("mixamorig") or k.get("name") == "Elemarzinho"}
    ordem = sorted(fica)
    novo = {a: b for b, a in enumerate(ordem)}
    N = []
    for i in ordem:
        k = {a: b for a, b in nos[i].items() if a not in ("mesh", "skin", "children")}
        c = [novo[x] for x in nos[i].get("children", []) if x in novo]
        if c:
            k["children"] = c
        N.append(k)
    raiz = next(i for i, k in enumerate(N) if k.get("name") == "Elemarzinho")
    sk = bj["skins"][0]
    ib = base.acc(sk["inverseBindMatrices"])
    skins = [{"inverseBindMatrices": E.acc(ib.astype(np.float32), "MAT4"), "joints": [novo[i] for i in sk["joints"]]}]
    imgs, texs, mats, mi = [], [], [], {}
    tex = dict(tex or {})
    tex["Pele_nrm"] = tex["pele_bracos_nrm"] = grao()
    img_de = {}
    for nome, c in MAT.items():
        d = {"name": nome, "doubleSided": nome in ("camiseta", "jeans", "Pele"), "pbrMetallicRoughness": {"baseColorFactor": [*c.get("cor", (1, 1, 1)), 1], "roughnessFactor": c["r"], "metallicFactor": c.get("m", 0)}}
        if "esp" in c:
            d["extensions"] = {"KHR_materials_specular": {"specularFactor": c["esp"]}}
        if "emi" in c:
            d["emissiveFactor"] = list(c["emi"])
        for chave, onde in ((nome, "base"), (nome + "_nrm", "nrm")):
            if tex and chave in tex:
                b, mime = tex[chave]
                if b not in img_de:
                    imgs.append({"bufferView": E.view(b), "mimeType": mime, "name": chave})
                    img_de[b] = len(imgs) - 1
                texs.append({"source": img_de[b], "sampler": int(onde == "nrm")})
                if onde == "base":
                    d["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(texs) - 1}
                else:
                    d["normalTexture"] = {"index": len(texs) - 1, "scale": 0.30}
                    if nome == "pele_bracos":
                        d["normalTexture"]["extensions"] = {"KHR_texture_transform": {"scale": [6.5, 6.5]}}
        mi[nome] = len(mats)
        mats.append(d)
    meshes, cab, morf = [], [], {}
    cabeca_no = base.mundo(base.nome["mixamorig:Head"])
    # a cabeça fica em metros, alinhada ao mundo na pose de montagem
    L = np.linalg.inv(cabeca_no) @ np.array([[1, 0, 0, 0], [0, 1, 0, 1.581], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    f4 = np.float32
    corpo_ = {}
    for m in M:
        pele = "bind" in m
        v = m["bind"] if pele else mundo(m["v"]) - [0, 1.581, 0]
        n = m["nbind"] if pele else m["n"]
        at = {"POSITION": E.acc(v.astype(f4), "VEC3", 34962, True), "NORMAL": E.acc(n.astype(f4), "VEC3", 34962)}
        if "uv" in m:
            at["TEXCOORD_0"] = E.acc(m["uv"].astype(f4), "VEC2", 34962)
        if "cor" in m:
            c = np.round(np.clip(m["cor"], 0, 1) * 65535).astype(np.uint16)
            at["COLOR_0"] = E.acc(np.c_[c, np.full(len(c), 65535, np.uint16)], "VEC4", 34962, False, True)
        if pele:
            at["JOINTS_0"] = E.acc(m["j"], "VEC4", 34962)
            at["WEIGHTS_0"] = E.acc(m["w"], "VEC4", 34962)
        p = {"attributes": at, "indices": E.acc(m["f"].astype(np.uint32).ravel(), "SCALAR", 34963), "material": mi[m["mat"]]}
        nm = {"name": m["nome"], "primitives": [p]}
        if m["alvos"]:
            nomes = [e for e in ESTADOS if e in m["alvos"]]
            n0 = m["n0"][""] if "n0" in m else normais(m["v"], m["f"])
            p["targets"] = []
            for e in nomes:
                dv = (m["alvos"][e] - m["v"]) * U
                dn = (m["n0"][e] if "n0" in m else normais(m["alvos"][e], m["f"])) - n0
                dn[np.linalg.norm(m["alvos"][e] - m["v"], axis=1) < 1e-4] *= 0.0 if m["nome"] != "Rosto" else 1.0
                mexe = (np.linalg.norm(dv, axis=1) > 1e-5) | (np.linalg.norm(dn, axis=1) > 0.008)
                p["targets"].append({"POSITION": E.esparso(dv.astype(f4), mexe), "NORMAL": E.esparso(dn.astype(f4), mexe)})
            nm["extras"] = {"targetNames": nomes}
            nm["weights"] = [0] * len(nomes)
        junta = {"cadarço": "tenis", "ilhós": "tenis"}.get(m["mat"])
        if junta and junta + m["nome"][-2:] in corpo_:
            corpo_[junta + m["nome"][-2:]]["primitives"].append(p)
            continue
        meshes.append(nm)
        no = {"name": m["nome"], "mesh": len(meshes) - 1}
        N.append(no)
        if pele:
            no["skin"] = 0
            corpo_[m["nome"]] = nm
            N[raiz].setdefault("children", []).append(len(N) - 1)
        else:
            cab.append(len(N) - 1)
            if m["alvos"]:
                morf[len(N) - 1] = nm["extras"]["targetNames"]
    from scipy.spatial.transform import Rotation as Ro

    N.append({"name": "CabecaZero", "translation": L[:3, 3].tolist(), "rotation": Ro.from_matrix(L[:3, :3]).as_quat().tolist(), "children": cab})
    N[novo[base.nome["mixamorig:Head"]]].setdefault("children", []).append(len(N) - 1)
    # movimentos: ossos iguais aos da base, expressões religadas às peças novas
    an = []
    rosto = base.nome["Rosto"]
    nomes0 = bj["meshes"][bj["nodes"][rosto]["mesh"]]["extras"]["targetNames"]
    guard = {}

    def cop(i):
        if i not in guard:
            a = base.acc(i).astype(f4)
            guard[i] = E.acc(a, bj["accessors"][i]["type"], None, True)
        return guard[i]

    for a in bj["animations"]:
        sm, ch, vistos = [], [], {}
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            alvo = c["target"]
            if alvo["path"] == "weights":
                if alvo["node"] != rosto:
                    continue
                w = base.acc(s["output"]).reshape(-1, len(nomes0))
                for no, nn in morf.items():
                    k = tuple(nn)
                    if k not in vistos:
                        sm.append({"input": cop(s["input"]), "output": E.acc(w[:, [nomes0.index(q) for q in nn]].astype(f4).ravel()[:, None], "SCALAR"), "interpolation": "LINEAR"})
                        vistos[k] = len(sm) - 1
                    ch.append({"sampler": vistos[k], "target": {"node": no, "path": "weights"}})
            else:
                sm.append({"input": cop(s["input"]), "output": cop(s["output"]), "interpolation": s.get("interpolation", "LINEAR")})
                ch.append({"sampler": len(sm) - 1, "target": {"node": novo[alvo["node"]], "path": alvo["path"]}})
        an.append({"name": a["name"], "samplers": sm, "channels": ch})
    j = {"asset": {"version": "2.0", "generator": "Elemarzinho Fight " + REV}, "extensionsUsed": ["KHR_materials_specular", "KHR_texture_transform"], "scene": 0, "scenes": [{"name": "Scene", "nodes": [raiz], "extras": {"variante": "Fight", "revisao": REV, "modo": "Livre"}}], "nodes": N, "meshes": meshes, "materials": mats, "skins": skins, "animations": an}
    if imgs:
        j.update(images=imgs, textures=texs, samplers=[{"magFilter": 9729, "minFilter": 9987, "wrapS": w, "wrapT": w} for w in (33071, 10497)])
    E.gravar(saida, j)


if __name__ == "__main__":
    from pintar import pintar

    base = Glb(sys.argv[1])
    M, J = geometria(base)
    print("malhas", sum(len(m["f"]) for m in M), "triângulos")
    pesos(M, base)
    mapas(M)
    tex = pintar(M, J, base)
    poros(M)
    gravar(M, base, sys.argv[2], tex)
