import json
from collections import Counter

from extract import data
from litemapy import BlockState, Region, Schematic, TileEntity
from nbtlib import Compound, Int, List, String

assert len(data) == 104
reg = Region(0, 0, 0, 18, 4, 12)
for (x, y, z), (name, props) in data.items():
    reg[x + 4, y + 1, z + 1] = BlockState(name, **props)
    if name in (
        "minecraft:comparator",
        "minecraft:dispenser",
        "minecraft:purple_shulker_box",
    ):
        tile = Compound(
            id=String(name.replace("purple_", "")),
            x=Int(x + 4),
            y=Int(y + 1),
            z=Int(z + 1),
        )
        if name == "minecraft:comparator":
            tile["OutputSignal"] = Int(15)
        else:
            tile["Items"] = List[Compound]()
        reg.tile_entities.append(TileEntity(tile))
name = "Slope loader 96"
s = Schematic(
    name=name,
    author="Super Smelter",
    description="1.21.11 Creative bench. 97 sand in purple box, empty hopper cart in dispenser. One stone button press. Clear brake rails before reuse.",
    regions={"Test bench": reg},
    mc_version=4671,
)
s.save("slope-loader-96.litematic")
reg2 = Schematic.load("slope-loader-96.litematic").regions["Test bench"]
assert all(reg2[pos] == reg[pos] for pos in reg.block_positions())
print(Counter(v[0] for v in data.values()))
json.dump([[*k, *v] for k, v in data.items()], open("layout.json", "w"))
nb = reg2.to_structure_nbt(mc_version=4671)
nb.save("packs/smelt/data/smelt/structure/copy.nbt")
print(len(nb["blocks"]), [b["nbt"] for b in nb["blocks"] if "nbt" in b])
