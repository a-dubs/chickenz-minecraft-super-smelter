import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import litemapy
import nbtlib

t = Path(".")
name = Path("slope-loader-96.litematic")
meta = nbtlib.load(name)["Metadata"]
reg = litemapy.Schematic.load(name).regions["Test bench"]
blocks = []
for xyz in reg.block_positions():
    state = reg[xyz].to_nbt()
    if state["Name"] == "minecraft:air":
        continue
    blocks.append(
        [
            *map(int, xyz),
            str(state["Name"]).split(":")[1],
            {str(k): str(v) for k, v in state.get("Properties", {}).items()},
        ]
    )
origin = next(b[:3] for b in blocks if b[3] == "activator_rail")
for b in blocks:
    b[:3] = [v - o for v, o in zip(b, origin)]
blocks.sort(key=lambda b: (b[1], b[2], b[0]))
assert len(blocks) == meta["TotalBlocks"] == 104 and blocks == [
    [x, y, z, n[10:], p] for x, y, z, n, p in json.load(open("layout.json"))
]
index = {tuple(b[:3]): i for i, b in enumerate(blocks)}
fields = json.loads((t / "fields.json").read_text())
record = (t / "trace.log").read_text()
base = list(
    map(int, re.search(r"position (-?\d+), (-?\d+), (-?\d+)!", record).groups())
)
ox, oy, oz = [i + j for i, j in zip(base, [8, 6, 14])]
rows = []
prev = None
last = None
changes = {}
counts = []
positions = {}
for l in record.splitlines():
    m = re.search(r"tt=(\d+) D=(.) G=(.) R=(.) B=(.) A=(.) pos=\[(.*)\] cart=(.*)", l)
    if m:
        n = int(m[1]) - 30
        assert n == len(rows) - 1
        qty = sum(map(int, re.findall(r"count:(\d+)", m[8])))
        assert qty == min(96, max(0, n - 28))
        counts.append(qty)
        pos = None
        if m[7]:
            p = [float(k.rstrip("d")) for k in m[7].split(",")]
            pos = [round(k - i, 6) for k, i in zip(p, (ox, oy, oz))]
        if pos != prev:
            positions[n] = pos
        prev = pos
        rows.append(
            dict(t=n, pose=pos, qty=qty, gate=int(m[3]), rail=int(m[4]), det=int(m[6]))
        )
    if " changes=" in l:
        vals = list(map(int, l.split(" changes=")[-1].split()))
        assert len(vals) == len(fields)
        if n < 0 or vals != last:
            changes[n] = vals
        last = vals
assert len(rows) == 196 and all(r["det"] == int(157 <= r["t"] < 177) for r in rows)
assert all(r["rail"] == int(not 29 <= r["t"] < 125) for r in rows)
assert set(positions).issuperset({7, 133})
print(len(blocks), len(changes), len(positions), Counter(b[1] for b in blocks))
data = dict(
    blocks=blocks,
    props=[[index[x, y, z], k] for x, y, z, k in fields],
    signals=changes,
    qty=counts,
    track=positions,
    sha256=hashlib.sha256(name.read_bytes()).hexdigest(),
)
(t / "scene.json").write_text(json.dumps(data, separators=(",", ":")))
