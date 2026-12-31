"""Agrupa os canais por pose. O exportador do Blender separa os alvos de expressão."""

import json
import struct


def separar(file, quadros):
    raw = file.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20 : 20 + size])
    data = bytearray(raw[28 + size :])

    def ler(i):
        a = gltf["accessors"][i]
        v = gltf["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and not v.get("byteStride")
        n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]] * a["count"]
        return struct.unpack_from(
            "<" + str(n) + "f", data, v.get("byteOffset", 0) + a.get("byteOffset", 0)
        )

    def inserir(values, kind, dim, **extras):
        binary = struct.pack("<" + str(len(values)) + "f", *values)
        gltf["bufferViews"].append({"buffer": 0, "byteLength": len(binary), "byteOffset": len(data)})
        data.extend(binary)
        gltf["accessors"].append(
            dict(
                bufferView=len(gltf["bufferViews"]) - 1,
                type=kind,
                componentType=5126,
                count=len(values) // dim,
                **extras,
            )
        )
        return len(gltf["accessors"]) - 1

    take = gltf["animations"]
    gltf["animations"] = []
    tick = inserir([0, 1], "SCALAR", 1, min=[0.0], max=[1.0])
    for index, frame in enumerate(quadros, 1):
        channels = []
        samplers = []
        seen = set()
        for clip in take:
            for c in clip["channels"]:
                t = c["target"]
                path = t["path"]
                pair = (t["node"], path)
                assert pair not in seen
                seen.add(pair)
                sam = clip["samplers"][c["sampler"]]
                times = ler(sam["input"])
                vals = ler(sam["output"])
                n = len(vals) // len(times)
                ix = max((j for j, tick0 in enumerate(times) if tick0 <= index), default=0)
                if index not in times:
                    assert sam["interpolation"] == "STEP" or all(
                        abs(a - b) < 1e-5 for a, b in zip(vals[:n], vals[-n:])
                    )
                pose = vals[ix * n : (ix + 1) * n]
                if index == 1:
                    gltf["nodes"][t["node"]][path] = pose
                dim = 1 if path == "weights" else n
                output = inserir(pose + pose, gltf["accessors"][sam["output"]]["type"], dim)
                channels.append({"sampler": len(samplers), "target": t})
                samplers.append({"input": tick, "output": output, "interpolation": "STEP"})
        gltf["animations"].append(
            {"name": "Video" + str(frame), "channels": channels, "samplers": samplers}
        )
    gltf["buffers"][0]["byteLength"] = len(data)
    meta = json.dumps(gltf, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    file.write_bytes(
        struct.pack("<4s4I", b"glTF", 2, len(meta) + len(data) + 28, len(meta), 0x4E4F534A)
        + meta
        + struct.pack("<II", len(data), 0x004E4942)
        + data
    )
