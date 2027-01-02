"""Inject baseColorFactor tints into exported GLBs.

Blender's glTF exporter drops the MixRGB MULTIPLY tint used by tex_pbr()
(it exports the texture but no factor), so tinted materials render too
bright in viewers. In glTF, baseColorFactor multiplies baseColorTexture,
which is exactly what the tint did — so we write the tint in as the factor.

Tints are copied from the scene scripts (tex_pbr tint= arguments).
"""
import json
import struct

TINTS = {
    "foundry": {
        "WallConcrete": (0.45, 0.44, 0.42),
        "Pipe": (0.8, 0.8, 0.8),
    },
    "kr1": {
        "Track": (0.72, 0.62, 0.5),
        "OliveDark": (0.55, 0.55, 0.5),
    },
    "nuclear": {
        "ColumnConcrete": (0.7, 0.7, 0.72),
        "FloorConcrete": (0.92, 0.94, 1.0),
        "WallConcrete": (0.6, 0.62, 0.66),
        "Pipe": (0.85, 0.85, 0.85),
    },
    "liveline": {
        "GroundConcrete": (0.38, 0.38, 0.40),
        "Grass": (0.55, 0.62, 0.42),
        "PoleConcrete": (0.62, 0.62, 0.64),
    },
    "firefighting": {
        "GroundConcrete": (0.32, 0.32, 0.35),
    },
    "demil": {
        "FloorConcrete": (0.55, 0.56, 0.58),
    },
    "battery": {
        "FloorConcrete": (0.55, 0.56, 0.58),
    },
    "hotcell": {
        "FloorConcrete": (0.62, 0.65, 0.66),
    },
    "taphole": {
        "FloorConcrete": (0.42, 0.42, 0.44),
    },
    "rockbreaker": {
        "FloorConcrete": (0.40, 0.40, 0.42),
        "RockWall": (0.30, 0.27, 0.24),
    },
    "shotcrete": {
        "FloorConcrete": (0.36, 0.35, 0.34),
    },
    "tokamak": {
        "FloorConcrete": (0.42, 0.44, 0.47),
    },
    "descaler": {
        "FloorConcrete": (0.40, 0.40, 0.42),
    },
    "blastroom": {
        "FloorConcrete": (0.38, 0.38, 0.40),
        "HullRust": (0.58, 0.44, 0.34),
    },
    "decoking": {
        "FloorConcrete": (0.42, 0.42, 0.43),
    },
    "catalyst": {
        "FloorConcrete": (0.42, 0.42, 0.43),
    },
    "dross": {
        "FloorConcrete": (0.42, 0.42, 0.43),
    },
    "hydrojet": {
        "FloorConcrete": (0.42, 0.42, 0.43),
    },
    "gunning": {
        "FloorConcrete": (0.40, 0.40, 0.42),
    },
    "smeltspout": {
        "FloorConcrete": (0.42, 0.42, 0.44),
    },
    "copper": {
        "FloorConcrete": (0.42, 0.42, 0.44),
    },
    "caster": {
        "FloorConcrete": (0.42, 0.42, 0.44),
    },
    "blastbench": {
        "BenchGround": (0.68, 0.57, 0.44),
        "BenchFloorTex": (0.80, 0.70, 0.57),
    },
    "rigfloor": {
        "GroundDry": (0.74, 0.63, 0.48),
        "FloorPlate": (0.46, 0.48, 0.51),
    },
    "telemach": {
        "FloorConcrete": (0.42, 0.43, 0.45),
    },
}


def fix(path, tints):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, total = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a GLB"
    clen, ctype = struct.unpack_from("<II", data, 12)
    assert ctype == 0x4E4F534A, "first chunk is not JSON"
    js = json.loads(data[20:20 + clen])
    # binary chunk follows the JSON chunk (padded to 4 bytes)
    bin_off = 20 + clen
    bin_off += (4 - bin_off % 4) % 4
    bin_chunk = data[bin_off:]

    fixed = []
    for m in js.get("materials", []):
        name = m.get("name")
        if name in tints:
            pbr = m.setdefault("pbrMetallicRoughness", {})
            pbr["baseColorFactor"] = [*tints[name], 1.0]
            fixed.append(name)
    if not fixed:
        print(path, ": no tinted materials found")
        return

    new_json = json.dumps(js, separators=(",", ":")).encode("utf-8")
    pad = (4 - len(new_json) % 4) % 4
    new_json += b" " * pad
    out = struct.pack("<III", magic, ver, 12 + 8 + len(new_json) + len(bin_chunk))
    out += struct.pack("<II", len(new_json), 0x4E4F534A) + new_json
    out += bin_chunk
    with open(path, "wb") as f:
        f.write(out)
    print(path, ": injected tints for", fixed)


if __name__ == "__main__":
    for name, tints in TINTS.items():
        fix(f"/home/hatch/workspace/teleop-site/models/{name}.glb", tints)
