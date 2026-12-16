import functools
import io
import re
import zlib

import nbtlib as nbt

ox, oy, oz = map(
    int, re.search(r"position (-?\d+), (-?\d+), (-?\d+)!", open("out").read()).groups()
)
ox += 8
oy += 6
oz += 14


@functools.lru_cache(None)
def chunk(cx, cz):
    with open(
        "gametestserver/gametestworld/region/r.%d.%d.mca" % (cx // 32, cz // 32), "rb"
    ) as f:
        f.seek(4 * ((cx % 32) + 32 * (cz % 32)))
        off = int.from_bytes(f.read(3), "big")
        f.seek(4096 * off)
        n = int.from_bytes(f.read(4), "big")
        assert f.read(1)[0] == 2
        return nbt.File.parse(io.BytesIO(zlib.decompress(f.read(n - 1))))


def state(x, y, z):
    x += ox
    y += oy
    z += oz
    ch = chunk(x // 16, z // 16)
    s = next(s for s in ch["sections"] if s["Y"] == y // 16)
    b = s["block_states"]
    p = b["palette"]
    bits = max(4, (len(p) - 1).bit_length())
    per = 64 // bits
    idx = x % 16 + 16 * (z % 16) + 256 * (y % 16)
    return (
        p[(int(b["data"][idx // per]) >> ((idx % per) * bits)) & ((1 << bits) - 1)]
        if len(p) > 1
        else p[0]
    )


data = {}
for y in range(-1, 3):
    for z in range(-1, 11):
        for x in range(-4, 14):
            a = state(x, y, z)
            bn = str(a["Name"])
            if bn == "minecraft:air":
                continue
            data[x, y, z] = (
                bn,
                {str(k): str(v) for k, v in a.get("Properties", {}).items()},
            )
