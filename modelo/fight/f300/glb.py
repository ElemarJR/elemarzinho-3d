"""Leitura e escrita de GLB, sem dependências além do numpy e do scipy."""

import json
import struct

import numpy as np
from scipy.spatial.transform import Rotation as Ro

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(s, caminho):
        b = open(caminho, "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        s.j, s.b = json.loads(b[20 : 20 + n]), b[28 + n :]
        s.pai = {c: i for i, k in enumerate(s.j["nodes"]) for c in k.get("children", [])}
        s.nome = {k.get("name"): i for i, k in enumerate(s.j["nodes"])}

    def acc(s, i):
        a = s.j["accessors"][i]
        v = s.j["bufferViews"][a["bufferView"]]
        t, n = CT[a["componentType"]], NC[a["type"]]
        o, st, w = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0), np.dtype(t).itemsize * n
        if st and st != w:
            r = np.stack([np.frombuffer(s.b, t, n, o + k * st) for k in range(a["count"])])
        else:
            r = np.frombuffer(s.b, t, a["count"] * n, o).reshape(-1, n)
        return r / np.iinfo(t).max if a.get("normalized") else r

    def mundo(s, i, pose=None):
        M = np.eye(4)
        while True:
            k = {**s.j["nodes"][i], **(pose or {}).get(i, {})}
            L = np.eye(4)
            L[:3, :3] = Ro.from_quat(k.get("rotation", [0, 0, 0, 1])).as_matrix() * np.array(k.get("scale", [1, 1, 1]))
            L[:3, 3] = k.get("translation", [0, 0, 0])
            M = L @ M
            if i not in s.pai:
                return M
            i = s.pai[i]

    def clipe(s, nome, t=0.0):
        a = next(a for a in s.j["animations"] if a["name"] == nome)
        r = {}
        for c in a["channels"]:
            q = c["target"]["path"]
            if q == "weights":
                continue
            m = a["samplers"][c["sampler"]]
            x, y = s.acc(m["input"])[:, 0], s.acc(m["output"])
            k = np.array([np.interp(t * x[-1], x, y[:, j]) for j in range(y.shape[1])])
            r.setdefault(c["target"]["node"], {})[q] = (k / np.linalg.norm(k) if q == "rotation" else k).tolist()
        return r


class Escritor:
    def __init__(s):
        s.buf, s.views, s.accs = bytearray(), [], []

    def view(s, dados, alvo=None):
        while len(s.buf) % 4:
            s.buf.append(0)
        v = {"buffer": 0, "byteOffset": len(s.buf), "byteLength": len(dados)}
        if alvo:
            v["target"] = alvo
        s.buf += dados
        s.views.append(v)
        return len(s.views) - 1

    def acc(s, a, tipo, alvo=None, lim=False, norm=False):
        a = np.ascontiguousarray(a)
        ct = {np.dtype(v): k for k, v in CT.items()}[a.dtype]
        d = {"bufferView": s.view(a.tobytes(), alvo), "componentType": ct, "count": len(a), "type": tipo}
        if norm:
            d["normalized"] = True
        if lim:
            b = a.reshape(len(a), -1)
            d["min"], d["max"] = b.min(0).tolist(), b.max(0).tolist()
        s.accs.append(d)
        return len(s.accs) - 1

    def esparso(s, a, mexe):
        """guarda só os pontos que saem do lugar"""
        i = np.where(mexe)[0].astype(np.uint32)
        if len(i) > 0.7 * len(a) or not len(i):
            return s.acc(a, "VEC3", 34962, True)
        v = a[i]
        d = {"componentType": 5126, "count": len(a), "type": "VEC3", "min": np.minimum(v.min(0), 0).tolist(), "max": np.maximum(v.max(0), 0).tolist()}
        d["sparse"] = {"count": len(i), "indices": {"bufferView": s.view(i.tobytes()), "componentType": 5125}, "values": {"bufferView": s.view(v.tobytes())}}
        s.accs.append(d)
        return len(s.accs) - 1

    def gravar(s, caminho, j):
        while len(s.buf) % 4:
            s.buf.append(0)
        j = {**j, "bufferViews": s.views, "accessors": s.accs, "buffers": [{"byteLength": len(s.buf)}]}
        t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
        t += b" " * (-len(t) % 4)
        with open(caminho, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(s.buf)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(s.buf), b"BIN\0") + s.buf)
